"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import {
  Send,
  Bot,
  User,
  Volume2,
  Search,
  Loader2,
  Globe,
  Trash2,
  Zap,
  Heart,
  Brain,
} from "lucide-react";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  id: string;
  sources?: string[];
  emotion?: string;
  responseMode?: string;
  audioUrl?: string;
  videoUrl?: string;
}

interface AIChatbotProps {
  sessionId: string;
  personaData?: any;
}

const EMOTION_ICONS: Record<string, string> = {
  neutral: "~",
  happy: ":)",
  sad: ":(",
  frustrated: ">:|",
  curious: "?",
  excited: ":D",
  confused: ":S",
  anxious: ":/",
};

const EMOTION_COLORS: Record<string, string> = {
  neutral: "text-gray-400",
  happy: "text-neon-green",
  sad: "text-blue-400",
  frustrated: "text-red-400",
  curious: "text-neon-yellow",
  excited: "text-neon-pink",
  confused: "text-orange-400",
  anxious: "text-purple-400",
};

export default function AIChatbot({ sessionId, personaData }: AIChatbotProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [useSearch, setUseSearch] = useState(false);
  const [useStreaming, setUseStreaming] = useState(true);
  const [error, setError] = useState("");
  const [currentEmotion, setCurrentEmotion] = useState("neutral");
  const [personaState, setPersonaState] = useState("idle");
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const streamAbortRef = useRef<AbortController | null>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const sendMessage = async () => {
    if (!input.trim() || isLoading || isStreaming) return;

    const userMessage: ChatMessage = {
      role: "user",
      content: input.trim(),
      id: Date.now().toString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setError("");
    setPersonaState("thinking");

    // Natural thinking delay (300-800ms)
    const thinkDelay = 300 + Math.random() * 500;
    await new Promise((resolve) => setTimeout(resolve, thinkDelay));

    if (useStreaming) {
      await sendStreamingMessage(userMessage);
    } else {
      await sendRegularMessage(userMessage);
    }
  };

  const sendStreamingMessage = async (userMessage: ChatMessage) => {
    setIsStreaming(true);
    setPersonaState("responding");

    const assistantId = (Date.now() + 1).toString();
    const assistantMessage: ChatMessage = {
      role: "assistant",
      content: "",
      id: assistantId,
      emotion: "neutral",
    };

    setMessages((prev) => [...prev, assistantMessage]);

    try {
      const abortController = new AbortController();
      streamAbortRef.current = abortController;

      const response = await fetch("/api/chat/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: userMessage.content,
          session_id: sessionId,
          use_search: useSearch,
        }),
        signal: abortController.signal,
      });

      if (!response.ok) {
        throw new Error("Failed to get streaming response");
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) throw new Error("No response body");

      let fullContent = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split("\n");

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            try {
              const data = JSON.parse(line.slice(6));

              if (data.token) {
                fullContent += data.token;
                setMessages((prev) =>
                  prev.map((msg) =>
                    msg.id === assistantId
                      ? { ...msg, content: fullContent }
                      : msg
                  )
                );
              }

              if (data.emotion) {
                setCurrentEmotion(data.emotion);
                setMessages((prev) =>
                  prev.map((msg) =>
                    msg.id === assistantId
                      ? { ...msg, emotion: data.emotion }
                      : msg
                  )
                );
              }

              if (data.persona_state) {
                setPersonaState(data.persona_state);
              }

              if (data.done) {
                setPersonaState("idle");
              }
            } catch {
              // Skip malformed chunks
            }
          }
        }
      }
    } catch (err: any) {
      if (err.name !== "AbortError") {
        setError(err.message || "Streaming failed");
      }
    } finally {
      setIsStreaming(false);
      setPersonaState("idle");
      streamAbortRef.current = null;
    }
  };

  const sendRegularMessage = async (userMessage: ChatMessage) => {
    setIsLoading(true);
    setPersonaState("responding");

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: userMessage.content,
          session_id: sessionId,
          history: messages.map((m) => ({ role: m.role, content: m.content })),
          use_search: useSearch,
        }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || "Failed to get response");
      }

      const data = await response.json();

      const assistantMessage: ChatMessage = {
        role: "assistant",
        content: data.response,
        id: (Date.now() + 1).toString(),
        sources: data.sources,
        emotion: data.emotion,
        responseMode: data.response_mode,
        audioUrl: data.audio_url,
        videoUrl: data.video_url,
      };

      setMessages((prev) => [...prev, assistantMessage]);
      setCurrentEmotion(data.emotion || "neutral");

      // Auto-play audio if voice/video response
      if (data.audio_url && data.response_mode !== "text") {
        playAudio(data.audio_url);
      }
    } catch (err: any) {
      setError(err.message || "Failed to get response");
    } finally {
      setIsLoading(false);
      setPersonaState("idle");
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const playAudio = async (audioUrl: string) => {
    try {
      const audio = new Audio(audioUrl);
      await audio.play();
    } catch (e) {
      console.error("Audio playback failed:", e);
    }
  };

  const playTTS = async (text: string) => {
    try {
      const response = await fetch("/api/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, language: "en" }),
      });

      if (!response.ok) return;

      const data = await response.json();
      if (data.audio) {
        playAudio(data.audio);
      }
    } catch (e) {
      console.error("TTS playback failed:", e);
    }
  };

  const clearChat = () => {
    // Abort any ongoing stream
    if (streamAbortRef.current) {
      streamAbortRef.current.abort();
    }
    setMessages([]);
    setError("");
    setCurrentEmotion("neutral");

    // Clear server-side memory
    if (sessionId) {
      fetch(`/api/memory/${sessionId}`, { method: "DELETE" }).catch(() => {});
    }
  };

  return (
    <div className="max-w-3xl mx-auto">
      <div className="glass-panel rounded-2xl p-6 md:p-8 flex flex-col h-[650px]">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <div className="text-center flex-1">
            <h2 className="text-2xl font-bold text-neon-green mb-1 flex items-center justify-center gap-2">
              <Brain className="w-6 h-6" />
              AURA Chat
            </h2>
            <div className="flex items-center justify-center gap-3 text-xs text-gray-500">
              <span className="flex items-center gap-1">
                <Heart className={`w-3 h-3 ${EMOTION_COLORS[currentEmotion] || "text-gray-400"}`} />
                {currentEmotion}
              </span>
              <span className="flex items-center gap-1">
                <Zap className="w-3 h-3 text-neon-blue" />
                {personaState}
              </span>
            </div>
          </div>
          <button
            onClick={clearChat}
            className="p-2 hover:bg-red-500/20 rounded-lg text-red-400 transition-colors"
            title="Clear chat"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>

        {/* Messages Area */}
        <div className="flex-1 bg-[#0a0a0f] rounded-xl border border-gray-800 overflow-y-auto p-4 mb-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-16">
              <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-neon-green/10 flex items-center justify-center">
                <Bot className="w-8 h-8 text-neon-green/50" />
              </div>
              <p className="text-gray-500 text-sm mb-1">AURA is present</p>
              <p className="text-gray-600 text-xs">
                I remember you. I adapt. I feel. Let&apos;s talk.
              </p>
            </div>
          )}

          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[85%] rounded-xl px-4 py-3 ${
                  msg.role === "user"
                    ? "bg-neon-green/10 border border-neon-green/30 text-green-100"
                    : "bg-gray-800/50 border border-gray-700 text-gray-200"
                }`}
              >
                <div className="flex items-start gap-2">
                  {msg.role === "assistant" && (
                    <Bot className="w-4 h-4 text-neon-blue mt-1 shrink-0" />
                  )}
                  <div className="flex-1 min-w-0">
                    <p className="text-sm whitespace-pre-wrap break-words">{msg.content}</p>

                    {/* Streaming cursor */}
                    {isStreaming && msg.id === messages[messages.length - 1]?.id && msg.role === "assistant" && (
                      <span className="inline-block w-2 h-4 bg-neon-blue/80 animate-pulse ml-0.5" />
                    )}

                    {/* Emotion badge */}
                    {msg.emotion && msg.role === "assistant" && (
                      <span className={`text-xs mt-1 inline-block ${EMOTION_COLORS[msg.emotion] || "text-gray-500"}`}>
                        {EMOTION_ICONS[msg.emotion] || ""} {msg.emotion}
                      </span>
                    )}

                    {/* Sources */}
                    {msg.sources && msg.sources.length > 0 && (
                      <div className="mt-2 pt-2 border-t border-gray-700">
                        <p className="text-xs text-gray-500 flex items-center gap-1">
                          <Globe className="w-3 h-3" />
                          Sources:
                        </p>
                        {msg.sources.map((source, i) => (
                          <span key={i} className="text-xs text-neon-blue/60 block truncate">
                            {source}
                          </span>
                        ))}
                      </div>
                    )}

                    {/* Audio/Video controls */}
                    {msg.role === "assistant" && msg.content && (
                      <div className="mt-2 flex items-center gap-2">
                        <button
                          onClick={() =>
                            msg.audioUrl ? playAudio(msg.audioUrl) : playTTS(msg.content)
                          }
                          className="text-gray-500 hover:text-neon-blue transition-colors"
                          title="Play audio"
                        >
                          <Volume2 className="w-3.5 h-3.5" />
                        </button>

                        {msg.videoUrl && (
                          <video
                            src={msg.videoUrl}
                            className="mt-2 rounded-lg max-w-full"
                            controls
                            style={{ maxHeight: "200px" }}
                          />
                        )}
                      </div>
                    )}
                  </div>
                  {msg.role === "user" && (
                    <User className="w-4 h-4 text-neon-green mt-1 shrink-0" />
                  )}
                </div>
              </div>
            </div>
          ))}

          {/* Thinking indicator */}
          {(isLoading || (isStreaming && messages[messages.length - 1]?.content === "")) && (
            <div className="flex justify-start">
              <div className="bg-gray-800/50 border border-gray-700 rounded-xl px-4 py-3">
                <div className="flex items-center gap-2">
                  <Bot className="w-4 h-4 text-neon-blue" />
                  <div className="flex gap-1">
                    <span className="w-2 h-2 bg-neon-blue/60 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                    <span className="w-2 h-2 bg-neon-blue/60 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                    <span className="w-2 h-2 bg-neon-blue/60 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                  </div>
                  <span className="text-xs text-gray-500 ml-1">AURA is thinking...</span>
                </div>
              </div>
            </div>
          )}

          {error && (
            <div className="p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">
              {error}
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Controls Bar */}
        <div className="flex items-center gap-2 mb-3">
          <button
            onClick={() => setUseSearch(!useSearch)}
            className={`flex items-center gap-1 px-3 py-1 rounded-full text-xs transition-all ${
              useSearch
                ? "bg-neon-blue/20 text-neon-blue border border-neon-blue/30"
                : "bg-gray-800 text-gray-500 border border-gray-700"
            }`}
          >
            <Search className="w-3 h-3" />
            Web Search
          </button>
          <button
            onClick={() => setUseStreaming(!useStreaming)}
            className={`flex items-center gap-1 px-3 py-1 rounded-full text-xs transition-all ${
              useStreaming
                ? "bg-neon-green/20 text-neon-green border border-neon-green/30"
                : "bg-gray-800 text-gray-500 border border-gray-700"
            }`}
          >
            <Zap className="w-3 h-3" />
            Stream
          </button>
        </div>

        {/* Input Area */}
        <div className="flex gap-3">
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Talk to AURA..."
            rows={1}
            className="flex-1 bg-[#0a0a0f] border border-gray-700 rounded-xl px-4 py-3 text-sm text-gray-200 resize-none focus:outline-none focus:border-neon-green/50 transition-colors placeholder:text-gray-600"
          />
          <button
            onClick={sendMessage}
            disabled={!input.trim() || isLoading || isStreaming}
            className="p-3 rounded-xl bg-neon-green/20 border border-neon-green/30 text-neon-green hover:bg-neon-green/30 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
          >
            {isLoading || isStreaming ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
