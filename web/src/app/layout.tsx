import type { Metadata } from "next";
import { Inter, JetBrains_Mono, Space_Grotesk } from "next/font/google";
import { Header, Brand } from "@/components/header";
import { searchIndex } from "@/lib/docs";
import Link from "next/link";
import { repo, upstream, releases, siteUrl } from "@/lib/site";
import "./globals.css";

const sans = Inter({ subsets: ["latin"], variable: "--inter" });
const display = Space_Grotesk({ subsets: ["latin"], variable: "--space" });
const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--jet" });

const footerLinks = {
  Documentation: [
    ["Guide index", "/docs"],
    ["Installation", "/docs/install"],
    ["Modular updates", "/docs/modular_updates"],
    ["Firmware Config", "/docs/firmware_config"],
  ],
  Project: [
    ["GitHub", repo],
    ["Releases", releases],
    ["Build profiles", "/#profiles"],
    ["Fork changes", "/docs/fork_changes"],
  ],
  Ecosystem: [
    ["Companion plugins", "/#plugins"],
    ["Plugin guide", "/docs/plugins"],
    ["API reference", "/docs/u1_apis"],
    ["Development", "/docs/development"],
  ],
};

const preview = {
  url: "https://cdn.snapmaker.com/assets/u1-redesign/u1-hero/product-pc.webp",
  width: 2000,
  height: 1088,
  alt: "Snapmaker U1 four-toolhead 3D printer",
};

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  openGraph: { images: [preview] },
  twitter: { card: "summary_large_image", images: [preview] },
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
          <div className="wrap">
            <div className="footer-links">
              <div>
                <Brand />
                <p>Open-source modular firmware for the Snapmaker U1.</p>
              </div>
              {Object.entries(footerLinks).map(([title, links]) => (
                <nav key={title} aria-label={title + " links"}>
                  <strong>{title}</strong>
                  {links.map(([label, url]) => (
                    <Link key={url} href={url}>
                      {label}
                    </Link>
                  ))}
                </nav>
              ))}
            </div>
            <div className="credits">
              <span>
                Forked from <a href={upstream}>@paxx12</a> under{" "}
                <a href={repo + "/blob/develop/LICENSE"}>GPL-3.0-or-later</a>.
              </span>
              <span>Hardware photography © Snapmaker.</span>
              <span>Independent project. Not affiliated with Snapmaker.</span>
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
