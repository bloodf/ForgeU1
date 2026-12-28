import type { Metadata } from "next";
import { Inter, JetBrains_Mono, Space_Grotesk } from "next/font/google";
import { MessagesProvider } from "@/components/messages";
import { getMessages } from "@/lib/messages";
import { Header, Brand } from "@/components/header";
import { getDocs, getSearchIndex } from "@/lib/docs";
import { defaultLocale, locales, localizedPath, type Locale } from "@/lib/i18n";
import Link from "next/link";
import { repo, upstream, releases, siteUrl } from "@/lib/site";
import "../globals.css";
import "../reader.css";

const sans = Inter({ subsets: ["latin", "latin-ext", "cyrillic"], variable: "--inter" });
const display = Space_Grotesk({ subsets: ["latin"], variable: "--space" });
const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--jet" });

const preview = {
  url: "https://cdn.snapmaker.com/assets/u1-redesign/u1-hero/product-pc.webp",
  width: 2000,
  height: 1088,
  alt: "Snapmaker U1 four-toolhead 3D printer",
};

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  openGraph: { images: [preview] },
  alternates: { languages: alternateLanguages("/") },
  twitter: { card: "summary_large_image", images: [preview] },
  icons: { icon: "/forge.svg" },
  title: { default: "ForgeU1 — Modular firmware for Snapmaker U1", template: "%s · ForgeU1" },
  description:
    "Open-source modular custom firmware for the Snapmaker U1 4-toolhead 3D printer. Compare builds, download firmware and read the installation guide.",
};

export function SiteLayout({ children, locale }: { children: React.ReactNode; locale: Locale }) {
  const messages = getMessages(locale);
  const footerLinks = {
    [messages.documentation]: [[messages.guideIndex, "/docs"], [messages.footerInstall, "/docs/install"], [messages.modularUpdates, "/docs/modular_updates"], [messages.footerFirmware, "/docs/firmware_config"]],
    [messages.footerProject]: [["GitHub", repo], [messages.releases, releases], [messages.footerBuild, "/#profiles"], [messages.footerFork, "/docs/fork_changes"]],
    [messages.footerEcosystem]: [[messages.companions, "/#plugins"], [messages.footerPlugin, "/docs/plugins"], [messages.footerApi, "/docs/u1_apis"], [messages.footerDevelopment, "/docs/development"]],
  };
  return (
    <html
      lang={locale}
      dir={locale === "he-IL" ? "rtl" : "ltr"}
      suppressHydrationWarning
      className={`${sans.variable} ${display.variable} ${mono.variable}`}
    >
      <body>
        <script
          dangerouslySetInnerHTML={{
            __html: `try{if(localStorage.getItem("theme")==="light")document.documentElement.dataset.theme="light"}catch{}`,
          }}
        />
        <MessagesProvider messages={messages}>
        <a className="skip" href="#content">
          {messages.skip}
        </a>
        <Header index={getSearchIndex(getDocs(locale))} locale={locale} />
        {children}
        <footer>
          <div className="wrap">
            <div className="footer-links">
              <div>
                <Brand locale={locale} />
                <p>{messages.footerTagline}</p>
              </div>
              {Object.entries(footerLinks).map(([title, links]) => (
                <nav key={title} aria-label={title}>
                  <strong>{title}</strong>
                  {links.map(([label, url]) => (
                    <Link key={url} href={url.startsWith("/") ? localizedPath(url, locale) : url}>
                      {label}
                    </Link>
                  ))}
                </nav>
              ))}
            </div>
            <div className="credits">
              <span>
                {messages.footerForked.split(/(\{author\}|\{license\})/).map((part, i) =>
                  part === "{author}" ? <a key={i} href={upstream}>@paxx12</a> :
                  part === "{license}" ? <a key={i} href={repo + "/blob/develop/LICENSE"}>GPL-3.0-or-later</a> : part)}
              </span>
              <span>{messages.footerPhotos}</span>
              <span>{messages.footerIndependent}</span>
            </div>
          </div>
        </footer>
        </MessagesProvider>
      </body>
    </html>
  );
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <SiteLayout locale={defaultLocale}>{children}</SiteLayout>;
}

export function alternateLanguages(path: string) {
  return { ...Object.fromEntries(locales.map((locale) => [locale, localizedPath(path, locale)])), "x-default": path };
}
