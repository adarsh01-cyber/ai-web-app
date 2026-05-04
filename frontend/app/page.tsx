"use client";

import { useState, useEffect, useCallback } from "react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/app/components/ui/tabs";
import BlueprintConverter from "@/app/components/BlueprintConverter";
import VoiceAssistant from "@/app/components/VoiceAssistant";
import AIChatbot from "@/app/components/AIChatbot";
import PersonaView from "@/app/components/PersonaView";
import { Cpu, Image, Mic, MessageSquare, User } from "lucide-react";

export default function Home() {
  const [activeTab, setActiveTab] = useState("persona");
  const [sessionId, setSessionId] = useState("");
  const [personaData, setPersonaData] = useState<any>(null);

  useEffect(() => {
    const stored = typeof window !== "undefined" ? localStorage.getItem("aura_session_id") : null;
    const sid = stored || crypto.randomUUID();
    if (!stored && typeof window !== "undefined") {
      localStorage.setItem("aura_session_id", sid);
    }
    setSessionId(sid);
  }, []);

  const handlePersonaCreated = useCallback((data: any) => {
    setPersonaData(data);
  }, []);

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
            <div className="relative">
              <Cpu className="w-10 h-10 text-neon-blue" />
              <div className="absolute inset-0 w-10 h-10 rounded-full bg-neon-blue/20 animate-ping" />
            </div>
            <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-neon-blue via-neon-pink to-neon-green bg-clip-text text-transparent">
              AURA
            </h1>
          </div>
          <p className="text-gray-400 text-lg max-w-2xl mx-auto">
            Living Digital Presence — Identity, Memory, Emotion, Voice
          </p>
          <div className="flex items-center justify-center gap-2 mt-2">
            <span className="w-2 h-2 rounded-full bg-neon-green animate-pulse" />
            <span className="text-neon-green/70 text-xs uppercase tracking-widest">Presence Active</span>
          </div>
        </header>

        {/* Main Tabs */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full max-w-3xl mx-auto grid-cols-4 mb-8 bg-[#111118] border border-[#1a1a2e] rounded-xl p-1">
            <TabsTrigger
              value="persona"
              className="flex items-center gap-2 py-3 px-4 rounded-lg data-[state=active]:bg-neon-blue/10 data-[state=active]:text-neon-blue data-[state=active]:border data-[state=active]:border-neon-blue/30 transition-all"
            >
              <User className="w-4 h-4" />
              <span className="hidden sm:inline">Persona</span>
            </TabsTrigger>
            <TabsTrigger
              value="chat"
              className="flex items-center gap-2 py-3 px-4 rounded-lg data-[state=active]:bg-neon-green/10 data-[state=active]:text-neon-green data-[state=active]:border data-[state=active]:border-neon-green/30 transition-all"
            >
              <MessageSquare className="w-4 h-4" />
              <span className="hidden sm:inline">Chat</span>
            </TabsTrigger>
            <TabsTrigger
              value="voice"
              className="flex items-center gap-2 py-3 px-4 rounded-lg data-[state=active]:bg-neon-pink/10 data-[state=active]:text-neon-pink data-[state=active]:border data-[state=active]:border-neon-pink/30 transition-all"
            >
              <Mic className="w-4 h-4" />
              <span className="hidden sm:inline">Voice</span>
            </TabsTrigger>
            <TabsTrigger
              value="blueprint"
              className="flex items-center gap-2 py-3 px-4 rounded-lg data-[state=active]:bg-cyber-400/10 data-[state=active]:text-cyber-400 data-[state=active]:border data-[state=active]:border-cyber-400/30 transition-all"
            >
              <Image className="w-4 h-4" />
              <span className="hidden sm:inline">Blueprint</span>
            </TabsTrigger>
          </TabsList>

          <TabsContent value="persona" className="mt-0">
            <PersonaView
              sessionId={sessionId}
              onPersonaCreated={handlePersonaCreated}
              personaData={personaData}
            />
          </TabsContent>

          <TabsContent value="chat" className="mt-0">
            <AIChatbot sessionId={sessionId} personaData={personaData} />
          </TabsContent>

          <TabsContent value="voice" className="mt-0">
            <VoiceAssistant sessionId={sessionId} />
          </TabsContent>

          <TabsContent value="blueprint" className="mt-0">
            <BlueprintConverter />
          </TabsContent>
        </Tabs>
      </div>
    </main>
  );
}
