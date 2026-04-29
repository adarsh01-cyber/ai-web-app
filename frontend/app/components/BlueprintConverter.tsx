"use client";

import { useState, useRef, useCallback } from "react";
import { Upload, Download, Loader2, Wand2, X, ImageIcon } from "lucide-react";

export default function BlueprintConverter() {
  const [originalImage, setOriginalImage] = useState<string | null>(null);
  const [blueprintImage, setBlueprintImage] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [progress, setProgress] = useState(0);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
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

    setError("");
    setBlueprintImage(null);

    const reader = new FileReader();
    reader.onload = (event) => {
      setOriginalImage(event.target?.result as string);
    };
    reader.readAsDataURL(file);
  }, []);

  const convertToBlueprint = async () => {
    if (!originalImage) return;

    setIsLoading(true);
    setProgress(0);
    setError("");

    try {
      // Convert base64 to blob
      const base64Data = originalImage.split(",")[1];
      const byteCharacters = atob(base64Data);
      const byteNumbers = new Array(byteCharacters.length);
      for (let i = 0; i < byteCharacters.length; i++) {
        byteNumbers[i] = byteCharacters.charCodeAt(i);
      }
      const byteArray = new Uint8Array(byteNumbers);
      const blob = new Blob([byteArray], { type: "image/png" });

      const formData = new FormData();
      formData.append("image", blob, "upload.png");

      // Simulate progress
      const progressInterval = setInterval(() => {
        setProgress((prev) => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + Math.random() * 15;
        });
      }, 500);

      const response = await fetch("/api/blueprint", {
        method: "POST",
        body: formData,
      });

      clearInterval(progressInterval);
      setProgress(100);

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || "Failed to convert image");
      }

      const data = await response.json();
      setBlueprintImage(data.blueprint_image);
    } catch (err: any) {
      setError(err.message || "Failed to convert image. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const clearImage = () => {
    setOriginalImage(null);
    setBlueprintImage(null);
    setError("");
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const downloadBlueprint = () => {
    if (!blueprintImage) return;
    const link = document.createElement("a");
    link.href = blueprintImage;
    link.download = "futuristic-blueprint.png";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="glass-panel rounded-2xl p-6 md:p-8">
        <div className="text-center mb-6">
          <h2 className="text-2xl font-bold text-neon-blue mb-2 flex items-center justify-center gap-2">
            <Wand2 className="w-6 h-6" />
            Futuristic Blueprint Converter
          </h2>
          <p className="text-gray-400 text-sm">
            Upload any image and transform it into a stunning futuristic blueprint using AI
          </p>
        </div>

        {/* Upload Area */}
        {!originalImage && (
          <div
            onClick={() => fileInputRef.current?.click()}
            className="border-2 border-dashed border-neon-blue/30 rounded-xl p-12 text-center cursor-pointer hover:border-neon-blue/60 hover:bg-neon-blue/5 transition-all group"
          >
            <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-neon-blue/10 flex items-center justify-center group-hover:scale-110 transition-transform">
              <Upload className="w-8 h-8 text-neon-blue" />
            </div>
            <p className="text-lg font-medium text-gray-300 mb-1">
              Click to upload an image
            </p>
            <p className="text-sm text-gray-500">
              Supports PNG, JPG, WEBP up to 10MB
            </p>
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              onChange={handleFileSelect}
              className="hidden"
            />
          </div>
        )}

        {/* Image Preview */}
        {originalImage && (
          <div className="space-y-6">
            <div className="grid md:grid-cols-2 gap-6">
              {/* Original */}
              <div className="relative">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-400 flex items-center gap-1">
                    <ImageIcon className="w-4 h-4" /> Original
                  </span>
                  <button
                    onClick={clearImage}
                    className="p-1 hover:bg-red-500/20 rounded text-red-400 hover:text-red-300 transition-colors"
                  >
                    <X className="w-4 h-4" />
                  </button>
                </div>
                <div className="relative rounded-lg overflow-hidden border border-gray-700">
                  <img
                    src={originalImage}
                    alt="Original"
                    className="w-full h-64 object-contain bg-[#0a0a0f]"
                  />
                </div>
              </div>

              {/* Blueprint Result */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-neon-blue flex items-center gap-1">
                    <Wand2 className="w-4 h-4" /> Blueprint
                  </span>
                  {blueprintImage && (
                    <button
                      onClick={downloadBlueprint}
                      className="p-1 hover:bg-neon-blue/20 rounded text-neon-blue transition-colors"
                    >
                      <Download className="w-4 h-4" />
                    </button>
                  )}
                </div>
                <div className="relative rounded-lg overflow-hidden border border-neon-blue/30 min-h-[256px] bg-[#0a0a0f] flex items-center justify-center">
                  {blueprintImage ? (
                    <img
                      src={blueprintImage}
                      alt="Blueprint"
                      className="w-full h-64 object-contain"
                    />
                  ) : isLoading ? (
                    <div className="text-center p-8">
                      <Loader2 className="w-10 h-10 text-neon-blue animate-spin mx-auto mb-4" />
                      <p className="text-sm text-gray-400 mb-2">Generating blueprint...</p>
                      <div className="w-48 h-2 bg-gray-800 rounded-full overflow-hidden mx-auto">
                        <div
                          className="h-full bg-gradient-to-r from-neon-blue to-neon-pink transition-all duration-300"
                          style={{ width: `${Math.min(progress, 100)}%` }}
                        />
                      </div>
                      <p className="text-xs text-gray-500 mt-2">{Math.round(Math.min(progress, 100))}%</p>
                    </div>
                  ) : (
                    <div className="text-center p-8">
                      <div className="w-16 h-16 mx-auto mb-3 rounded-full bg-neon-blue/10 flex items-center justify-center">
                        <Wand2 className="w-8 h-8 text-neon-blue/50" />
                      </div>
                      <p className="text-sm text-gray-500">Blueprint will appear here</p>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex justify-center gap-4">
              <button
                onClick={() => fileInputRef.current?.click()}
                className="px-6 py-2.5 rounded-lg border border-gray-600 text-gray-300 hover:bg-gray-800 transition-colors text-sm font-medium"
              >
                Change Image
              </button>
              <button
                onClick={convertToBlueprint}
                disabled={isLoading}
                className="px-6 py-2.5 rounded-lg bg-gradient-to-r from-neon-blue to-neon-pink text-black font-semibold hover:opacity-90 disabled:opacity-50 transition-opacity flex items-center gap-2"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Processing...
                  </>
                ) : (
                  <>
                    <Wand2 className="w-4 h-4" />
                    Convert to Blueprint
                  </>
                )}
              </button>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleFileSelect}
                className="hidden"
              />
            </div>
          </div>
        )}

        {error && (
          <div className="mt-4 p-3 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 text-sm text-center">
            {error}
          </div>
        )}
      </div>
    </div>
  );
}
