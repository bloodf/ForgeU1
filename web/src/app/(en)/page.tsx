import Link from "next/link";
import {
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  Box,
  CalendarClock,
  Camera,
  Calculator,
  PackageOpen,
  ShieldCheck,
  RotateCcw,
  Download,
  Eye,
  Grid2x2,
  Layers3,
  Magnet,
  Monitor,
  Package,
  Radio,
  Scale,
  ScanEye,
  Settings2,
  SlidersHorizontal,
  Terminal,
} from "lucide-react";
import { Gantry } from "@/components/gantry";
import { Gallery } from "@/components/gallery";
import { releases, docUrl } from "@/lib/site";
import { getMessages } from "@/lib/messages";
import { defaultLocale, type Locale } from "@/lib/i18n";


function Actions({ locale }: { locale: Locale }) {
  const m = getMessages(locale);
  return (
    <div className="actions flex flex-wrap gap-3">
      <a className="btn primary" href={releases + "/latest"}>
        <Download size={18} /> {m.landing001}</a>
      <Link className="btn" href={docUrl("index", locale)}>
        <BookOpen size={17} /> {m.landing002}</Link>
    </div>
  );
}

function StudioImage({
  src,
  width,
  height,
  alt,
  caption,
  hero = false,
}: {
  src: string;
  width: number;
  height: number;
  alt: string;
  caption: string;
  hero?: boolean;
}) {
  return (
    <figure className={hero ? "viewport showcase" : "viewport"}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={src}
        alt={alt}
        width={width}
        height={height}
        loading={hero ? "eager" : "lazy"}
        fetchPriority={hero ? "high" : "auto"}
      />
      <figcaption>
        <span>{caption}</span>
        {hero ? (
          <span className="legend">
            {["T0", "T1", "T2", "T3"].map((id) => (
              <span key={id}>
                <i />
                {id}
              </span>
            ))}
          </span>
        ) : (
          <span className="ruler" aria-hidden="true" />
        )}
      </figcaption>
    </figure>
  );
}

export default function Home({ locale = defaultLocale }: { locale?: Locale }) {
  const m = getMessages(locale);
const features = [
  [
    Settings2,
    m.landing003,
    "firmware_config",
    m.landing004,
  ],
  [
    ScanEye,
    m.landing005,
    "u1_apis#screen-independent-ai-defect-detection",
    <>
      {m.landing010}<code>{m.landing011}</code> {m.landing012}<code>{m.landing013}</code> {m.landing014}{" "}
      <code>{m.landing015}</code>.
    </>,
  ],
  [
    Radio,
    m.landing006,
    "design/rfid#enabling-openrfid",
    <>
      {m.landing016}</>,
  ],
  [
    Camera,
    m.landing007,
    "camera_support",
    <>
      {m.landing017}</>,
  ],
  [
    CalendarClock,
    m.landing008,
    "u1_apis#persistent-print-scheduler",
    <>
      {m.landing018}</>,
  ],
  [
    Monitor,
    m.landing009,
    "remote_screen#view-only-mode",
    <>
      {m.landing019}</>,
  ],
] as const;

const api = [
  [
    m.landing020,
    "GET /firmware-config/api/capabilities",
    m.landing021,
  ],
  [m.landing022, "/server/ai_detection/*", m.landing023],
  [
    m.landing024,
    "/server/rfid/* · GET /server/spoollink/status",
    m.landing025,
  ],
  [
    m.landing026,
    "/webcam/api/controls · /webcam2/api/controls",
    m.landing027,
  ],
  [m.landing028, "/server/print_schedule/*", m.landing029],
  [m.landing030, "/server/calibration/{summary,artifact}", m.landing031],
  [
    m.landing032,
    "/server/u1_health · u1_health:alert",
    m.landing033,
  ],
  [
    m.landing034,
    "GET /server/print_preflight · GET /server/print_preflight/last_job · POST /server/print_preflight/reprint",
    m.landing035,
  ],
  [
    m.landing036,
    "CHAMBER_SOAK · u1_pause_at_layer · U1_QUIET_MODE",
    m.landing037,
  ],
  [m.landing038, "/server/night_mode/*", m.landing039],
  [m.landing040, "/screen/mode · /screen/touch", m.landing041],
];

const plugins = [
  [
    SlidersHorizontal,
    m.landing042,
    "https://github.com/bloodf/u1control",
    m.landing043,
  ],
  [
    Package,
    m.landing044,
    "https://github.com/bloodf/spooler",
    m.landing045,
  ],
  [
    Calculator,
    m.landing046,
    "https://github.com/bloodf/orca_print_calculator",
    m.landing047,
  ],
  [
    Magnet,
    m.landing048,
    "https://github.com/bloodf/embedder",
    m.landing049,
  ],
  [
    Grid2x2,
    m.landing050,
    "https://github.com/bloodf/orca_organizer",
    m.landing051,
  ],
] as const;

const companions = [
  [
    PackageOpen,
    m.landing052,
    "/docs/bespok3d",
    m.landing053,
  ],
  [
    Scale,
    m.landing054,
    "https://github.com/bloodf/spoolancer",
    m.landing055,
  ],
  [
    Eye,
    m.landing056,
    "https://github.com/bloodf/peekforge",
    m.landing057,
  ],
] as const;

function pluginCard(locale: Locale, [Icon, title, href, text]: (typeof plugins | typeof companions)[number]) {
  return (
    <Link className="tile panel" key={title} href={href.startsWith("/docs/") ? docUrl(href.slice(6), locale) : href}>
      <div className="tile-icons">
        <Icon />
        {href.startsWith("/") ? <ArrowRight size={17} /> : <ArrowUpRight size={17} />}
      </div>
      <h4>{title}</h4>
      <p>{text}</p>
    </Link>
  );
}

const profiles = [
  ["extended", m.landing058, m.landing059, "install"],
  [
    "extended-afc",
    m.landing060,
    m.landing061,
    "development#experimental-afc-mod",
  ],
  [
    "extended-multiace",
    m.landing062,
    m.landing063,
    "multiace",
  ],
  [
    "extended-qemu",
    m.landing064,
    m.landing065,
    "development#build-options",
  ],
];

const steps = [
  [
    m.landing066,
    <>
      {m.landing071}<code>{m.landing072}</code> {m.landing073}</>,
    "install",
  ],
  [
    m.landing067,
    m.landing068,
    "modular_updates",
  ],
  [
    m.landing069,
    m.landing070,
    "firmware_config",
  ],
] as const;


  return (
    <main id="content" className="home wrap">
      <section className="hero">
        <div className="hero-copy">
          <div className="eyebrow">{m.landing074}</div>
          <h1>
            Forge<span>U1</span>
          </h1>
          <p>
            {m.landing075}</p>
          <Actions locale={locale} />
        </div>
        <StudioImage
          hero
          src="https://cdn.snapmaker.com/assets/u1-redesign/u1-hero/product-pc.webp"
          width={2000}
          height={1088}
          alt={m.landing076}
          caption={m.landing077}
        />
      </section>
      <dl className="specs panel">
        <div>
          <SlidersHorizontal />
          <dt>OrcaSlicer</dt>
          <dd>{m.landing078}</dd>
        </div>
        <div>
          <Package />
          <dt>Bespok3d</dt>
          <dd>{m.landing079}</dd>
        </div>
        <div>
          <PackageOpen />
          <dt>{m.landing080}</dt>
          <dd>{m.landing081}</dd>
        </div>
        <div>
          <Scale />
          <dt>{m.landing082}</dt>
          <dd>GPL-3.0-or-later</dd>
        </div>
      </dl>

      <section className="block-section" id="modular">
        <div className="section-head">
          <div>
            <div className="eyebrow">{m.landing083}</div>
            <h2>{m.landing084}</h2>
          </div>
          <Link className="inline-link" href={docUrl("modular_updates", locale)}>
            {m.landing085}<ArrowRight size={16} />
          </Link>
        </div>
        <div className="architecture">
          <StudioImage
            src="https://cdn.snapmaker.com/assets/u1-redesign/u1-screen-corexy/corexy-pc.webp"
            width={2120}
            height={1050}
            alt={m.landing086}
            caption={m.landing087}
          />
          <div className="comparison">
            <div>
              <h3>
                <Box /> {m.landing088}<b>{m.landing089}</b>
              </h3>
              <div className="bar">
                <i />
              </div>
              <p>
                {m.landing090}<code>{m.landing091}</code> {m.landing092}</p>
              <code>{"U1_<profile>_<version>_upgrade.bin"}</code>
            </div>
            <div>
              <h3>
                <Layers3 /> {m.landing093}<b>{m.landing094}</b>
              </h3>
              <div className="bar">
                <i />
              </div>
              <p>
                {m.landing095}<code>{m.landing096}</code> {m.landing097}</p>
              <code>{"U1_layer_<profile>_<version>.tar.gz"}</code>
            </div>
            <div>
              <h3>
                <Package /> {m.landing098}<b>{m.landing099}</b>
              </h3>
              <p>
                {m.landing100}<code>{m.landing101}</code>.
              </p>
            </div>
          </div>
        </div>
        <div className="recovery panel">
          <RotateCcw />
          <p>
            <strong>{m.landing102}</strong> {m.landing103}{" "}
            <code>{m.landing104}</code> {m.landing105}</p>
        </div>
      </section>

      <section className="block-section" id="features">
        <div className="section-head">
          <div>
            <div className="eyebrow">{m.landing106}</div>
            <h2>{m.landing107}</h2>
          </div>
        </div>
        <div className="capabilities">
          <Gantry locale={locale} />
          <div className="feature-stack">
            <Link
              className="tile panel"
              href={docUrl("fork_changes", locale) + "#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker"}
            >
              <div className="tile-icons">
                <ShieldCheck />
                <ArrowUpRight size={17} />
              </div>
              <h3>{m.landing108}</h3>
              <p>
                {m.landing109}<code>2.2.0</code> {m.landing110}</p>
            </Link>
            <Link className="tile panel" href={docUrl("helixscreen", locale)}>
              <div className="tile-icons">
                <Monitor />
                <ArrowUpRight size={17} />
              </div>
              <h3>HelixScreen</h3>
              <p>
                {m.landing111}</p>
            </Link>
          </div>
        </div>
        <div className="tile-grid">
          {features.map(([Icon, title, slug, text]) => (
            <Link className="tile panel" key={title} href={docUrl(slug, locale)}>
              <div className="tile-icons">
                <Icon />
                <ArrowUpRight size={17} />
              </div>
              <h3>{title}</h3>
              <p>{text}</p>
            </Link>
          ))}
        </div>
        <div className="api panel">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <h3 className="flex items-center gap-3">
              <Terminal />{" "}
              <span>
                <code>{m.landing112}</code> API v1
              </span>
            </h3>
            <Link href={docUrl("u1_apis", locale)} className="inline-link">
              {m.landing113}<ArrowRight size={16} />
            </Link>
          </div>
          <p>
            {m.landing114}{" "}
            <code>{m.landing115}</code>{m.landing116}<code>{m.landing117}</code>{m.landing118}{" "}
            <code>{m.landing119}</code> {m.landing120}<code>{m.landing121}</code> {m.landing122}</p>
          <details>
            <summary>
              {m.landing123}<span>{m.landing124}</span>
            </summary>
            {api.map(([name, path, description]) => (
              <div key={name}>
                <strong>{name}</strong>
                <code>{path}</code>
                <span>{description}</span>
              </div>
            ))}
          </details>
        </div>
        <p className="fine-print">
          {m.landing125}<code>{m.landing126}</code> {m.landing127}</p>
      </section>

      <section className="block-section" id="plugins">
        <div className="section-head">
          <div>
            <div className="eyebrow">{m.landing128}</div>
            <h2>{m.landing129}</h2>
          </div>
          <Link className="inline-link" href={docUrl("plugins", locale)}>
            {m.landing130}<ArrowRight size={16} />
          </Link>
        </div>
        <h3 className="plugin-heading">{m.landing131}</h3>
        <div className="tile-grid ecosystem">
          <StudioImage
            src="https://cdn.snapmaker.com/assets/u1-redesign/u1-highlights/snapswap-v2.webp"
            width={1026}
            height={686}
            alt={m.landing132}
            caption={m.landing133}
          />
          {plugins.map((plugin) => pluginCard(locale, plugin))}
        </div>
        <h3 className="plugin-heading">{m.landing134}</h3>
        <div className="tile-grid ecosystem">{companions.map((plugin) => pluginCard(locale, plugin))}</div>
      </section>

      <section className="block-section">
        <div className="section-head">
          <div>
            <div className="eyebrow">{m.landing135}</div>
            <h2>{m.landing136}</h2>
          </div>
        </div>
        <Gallery />
      </section>

      <section className="block-section" id="profiles">
        <div className="section-head">
          <div>
            <div className="eyebrow">{m.landing137}</div>
            <h2>{m.landing138}</h2>
          </div>
          <a className="inline-link" href={releases}>
            {m.landing139}<ArrowUpRight size={16} />
          </a>
        </div>
        <div className="profiles">
          {profiles.map(([name, channel, text, slug]) => (
            <Link className="tile panel" href={docUrl(slug, locale)} key={name}>
              <div className="tile-icons">
                <span>{channel}</span>
                <ArrowUpRight size={17} />
              </div>
              <h3>
                <code>{name}</code>
              </h3>
              <p>{text}</p>
            </Link>
          ))}
        </div>
      </section>

      <section className="block-section">
        <div className="section-head">
          <div>
            <div className="eyebrow">{m.landing140}</div>
            <h2>{m.landing141}</h2>
          </div>
          <Link href={docUrl("install", locale)} className="inline-link">
            {m.landing142}<ArrowRight size={16} />
          </Link>
        </div>
        <ol className="steps">
          {steps.map(([name, text, slug], i) => (
            <li key={name}>
              <Link href={docUrl(slug, locale)}>
                <span>0{i + 1}</span>
                <h3>{name}</h3>
                <p>{text}</p>
              </Link>
            </li>
          ))}
        </ol>
        <div className="closing panel">
          <div>
            <h3>{m.landing143}</h3>
            <p>{m.landing144}</p>
          </div>
          <Actions locale={locale} />
        </div>
      </section>
    </main>
  );
}
