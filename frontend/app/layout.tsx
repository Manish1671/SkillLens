import type { Metadata, Viewport } from "next";
import { Geist, Geist_Mono, Overpass } from "next/font/google";

import "./globals.css";

const body = Geist({ variable: "--font-body", subsets: ["latin"] });
const mono = Geist_Mono({ variable: "--font-mono", subsets: ["latin"] });
const display = Overpass({ variable: "--font-display", subsets: ["latin"] });

export const metadata: Metadata = {
  title: { default: "SkillLens: your whole placement prep, as a city", template: "%s · SkillLens" },
  description:
    "Practise DSA, core CS, SQL and aptitude, take timed mocks, and see every coding profile, gap and next step for campus placement in one place.",
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f6f6f6" },
    { media: "(prefers-color-scheme: dark)", color: "#0e0f11" },
  ],
};

// Runs before first paint so a dark-mode reader never sees a light flash.
const THEME_SCRIPT = `(function(){var t;try{t=localStorage.getItem("theme")}catch(e){}
if(t!=="light"&&t!=="dark")t=matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";
document.documentElement.dataset.theme=t})()`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      <body className={`${body.variable} ${mono.variable} ${display.variable}`}>{children}</body>
    </html>
  );
}
