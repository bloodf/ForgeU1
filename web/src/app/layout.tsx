import type { Metadata } from "next";
import { Inter, JetBrains_Mono, Space_Grotesk } from "next/font/google";
import { Header, Brand } from "@/components/header";
import { searchIndex } from "@/lib/docs";
import { repo, upstream } from "@/lib/site";
import "./globals.css";

const sans = Inter({ subsets: ["latin"], variable: "--inter" });
const display = Space_Grotesk({ subsets: ["latin"], variable: "--space" });
const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--jet" });

export const metadata: Metadata = {
  icons: { icon: "/forge.svg" },
  title: { default: "ForgeU1 — Modular firmware for Snapmaker U1", template: "%s · ForgeU1" },
  description:
    "Open-source modular custom firmware for the Snapmaker U1 4-toolhead 3D printer. Compare builds, download firmware and read the installation guide.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={`${sans.variable} ${display.variable} ${mono.variable}`}
    >
      <body>
        <script
          dangerouslySetInnerHTML={{
            __html: `try{if(localStorage.getItem("theme")==="light")document.documentElement.dataset.theme="light"}catch{}`,
          }}
        />
        <a className="skip" href="#content">
          Skip to content
        </a>
        <Header index={searchIndex} />
        {children}
        <footer>
          <div className="wrap flex flex-wrap items-center justify-between gap-5">
            <Brand />
            <div>
              Forked from <a href={upstream}>@paxx12</a> under{" "}
              <a href={repo + "/blob/develop/LICENSE"}>GPL-3.0-or-later</a>.
            </div>
            <div>Independent project. Not affiliated with Snapmaker.</div>
          </div>
        </footer>
      </body>
    </html>
  );
}
