import type { Metadata, Viewport } from "next";
import { Archivo, Azeret_Mono } from "next/font/google";

import { SiteFooter } from "@/components/SiteFooter";
import { SiteHeader } from "@/components/SiteHeader";
import { ThemeScript } from "@/components/ThemeScript";

import "./globals.css";

const archivo = Archivo({ subsets: ["latin"], axes: ["wdth"], variable: "--font-archivo", display: "swap" });
const azeret = Azeret_Mono({ subsets: ["latin"], variable: "--font-azeret", display: "swap" });

const SITE = "https://clearplaque.vercel.app";

export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  title: { default: "ClearPlaque: the fibrils inside Alzheimer's plaques", template: "%s · ClearPlaque" },
  description:
    "Five measurements of amyloid-beta fibrils, run on 11 public structures, from the 2005 textbook model to fibrils taken from patients' brains.",
  authors: [{ name: "Aaryav Sharma" }],
  creator: "Aaryav Sharma",
  openGraph: {
    type: "website",
    siteName: "ClearPlaque",
    url: SITE,
    title: "ClearPlaque: the fibrils inside Alzheimer's plaques",
    description: "Does the textbook Alzheimer's fibril match the ones in patients' brains? Five measurements on 11 structures.",
  },
  twitter: { card: "summary_large_image" },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f3f5f6" },
    { media: "(prefers-color-scheme: dark)", color: "#070b0d" },
  ],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${archivo.variable} ${azeret.variable}`} suppressHydrationWarning>
      <head>
        <ThemeScript />
      </head>
      <body className="flex min-h-dvh flex-col antialiased">
        <SiteHeader />
        <main id="main" className="flex-1">{children}</main>
        <SiteFooter />
      </body>
    </html>
  );
}
