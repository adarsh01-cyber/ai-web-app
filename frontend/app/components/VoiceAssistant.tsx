"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Mic, MicOff, Volume2, Loader2, Globe, AlertCircle } from "lucide-react";

interface Message {
  role: "user" | "assistant";
  content: string;
  language: string;
}

export default function VoiceAssistant() {
  const [isRecording, setIsRecording] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [detectedLanguage, setDetectedLanguage] = useState("");
  const [error, setError] = useState("");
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
        await processVoiceInput(audioBlob);
        stream.getTracks().forEach((track) => track.stop());
      };

      mediaRecorder.start(100);
      setIsRecording(true);
    } catch (err: any) {
      setError("Microphone access denied. Please allow microphone permissions.");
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

      const userMessage: Message = {
        role: "user",
        content: data.transcription,
        language: data.language || "en",
      };

      setMessages((prev) => [...prev, userMessage]);

      // Get AI response
      const chatResponse = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: data.transcription,
          language: data.language || "en",
          history: messages,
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
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Play TTS
      await playTTS(chatData.response, data.language || "en");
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
            Speak in Hindi or English — AI will detect language and respond with voice
          </p>
        </div>

        {/* Language Indicator */}
        {detectedLanguage && (
          <div className="flex items-center justify-center gap-2 mb-4">
            <Globe className="w-4 h-4 text-neon-pink" />
            <span className="text-sm text-neon-pink">
              Detected: {detectedLanguage === "hi" ? "Hindi" : "English"}
            </span>
          </div>
        )}

        {/* Messages */}
        <div className="bg-[#0a0a0f] rounded-xl border border-gray-800 min-h-[300px] max-h-[400px] overflow-y-auto p-4 mb-6 space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-12">
              <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-neon-pink/10 flex items-center justify-center">
                <Mic className="w-8 h-8 text-neon-pink/50" />
              </div>
              <p className="text-gray-500 text-sm">
                Tap the microphone and speak in Hindi or English
              </p>
            </div>
          )}

          {messages.map((msg, index) => (
            <div
              key={index}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[80%] rounded-xl px-4 py-3 ${
                  msg.role === "user"
                    ? "bg-neon-pink/10 border border-neon-pink/30 text-pink-100"
                    : "bg-neon-blue/10 border border-neon-blue/30 text-blue-100"
                }`}
              >
                <div className="flex items-start gap-2">
                  <span className="text-xs opacity-60 mt-0.5">
                    {msg.role === "user" ? "You" : "AI"}
                  </span>
                  <p className="text-sm leading-relaxed">{msg.content}</p>
                  {msg.role === "assistant" && (
                    <button
                      onClick={() => speakMessage(msg.content, msg.language)}
                      className="mt-0.5 p-1 hover:bg-neon-blue/20 rounded text-neon-blue transition-colors"
                    >
                      <Volume2 className="w-3 h-3" />
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}

          {isProcessing && (
            <div className="flex justify-start">
              <div className="bg-neon-blue/10 border border-neon-blue/30 rounded-xl px-4 py-3">
                <div className="flex items-center gap-2">
                  <Loader2 className="w-4 h-4 text-neon-blue animate-spin" />
                  <span className="text-sm text-blue-200">Processing...</span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Recording Button */}
        <div className="flex justify-center">
          <button
            onClick={isRecording ? stopRecording : startRecording}
            disabled={isProcessing}
            className={`relative w-20 h-20 rounded-full flex items-center justify-center transition-all ${
              isRecording
                ? "bg-red-500/20 border-2 border-red-500 animate-pulse"
                : "bg-neon-pink/20 border-2 border-neon-pink hover:bg-neon-pink/30"
            } disabled:opacity-50`}
          >
            {isRecording ? (
              <MicOff className="w-8 h-8 text-red-400" />
            ) : (
              <Mic className="w-8 h-8 text-neon-pink" />
            )}
            {isRecording && (
              <div className="absolute inset-0 rounded-full border-2 border-red-500 animate-ping" />
            )}
          </button>
        </div>

        <p className="text-center text-xs text-gray-500 mt-3">
          {isRecording
            ? "Tap to stop recording"
            : "Tap to start speaking"}
        </p>

        {error && (
          <div className="mt-4 p-3 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 text-sm text-center flex items-center justify-center gap-2">
            <AlertCircle className="w-4 h-4" />
            {error}
          </div>
        )}
      </div>
    </div>
  );
}
