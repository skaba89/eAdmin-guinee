import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { Toaster } from "@/components/ui/sonner";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "eAdmin Guinée — Plateforme administrative numérique",
  description: "Plateforme GovTech de nouvelle génération pour la digitalisation de l'administration publique de la République de Guinée. GED, courriers numériques, workflows, signatures électroniques.",
  keywords: ["GovTech", "eAdministration", "Guinée", "République de Guinée", "administration publique", "GED", "courriers numériques", "transformation digitale"],
  authors: [{ name: "DSIG Consulting" }],
  creator: "DSIG Consulting",
  publisher: "DataSphere Innovation Guinée",
  icons: {
    icon: [
      { url: "/favicon-32x32.png", sizes: "32x32", type: "image/png" },
      { url: "/favicon-16x16.png", sizes: "16x16", type: "image/png" },
      { url: "/favicon.ico", sizes: "48x48" },
    ],
    apple: [
      { url: "/apple-touch-icon.png", sizes: "180x180", type: "image/png" },
    ],
  },
  manifest: "/site.webmanifest",
  openGraph: {
    title: "eAdmin Guinée — Plateforme administrative numérique",
    description: "Plateforme GovTech pour la digitalisation de l'administration publique guinéenne",
    images: ["/android-chrome-512x512.png"],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="fr" suppressHydrationWarning>
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased bg-background text-foreground`}
      >
        {children}
        <Toaster />
      </body>
    </html>
  );
}
