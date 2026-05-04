import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AURA — Living Digital Presence",
  description: "A persistent digital presence with identity, memory, emotion, voice, and visual representation.",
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
