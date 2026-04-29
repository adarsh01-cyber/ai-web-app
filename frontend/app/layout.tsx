import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Nexus - Futuristic AI Hub",
  description: "Image blueprint conversion, voice assistant, AI chatbot with TTS",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-[#0a0a0f] text-gray-100">
        {children}
      </body>
    </html>
  );
}
