"use client";

import { useState } from "react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/app/components/ui/tabs";
import BlueprintConverter from "@/app/components/BlueprintConverter";
import VoiceAssistant from "@/app/components/VoiceAssistant";
import AIChatbot from "@/app/components/AIChatbot";
import { Cpu, Image, Mic, MessageSquare } from "lucide-react";

export default function Home() {
  const [activeTab, setActiveTab] = useState("blueprint");

  return (
    <main className="min-h-screen bg-[#0a0a0f] relative overflow-hidden">
      {/* Animated background grid */}
      <div className="absolute inset-0 opacity-10 pointer-events-none">
        <div
          className="w-full h-full"
          style={{
            backgroundImage: `
              linear-gradient(rgba(0, 243, 255, 0.1) 1px, transparent 1px),
              linear-gradient(90deg, rgba(0, 243, 255, 0.1) 1px, transparent 1px)
            `,
            backgroundSize: "50px 50px",
          }}
        />
      </div>

      {/* Floating particles */}
      <div className="absolute inset-0 pointer-events-none overflow-hidden">
        {Array.from({ length: 20 }).map((_, i) => (
          <div
            key={i}
            className="absolute w-1 h-1 bg-neon-blue rounded-full animate-pulse"
            style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
              animationDelay: `${Math.random() * 5}s`,
              opacity: 0.3 + Math.random() * 0.5,
            }}
          />
        ))}
      </div>

      <div className="relative z-10 max-w-7xl mx-auto px-4 py-8">
        {/* Header */}
        <header className="text-center mb-10">
          <div className="inline-flex items-center gap-3 mb-4">
            <Cpu className="w-10 h-10 text-neon-blue" />
            <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-neon-blue via-neon-pink to-neon-green bg-clip-text text-transparent">
              AI NEXUS
            </h1>
          </div>
          <p className="text-gray-400 text-lg max-w-2xl mx-auto">
            Next-Generation AI Hub — Blueprint Conversion, Voice Assistant & Intelligent Chat
          </p>
        </header>

        {/* Main Tabs */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full max-w-2xl mx-auto grid-cols-3 mb-8 bg-[#111118] border border-[#1a1a2e] rounded-xl p-1">
            <TabsTrigger
              value="blueprint"
              className="flex items-center gap-2 py-3 px-4 rounded-lg data-[state=active]:bg-neon-blue/10 data-[state=active]:text-neon-blue data-[state=active]:border data-[state=active]:border-neon-blue/30 transition-all"
            >
              <Image className="w-4 h-4" />
              <span className="hidden sm:inline">Blueprint</span>
            </TabsTrigger>
            <TabsTrigger
              value="voice"
              className="flex items-center gap-2 py-3 px-4 rounded-lg data-[state=active]:bg-neon-pink/10 data-[state=active]:text-neon-pink data-[state=active]:border data-[state=active]:border-neon-pink/30 transition-all"
            >
              <Mic className="w-4 h-4" />
              <span className="hidden sm:inline">Voice</span>
            </TabsTrigger>
            <TabsTrigger
              value="chat"
              className="flex items-center gap-2 py-3 px-4 rounded-lg data-[state=active]:bg-neon-green/10 data-[state=active]:text-neon-green data-[state=active]:border data-[state=active]:border-neon-green/30 transition-all"
            >
              <MessageSquare className="w-4 h-4" />
              <span className="hidden sm:inline">AI Chat</span>
            </TabsTrigger>
          </TabsList>

          <TabsContent value="blueprint" className="mt-0">
            <BlueprintConverter />
          </TabsContent>

          <TabsContent value="voice" className="mt-0">
            <VoiceAssistant />
          </TabsContent>

          <TabsContent value="chat" className="mt-0">
            <AIChatbot />
          </TabsContent>
        </Tabs>
      </div>
    </main>
  );
}
