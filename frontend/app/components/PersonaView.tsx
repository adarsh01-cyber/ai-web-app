"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import {
  Upload,
  User,
  Loader2,
  Sparkles,
  Mic,
  Shield,
  Zap,
} from "lucide-react";

interface PersonaViewProps {
  sessionId: string;
  onPersonaCreated: (data: any) => void;
  personaData: any;
}

type PersonaState = "idle" | "listening" | "thinking" | "responding";

export default function PersonaView({
  sessionId,
  onPersonaCreated,
  personaData,
}: PersonaViewProps) {
  const [isCreating, setIsCreating] = useState(false);
  const [personaState, setPersonaState] = useState<PersonaState>("idle");
  const [error, setError] = useState("");
  const [name, setName] = useState("AURA");
  const [showConsent, setShowConsent] = useState(false);
  const [consentGranted, setConsentGranted] = useState(false);
  const [voiceUploading, setVoiceUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const voiceInputRef = useRef<HTMLInputElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animFrameRef = useRef<number>(0);
  const blueprintImgRef = useRef<HTMLImageElement | null>(null);

  // Presence loop animation
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const w = canvas.width;
    const h = canvas.height;
    let time = 0;

    const stateConfigs: Record<PersonaState, any> = {
      idle: { breathRate: 3, glowPulse: 4, neuralActivity: 0.2, motionScale: 0.3, lineOpacity: 0.4 },
      listening: { breathRate: 2.5, glowPulse: 2, neuralActivity: 0.5, motionScale: 0.5, lineOpacity: 0.6 },
      thinking: { breathRate: 2, glowPulse: 1, neuralActivity: 0.9, motionScale: 0.7, lineOpacity: 0.8 },
      responding: { breathRate: 2.5, glowPulse: 1.5, neuralActivity: 0.6, motionScale: 0.4, lineOpacity: 0.7 },
    };

    const neuralNodes: { x: number; y: number; vx: number; vy: number }[] = [];
    for (let i = 0; i < 20; i++) {
      neuralNodes.push({
        x: Math.random() * w,
        y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
      });
    }

    function animate() {
      time += 0.016;
      const config = stateConfigs[personaState];
      const breath = Math.sin(time * config.breathRate) * config.motionScale;

      // Clear
      ctx!.fillStyle = "rgba(3, 10, 30, 0.15)";
      ctx!.fillRect(0, 0, w, h);

      // Draw blueprint image if available
      if (blueprintImgRef.current) {
        const img = blueprintImgRef.current;
        const scale = Math.min(w / img.width, h / img.height) * 0.8;
        const iw = img.width * scale;
        const ih = img.height * scale;
        const ix = (w - iw) / 2;
        const iy = (h - ih) / 2 + breath * 3;

        ctx!.globalAlpha = 0.7 + Math.sin(time * config.glowPulse) * 0.15;
        ctx!.drawImage(img, ix, iy, iw, ih);
        ctx!.globalAlpha = 1;

        // Glow effect around image
        const glowIntensity = 0.3 + Math.sin(time * config.glowPulse) * 0.2;
        ctx!.shadowColor = `rgba(0, 243, 255, ${glowIntensity})`;
        ctx!.shadowBlur = 20 + Math.sin(time * 2) * 10;
        ctx!.strokeStyle = `rgba(0, 243, 255, ${0.1 + glowIntensity * 0.2})`;
        ctx!.lineWidth = 1;
        ctx!.strokeRect(ix - 2, iy - 2, iw + 4, ih + 4);
        ctx!.shadowBlur = 0;
      }

      // Neural network lines
      ctx!.strokeStyle = `rgba(0, 243, 255, ${config.lineOpacity * 0.3})`;
      ctx!.lineWidth = 0.5;

      for (let i = 0; i < neuralNodes.length; i++) {
        const node = neuralNodes[i];
        node.x += node.vx * config.neuralActivity;
        node.y += node.vy * config.neuralActivity;

        // Bounce off walls
        if (node.x < 0 || node.x > w) node.vx *= -1;
        if (node.y < 0 || node.y > h) node.vy *= -1;
        node.x = Math.max(0, Math.min(w, node.x));
        node.y = Math.max(0, Math.min(h, node.y));

        // Connect nearby nodes
        for (let j = i + 1; j < neuralNodes.length; j++) {
          const other = neuralNodes[j];
          const dx = node.x - other.x;
          const dy = node.y - other.y;
          const dist = Math.sqrt(dx * dx + dy * dy);

          if (dist < 150) {
            const alpha = (1 - dist / 150) * config.lineOpacity * 0.4;
            ctx!.strokeStyle = `rgba(0, 243, 255, ${alpha})`;
            ctx!.beginPath();
            ctx!.moveTo(node.x, node.y);
            ctx!.lineTo(other.x, other.y);
            ctx!.stroke();
          }
        }

        // Draw nodes with pulse
        const nodeSize = 1.5 + Math.sin(time * 3 + i) * 0.5 * config.neuralActivity;
        const nodeAlpha = 0.3 + config.neuralActivity * 0.5;
        ctx!.fillStyle = `rgba(0, 243, 255, ${nodeAlpha})`;
        ctx!.beginPath();
        ctx!.arc(node.x, node.y, nodeSize, 0, Math.PI * 2);
        ctx!.fill();
      }

      // Breathing ring (central presence indicator when no image)
      if (!blueprintImgRef.current) {
        const cx = w / 2;
        const cy = h / 2;
        const baseRadius = 60;
        const radius = baseRadius + breath * 8;
        const glowAmount = 0.3 + Math.sin(time * config.glowPulse) * 0.2;

        // Outer glow ring
        const gradient = ctx!.createRadialGradient(cx, cy, radius - 10, cx, cy, radius + 30);
        gradient.addColorStop(0, `rgba(0, 243, 255, ${glowAmount * 0.5})`);
        gradient.addColorStop(0.5, `rgba(0, 243, 255, ${glowAmount * 0.2})`);
        gradient.addColorStop(1, "rgba(0, 243, 255, 0)");
        ctx!.fillStyle = gradient;
        ctx!.beginPath();
        ctx!.arc(cx, cy, radius + 30, 0, Math.PI * 2);
        ctx!.fill();

        // Main ring
        ctx!.strokeStyle = `rgba(0, 243, 255, ${0.5 + glowAmount})`;
        ctx!.lineWidth = 2;
        ctx!.beginPath();
        ctx!.arc(cx, cy, radius, 0, Math.PI * 2);
        ctx!.stroke();

        // Inner spinning arc
        const arcStart = time * 0.5;
        ctx!.strokeStyle = `rgba(255, 0, 255, ${0.3 + glowAmount * 0.3})`;
        ctx!.lineWidth = 1.5;
        ctx!.beginPath();
        ctx!.arc(cx, cy, radius - 12, arcStart, arcStart + Math.PI * 0.8);
        ctx!.stroke();

        // State text
        ctx!.fillStyle = `rgba(0, 243, 255, ${0.5 + glowAmount * 0.5})`;
        ctx!.font = "10px monospace";
        ctx!.textAlign = "center";
        const stateLabel = personaState.toUpperCase();
        ctx!.fillText(stateLabel, cx, cy + radius + 45);
      }

      // Scan line effect
      const scanY = (time * 40 * config.breathRate) % h;
      ctx!.strokeStyle = `rgba(0, 243, 255, ${0.05 * config.lineOpacity})`;
      ctx!.lineWidth = 1;
      ctx!.beginPath();
      ctx!.moveTo(0, scanY);
      ctx!.lineTo(w, scanY);
      ctx!.stroke();

      animFrameRef.current = requestAnimationFrame(animate);
    }

    animate();

    return () => {
      if (animFrameRef.current) {
        cancelAnimationFrame(animFrameRef.current);
      }
    };
  }, [personaState]);

  // Load blueprint image when persona data changes
  useEffect(() => {
    if (personaData?.blueprint?.blueprint_image) {
      const img = new window.Image();
      img.onload = () => {
        blueprintImgRef.current = img;
      };
      img.src = personaData.blueprint.blueprint_image;
    }
  }, [personaData]);

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.type.startsWith("image/")) {
      setError("Please upload a valid image file");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("File size must be less than 10MB");
      return;
    }

    if (!consentGranted) {
      setShowConsent(true);
      return;
    }

    await createPersona(file);
  };

  const createPersona = async (file: File) => {
    setIsCreating(true);
    setError("");
    setPersonaState("thinking");

    try {
      const formData = new FormData();
      formData.append("image", file);
      formData.append("name", name);
      formData.append("personality_type", "adaptive");

      const response = await fetch("/api/persona/create", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || "Failed to create persona");
      }

      const data = await response.json();
      onPersonaCreated(data);
      setPersonaState("idle");
    } catch (err: any) {
      setError(err.message || "Failed to create persona");
      setPersonaState("idle");
    } finally {
      setIsCreating(false);
    }
  };

  const handleVoiceUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!personaData?.persona?.persona_id) {
      setError("Create a persona first before adding voice");
      return;
    }

    setVoiceUploading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("audio", file);
      formData.append("persona_id", personaData.persona.persona_id);
      formData.append("user_id", sessionId);

      const response = await fetch("/api/voice/profile", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json();
        if (data.consent_required) {
          setShowConsent(true);
          return;
        }
        throw new Error(data.detail || "Failed to create voice profile");
      }
    } catch (err: any) {
      setError(err.message || "Failed to upload voice");
    } finally {
      setVoiceUploading(false);
    }
  };

  const grantConsent = async (type: string) => {
    try {
      await fetch("/api/consent", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: sessionId,
          consent_type: type,
          granted: true,
        }),
      });
      setConsentGranted(true);
      setShowConsent(false);
    } catch {
      setError("Failed to record consent");
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="glass-panel rounded-2xl p-6 md:p-8">
        <div className="text-center mb-6">
          <h2 className="text-2xl font-bold text-neon-blue mb-2 flex items-center justify-center gap-2">
            <Sparkles className="w-6 h-6" />
            Digital Persona
          </h2>
          <p className="text-gray-400 text-sm">
            Upload your image to create a living blueprint persona
          </p>
        </div>

        {/* Consent Modal */}
        {showConsent && (
          <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4">
            <div className="glass-panel rounded-2xl p-6 max-w-md w-full border border-neon-blue/30">
              <div className="flex items-center gap-2 mb-4">
                <Shield className="w-5 h-5 text-neon-blue" />
                <h3 className="text-lg font-bold text-neon-blue">Consent Required</h3>
              </div>
              <p className="text-gray-300 text-sm mb-4">
                Creating a persona involves processing your uploaded image to generate
                a stylized digital representation. Your original image is stored securely.
              </p>
              <div className="flex gap-3">
                <button
                  onClick={() => grantConsent("persona_creation")}
                  className="flex-1 py-2 px-4 bg-neon-blue/20 border border-neon-blue/40 rounded-lg text-neon-blue hover:bg-neon-blue/30 transition-colors text-sm"
                >
                  I Consent
                </button>
                <button
                  onClick={() => setShowConsent(false)}
                  className="flex-1 py-2 px-4 bg-gray-800 border border-gray-700 rounded-lg text-gray-400 hover:bg-gray-700 transition-colors text-sm"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Persona Canvas - Presence Loop */}
        <div className="relative mb-6">
          <canvas
            ref={canvasRef}
            width={600}
            height={400}
            className="w-full rounded-xl border border-[#1a1a2e] bg-[#030a1e]"
            style={{ maxHeight: "400px" }}
          />

          {/* State indicator */}
          <div className="absolute top-3 right-3 flex items-center gap-2 bg-black/50 rounded-full px-3 py-1">
            <span
              className={`w-2 h-2 rounded-full ${
                personaState === "idle"
                  ? "bg-neon-green animate-pulse"
                  : personaState === "thinking"
                  ? "bg-neon-yellow animate-ping"
                  : personaState === "listening"
                  ? "bg-neon-pink animate-pulse"
                  : "bg-neon-blue animate-pulse"
              }`}
            />
            <span className="text-xs text-gray-400 uppercase tracking-wider">
              {personaState}
            </span>
          </div>
        </div>

        {/* Controls */}
        <div className="grid md:grid-cols-2 gap-4">
          {/* Image Upload */}
          <div>
            <label className="block text-sm text-gray-400 mb-2">Persona Name</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full bg-[#0a0a0f] border border-gray-700 rounded-lg px-3 py-2 text-gray-200 text-sm mb-3 focus:border-neon-blue/50 focus:outline-none transition-colors"
              placeholder="Enter persona name"
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              disabled={isCreating}
              className="w-full flex items-center justify-center gap-2 py-3 px-4 border-2 border-dashed border-neon-blue/30 rounded-xl text-neon-blue/70 hover:border-neon-blue/60 hover:bg-neon-blue/5 transition-all disabled:opacity-50"
            >
              {isCreating ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Creating Persona...
                </>
              ) : (
                <>
                  <Upload className="w-5 h-5" />
                  Upload Face Image
                </>
              )}
            </button>
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              onChange={handleImageUpload}
              className="hidden"
            />
          </div>

          {/* Voice Upload */}
          <div>
            <label className="block text-sm text-gray-400 mb-2">Voice Profile (Optional)</label>
            <p className="text-xs text-gray-500 mb-3">
              Upload a 10-30 second voice sample for voice cloning
            </p>
            <button
              onClick={() => voiceInputRef.current?.click()}
              disabled={voiceUploading || !personaData}
              className="w-full flex items-center justify-center gap-2 py-3 px-4 border-2 border-dashed border-neon-pink/30 rounded-xl text-neon-pink/70 hover:border-neon-pink/60 hover:bg-neon-pink/5 transition-all disabled:opacity-50"
            >
              {voiceUploading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Processing Voice...
                </>
              ) : (
                <>
                  <Mic className="w-5 h-5" />
                  Upload Voice Sample
                </>
              )}
            </button>
            <input
              ref={voiceInputRef}
              type="file"
              accept="audio/*"
              onChange={handleVoiceUpload}
              className="hidden"
            />
          </div>
        </div>

        {/* Error */}
        {error && (
          <div className="mt-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">
            {error}
          </div>
        )}

        {/* Persona Info */}
        {personaData?.persona && (
          <div className="mt-6 p-4 bg-[#0a0a0f] rounded-xl border border-[#1a1a2e]">
            <div className="flex items-center gap-3 mb-3">
              <Zap className="w-5 h-5 text-neon-blue" />
              <h3 className="text-sm font-bold text-neon-blue">Persona Active</h3>
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div className="text-gray-500">Name</div>
              <div className="text-gray-300">{personaData.persona.name}</div>
              <div className="text-gray-500">Style</div>
              <div className="text-gray-300">{personaData.persona.visual_style}</div>
              <div className="text-gray-500">Personality</div>
              <div className="text-gray-300">{personaData.persona.personality_type}</div>
              <div className="text-gray-500">Voice</div>
              <div className="text-gray-300">
                {personaData.persona.has_voice ? "Cloned" : "Default"}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
