"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Send, Bot, User, Volume2, Search, Loader2, Globe, Trash2 } from "lucide-react";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  id: string;
  sources?: string[];
}

export default function AIChatbot() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [useSearch, setUseSearch] = useState(false);
  const [error, setError] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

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
    if (!input.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      role: "user",
      content: input.trim(),
      id: Date.now().toString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);
    setError("");

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: userMessage.content,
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
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err: any) {
      setError(err.message || "Failed to get response");
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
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
        const audio = new Audio(data.audio);
        await audio.play();
      }
    } catch (e) {
      console.error("TTS playback failed:", e);
    }
  };

  const clearChat = () => {
    setMessages([]);
    setError("");
  };

  return (
    <div className="max-w-3xl mx-auto">
      <div className="glass-panel rounded-2xl p-6 md:p-8 flex flex-col h-[600px]">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <div className="text-center flex-1">
            <h2 className="text-2xl font-bold text-neon-green mb-1 flex items-center justify-center gap-2">
              <Bot className="w-6 h-6" />
              AI Chatbot
            </h2>
            <p className="text-gray-400 text-xs">
              With memory, internet search & text-to-speech
            </p>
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
              <p className="text-gray-500 text-sm mb-1">Start a conversation</p>
              <p className="text-gray-600 text-xs">
                Ask me anything — I can search the web and remember context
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
                  <div className="mt-0.5">
                    {msg.role === "user" ? (
                      <User className="w-4 h-4 text-neon-green" />
                    ) : (
                      <Bot className="w-4 h-4 text-neon-blue" />
                    )}
                  </div>
                  <div className="flex-1">
                    <p className="text-sm leading-relaxed whitespace-pre-wrap">
                      {msg.content}
                    </p>
                    {msg.sources && msg.sources.length > 0 && (
                      <div className="mt-2 pt-2 border-t border-gray-700">
                        <p className="text-xs text-gray-500 mb-1">Sources:</p>
                        <div className="flex flex-wrap gap-1">
                          {msg.sources.map((source, i) => (
                            <span
                              key={i}
                              className="text-xs bg-neon-blue/10 text-neon-blue px-2 py-0.5 rounded"
                            >
                              {source}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                  {msg.role === "assistant" && (
                    <button
                      onClick={() => playTTS(msg.content)}
                      className="mt-0.5 p-1 hover:bg-neon-blue/20 rounded text-neon-blue transition-colors"
                    >
                      <Volume2 className="w-3 h-3" />
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}

          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-gray-800/50 border border-gray-700 rounded-xl px-4 py-3">
                <div className="flex items-center gap-2">
                  <Loader2 className="w-4 h-4 text-neon-green animate-spin" />
                  <span className="text-sm text-gray-400">
                    {useSearch ? "Searching and thinking..." : "Thinking..."}
                  </span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Search Toggle */}
        <div className="flex items-center gap-2 mb-3 px-1">
          <button
            onClick={() => setUseSearch(!useSearch)}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
              useSearch
                ? "bg-neon-blue/20 text-neon-blue border border-neon-blue/30"
                : "bg-gray-800 text-gray-400 border border-gray-700 hover:text-gray-300"
            }`}
          >
            <Search className="w-3 h-3" />
            {useSearch ? "Web Search ON" : "Web Search OFF"}
          </button>
          <span className="text-xs text-gray-600">
            Enable to get real-time information from the internet
          </span>
        </div>

        {/* Input Area */}
        <div className="flex gap-2">
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type your message..."
            rows={1}
            className="flex-1 bg-[#111118] border border-gray-700 rounded-xl px-4 py-3 text-sm text-gray-200 placeholder-gray-500 focus:outline-none focus:border-neon-green/50 focus:ring-1 focus:ring-neon-green/20 resize-none"
            style={{ minHeight: "48px", maxHeight: "120px" }}
          />
          <button
            onClick={sendMessage}
            disabled={!input.trim() || isLoading}
            className="px-4 py-3 rounded-xl bg-gradient-to-r from-neon-green to-emerald-500 text-black font-semibold hover:opacity-90 disabled:opacity-30 transition-opacity flex items-center gap-2"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>

        {error && (
          <div className="mt-3 p-2 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 text-xs text-center">
            {error}
          </div>
        )}
      </div>
    </div>
  );
}
