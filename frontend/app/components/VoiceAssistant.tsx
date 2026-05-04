"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Mic, MicOff, Volume2, Loader2, Globe, AlertCircle, Heart } from "lucide-react";

interface Message {
  role: "user" | "assistant";
  content: string;
  language: string;
  emotion?: string;
}

interface VoiceAssistantProps {
  sessionId: string;
}

export default function VoiceAssistant({ sessionId }: VoiceAssistantProps) {
  const [isRecording, setIsRecording] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [detectedLanguage, setDetectedLanguage] = useState("");
  const [detectedEmotion, setDetectedEmotion] = useState("");
  const [error, setError] = useState("");
  const [listeningState, setListeningState] = useState<"idle" | "listening" | "processing">("idle");
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const startRecording = async () => {
    try {
      setError("");
      setListeningState("listening");
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: "audio/webm" });
        setListeningState("processing");
        await processVoiceInput(audioBlob);
        setListeningState("idle");
        stream.getTracks().forEach((track) => track.stop());
      };

      mediaRecorder.start(100);
      setIsRecording(true);
    } catch (err: any) {
      setError("Microphone access denied. Please allow microphone permissions.");
      setListeningState("idle");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const processVoiceInput = async (audioBlob: Blob) => {
    setIsProcessing(true);
    try {
      const formData = new FormData();
      formData.append("audio", audioBlob, "recording.webm");

      const response = await fetch("/api/voice", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || "Failed to process voice");
      }

      const data = await response.json();

      setDetectedLanguage(data.language || "en");
      setDetectedEmotion(data.emotion || "neutral");

      const userMessage: Message = {
        role: "user",
        content: data.transcription,
        language: data.language || "en",
        emotion: data.emotion,
      };

      setMessages((prev) => [...prev, userMessage]);

      // Natural pause before responding
      await new Promise((resolve) => setTimeout(resolve, 400 + Math.random() * 400));

      // Get AI response
      const chatResponse = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: data.transcription,
          session_id: sessionId,
          language: data.language || "en",
        }),
      });

      if (!chatResponse.ok) {
        throw new Error("Failed to get AI response");
      }

      const chatData = await chatResponse.json();

      const assistantMessage: Message = {
        role: "assistant",
        content: chatData.response,
        language: data.language || "en",
        emotion: chatData.emotion,
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Play TTS with emotion
      if (chatData.audio_url) {
        const audio = new Audio(chatData.audio_url);
        await audio.play().catch(() => {});
      } else {
        await playTTS(chatData.response, data.language || "en");
      }
    } catch (err: any) {
      setError(err.message || "Failed to process voice input");
    } finally {
      setIsProcessing(false);
    }
  };

  const playTTS = async (text: string, language: string) => {
    try {
      const response = await fetch("/api/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, language }),
      });

      if (!response.ok) return;

      const data = await response.json();
      if (data.audio) {
        const audio = new Audio(data.audio);
        await audio.play();
      }
    } catch (e) {
      console.error("TTS playback failed:", e);
    }
  };

  const speakMessage = useCallback(
    async (text: string, language: string) => {
      await playTTS(text, language);
    },
    []
  );

  return (
    <div className="max-w-3xl mx-auto">
      <div className="glass-panel rounded-2xl p-6 md:p-8">
        <div className="text-center mb-6">
          <h2 className="text-2xl font-bold text-neon-pink mb-2 flex items-center justify-center gap-2">
            <Mic className="w-6 h-6" />
            Voice Assistant
          </h2>
          <p className="text-gray-400 text-sm">
            Speak in Hindi or English — AURA detects language, emotion, and responds with voice
          </p>
        </div>

        {/* Status Indicators */}
        <div className="flex items-center justify-center gap-4 mb-4">
          {detectedLanguage && (
            <div className="flex items-center gap-2 bg-black/30 rounded-full px-3 py-1">
              <Globe className="w-3 h-3 text-neon-pink" />
              <span className="text-xs text-gray-400">
                {detectedLanguage === "hi" ? "Hindi" : "English"}
              </span>
            </div>
          )}
          {detectedEmotion && (
            <div className="flex items-center gap-2 bg-black/30 rounded-full px-3 py-1">
              <Heart className="w-3 h-3 text-neon-pink" />
              <span className="text-xs text-gray-400">{detectedEmotion}</span>
            </div>
          )}
        </div>

        {/* Microphone Button with States */}
        <div className="flex justify-center mb-8">
          <button
            onClick={isRecording ? stopRecording : startRecording}
            disabled={isProcessing}
            className={`relative w-24 h-24 rounded-full flex items-center justify-center transition-all duration-300 ${
              isRecording
                ? "bg-red-500/20 border-2 border-red-500 scale-110"
                : isProcessing
                ? "bg-neon-pink/10 border-2 border-neon-pink/30"
                : "bg-neon-pink/10 border-2 border-neon-pink/30 hover:bg-neon-pink/20 hover:scale-105"
            }`}
          >
            {/* Listening animation rings */}
            {isRecording && (
              <>
                <div className="absolute inset-0 rounded-full border-2 border-red-500/30 animate-ping" />
                <div className="absolute inset-[-8px] rounded-full border border-red-500/20 animate-pulse" />
              </>
            )}

            {/* Processing spinner */}
            {isProcessing && (
              <div className="absolute inset-0 rounded-full border-2 border-neon-pink/30 border-t-neon-pink animate-spin" />
            )}

            {isRecording ? (
              <MicOff className="w-10 h-10 text-red-500" />
            ) : isProcessing ? (
              <Loader2 className="w-10 h-10 text-neon-pink animate-spin" />
            ) : (
              <Mic className="w-10 h-10 text-neon-pink" />
            )}
          </button>
        </div>

        <p className="text-center text-xs text-gray-500 mb-6">
          {isRecording
            ? "Listening... Click to stop"
            : isProcessing
            ? "AURA is processing your voice..."
            : "Click microphone to speak"}
        </p>

        {/* Messages */}
        <div className="max-h-[300px] overflow-y-auto space-y-3 bg-[#0a0a0f] rounded-xl border border-gray-800 p-4">
          {messages.length === 0 && (
            <p className="text-center text-gray-600 text-sm py-8">
              Voice conversations will appear here
            </p>
          )}

          {messages.map((msg, i) => (
            <div
              key={i}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[85%] rounded-xl px-4 py-3 ${
                  msg.role === "user"
                    ? "bg-neon-pink/10 border border-neon-pink/30"
                    : "bg-gray-800/50 border border-gray-700"
                }`}
              >
                <p className="text-sm text-gray-200">{msg.content}</p>
                <div className="flex items-center gap-2 mt-1">
                  {msg.emotion && (
                    <span className="text-xs text-gray-500">{msg.emotion}</span>
                  )}
                  {msg.role === "assistant" && (
                    <button
                      onClick={() => speakMessage(msg.content, msg.language)}
                      className="text-gray-500 hover:text-neon-pink transition-colors"
                    >
                      <Volume2 className="w-3 h-3" />
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
          <div ref={messagesEndRef} />
        </div>

        {error && (
          <div className="mt-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-red-400 shrink-0" />
            <p className="text-red-400 text-sm">{error}</p>
          </div>
        )}
      </div>
    </div>
  );
}
