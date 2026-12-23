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
import { releases } from "@/lib/site";

const features = [
  [
    Settings2,
    "ForgeU1 Configurator",
    "firmware_config",
    "Use the Updates & Plugins Center to update the extended layer, manage apps and install compatible Bespok3d .b3 plugins. Read the guides offline on the printer.",
  ],
  [
    ScanEye,
    "Screen-independent AI",
    "u1_apis#screen-independent-ai-defect-detection",
    <>
      Keep defect detection active with either <code>snapmaker</code> or <code>helixscreen</code> selected for{" "}
      <code>[components] gui</code>.
    </>,
  ],
  [
    Radio,
    "OpenRFID and SpoolLink",
    "design/rfid#enabling-openrfid",
    <>
      Read NTAG213 tags without writing to them. Write NTAG215 and NTAG216 tags or assign spools directly
      through SpoolLink.
    </>,
  ],
  [
    Camera,
    "Two camera feeds",
    "camera_support",
    <>
      Stream the internal and USB cameras with WebRTC, H.264 or MJPEG. Adjust exposure, gain and white balance
      for each feed.
    </>,
  ],
  [
    CalendarClock,
    "Print scheduling",
    "u1_apis#persistent-print-scheduler",
    <>
      Keep schedules across restarts, soak the chamber and pause at a layer. Quick reprint checks the last job
      and offers a clean-bed check.
    </>,
  ],
  [
    Monitor,
    "U1 Studio themes",
    "remote_screen#view-only-mode",
    <>
      U1 Studio adds printer tools to the Fluidd and Mainsail top bars. Use Remote Screen in view-only mode to
      watch the touchscreen without sending touches.
    </>,
  ],
] as const;

const api = [
  [
    "Discovery",
    "GET /firmware-config/api/capabilities",
    "Read the build profile, active layer, cameras and supported features.",
  ],
  ["Detection", "/server/ai_detection/*", "Check status, adjust sensitivity or request a bed check."],
  [
    "Filament",
    "/server/rfid/* · GET /server/spoollink/status",
    "Read tags and check whether direct assignment is available.",
  ],
  [
    "Cameras",
    "/webcam/api/controls · /webcam2/api/controls",
    "Set controls and save presets for each camera.",
  ],
  ["Jobs", "/server/print_schedule/*", "Set, inspect or cancel the persistent schedule."],
  ["Calibration", "/server/calibration/{summary,artifact}", "Read flow data and fetch calibration graphs."],
  [
    "Health",
    "/server/u1_health · u1_health:alert",
    "Read storage, memory and temperature data. Subscribe to alerts.",
  ],
  [
    "Preflight",
    "GET /server/print_preflight · GET /server/print_preflight/last_job · POST /server/print_preflight/reprint",
    "Compare filament and nozzle settings before printing.",
  ],
  [
    "Runtime",
    "CHAMBER_SOAK · u1_pause_at_layer · U1_QUIET_MODE",
    "Hold chamber temperature, inspect pauses and limit motion and fan speed.",
  ],
  ["Night mode", "/server/night_mode/*", "Schedule quiet hours and dim the touchscreen backlight."],
  ["Remote Screen", "/screen/mode · /screen/touch", "View-only mode rejects touch requests with HTTP 403."],
];

const plugins = [
  [
    SlidersHorizontal,
    "U1 Control",
    "https://github.com/bloodf/u1control",
    "Map four toolheads, view live internal and USB cameras, and manage files in OrcaSlicer 2.5+. Use RFID profiles, sync Spoolman and adjust ForgeU1 settings through the Wave 7 APIs.",
  ],
  [
    Package,
    "Spooler",
    "https://github.com/bloodf/spooler",
    "See Spoolman inventory in OrcaSlicer. Spooler syncs filament profiles automatically and shows live printer slots through ForgeU1 SpoolLink.",
  ],
  [
    Calculator,
    "Orca Print Calculator",
    "https://github.com/bloodf/orca_print_calculator",
    "Price a build plate or batch and prepare quotes using Spoolman filament costs, energy, labor and fees.",
  ],
  [
    Magnet,
    "Embedder",
    "https://github.com/bloodf/embedder",
    "Add magnet and NFC pockets with automatic pauses in OrcaSlicer 2.5+. Supports safe pauses when printing by object.",
  ],
  [
    Grid2x2,
    "Orca Organizer",
    "https://github.com/bloodf/orca_organizer",
    "Arrange parts by their outlines so concave shapes interlock and take up less space on the plate.",
  ],
] as const;

const companions = [
  [
    PackageOpen,
    "Bespok3d (.b3) plugins",
    "/docs/bespok3d",
    "Browse and install compatible community packages such as panda-pwr, u1-audio and layer-intervalometer in the Updates & Plugins Center. ForgeU1 verifies SHA-256 checksums and blocks conflicts automatically.",
  ],
  [
    Scale,
    "Spoolancer",
    "https://github.com/bloodf/spoolancer",
    "Open-source ESP32-S3 filament scale with NFC, local web inventory, optional Spoolman, and printable CAD.",
  ],
  [
    Eye,
    "PeekForge",
    "https://github.com/bloodf/peekforge",
    "Preview STL, multi-color 3MF, STEP, IGES, GLB, OBJ and Markdown files with Quick Look on macOS.",
  ],
] as const;

function pluginCard([Icon, title, href, text]: (typeof plugins | typeof companions)[number]) {
  return (
    <Link className="tile panel" key={title} href={href}>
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
  ["extended", "Standard", "Everyday printing with ForgeU1.", "install"],
  [
    "extended-afc",
    "Release · Experimental",
    "Full AFC-Klipper-Add-On for physical hubs, buffers and lane control over CAN.",
    "development#experimental-afc-mod",
  ],
  [
    "extended-multiace",
    "Release · Experimental",
    "Anycubic ACE support via multiACE, included in ForgeU1 releases.",
    "multiace",
  ],
  [
    "extended-qemu",
    "Development",
    "Emulate ForgeU1 in QEMU for local development and testing.",
    "development#build-options",
  ],
];

const steps = [
  [
    "Flash the base",
    <>
      Copy the matching <code>.bin</code> file to a FAT32 USB drive. Select Local Update on the touchscreen.
    </>,
    "install",
  ],
  [
    "Update the modular layer",
    "Check for a matching layer in Firmware Config. Install it and let the printer reboot.",
    "modular_updates",
  ],
  [
    "Configure in Studio",
    "Choose the touchscreen, camera streams and integrations for your printer.",
    "firmware_config",
  ],
] as const;

function Actions() {
  return (
    <div className="actions flex flex-wrap gap-3">
      <a className="btn primary" href={releases + "/latest"}>
        <Download size={18} /> Download latest release
      </a>
      <Link className="btn" href="/docs">
        <BookOpen size={17} /> Read the docs
      </Link>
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

export default function Home() {
  return (
    <main id="content" className="home wrap">
      <section className="hero">
        <div className="hero-copy">
          <div className="eyebrow">Snapmaker U1 firmware</div>
          <h1>
            Forge<span>U1</span>
          </h1>
          <p>
            Update ForgeU1 modules without reflashing the base firmware. Pair your U1 with
            @bloodf’s open-source OrcaSlicer plugins, including U1 Control and Spooler, and
            install compatible Bespok3d .b3 plugins on the printer.
          </p>
          <Actions />
        </div>
        <StudioImage
          hero
          src="https://cdn.snapmaker.com/assets/u1-redesign/u1-hero/product-pc.webp"
          width={2000}
          height={1088}
          alt="Snapmaker U1 four-toolhead 3D printer"
          caption="Snapmaker U1 · 4 toolheads"
        />
      </section>
      <dl className="specs panel">
        <div>
          <SlidersHorizontal />
          <dt>OrcaSlicer</dt>
          <dd>5 plugins</dd>
        </div>
        <div>
          <Package />
          <dt>Bespok3d</dt>
          <dd>.b3 plugins</dd>
        </div>
        <div>
          <PackageOpen />
          <dt>Modular update</dt>
          <dd>~8.3 MB</dd>
        </div>
        <div>
          <Scale />
          <dt>License</dt>
          <dd>GPL-3.0-or-later</dd>
        </div>
      </dl>

      <section className="block-section" id="modular">
        <div className="section-head">
          <div>
            <div className="eyebrow">Architecture</div>
            <h2>Modular updates</h2>
          </div>
          <Link className="inline-link" href="/docs/modular_updates">
            How updates work <ArrowRight size={16} />
          </Link>
        </div>
        <div className="architecture">
          <StudioImage
            src="https://cdn.snapmaker.com/assets/u1-redesign/u1-screen-corexy/corexy-pc.webp"
            width={2120}
            height={1050}
            alt="Snapmaker U1 CoreXY gantry X-ray cutaway"
            caption="Snapmaker U1 CoreXY gantry"
          />
          <div className="comparison">
            <div>
              <h3>
                <Box /> Base firmware <b>~260 MB</b>
              </h3>
              <div className="bar">
                <i />
              </div>
              <p>
                Flash the base <code>.bin</code> once. Replace it when the stock OS, kernel, MCU or early boot
                scripts change.
              </p>
              <code>{"U1_<profile>_<version>_upgrade.bin"}</code>
            </div>
            <div>
              <h3>
                <Layers3 /> Modular layer <b>~8.3 MB</b>
              </h3>
              <div className="bar">
                <i />
              </div>
              <p>
                Swap the layer in <code>/oem/modules/extended</code> and reboot. Typical downloads range from
                8 to 15 MB.
              </p>
              <code>{"U1_layer_<profile>_<version>.tar.gz"}</code>
            </div>
            <div>
              <h3>
                <Package /> Standalone apps <b>2–25 MB each</b>
              </h3>
              <p>
                Update apps such as HelixScreen and Tailscale separately with <code>extended-pkg</code>.
              </p>
            </div>
          </div>
        </div>
        <div className="recovery panel">
          <RotateCcw />
          <p>
            <strong>Automatic rollback.</strong> ForgeU1 switches layers atomically. After two failed boots,
            the printer restores the previous layer or boots the base. Sizes shown are for the{" "}
            <code>extended</code> build.
          </p>
        </div>
      </section>

      <section className="block-section" id="features">
        <div className="section-head">
          <div>
            <div className="eyebrow">Printer controls</div>
            <h2>Firmware features</h2>
          </div>
        </div>
        <div className="capabilities">
          <Gantry />
          <div className="feature-stack">
            <Link
              className="tile panel"
              href="/docs/fork_changes#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker"
            >
              <div className="tile-icons">
                <ShieldCheck />
                <ArrowUpRight size={17} />
              </div>
              <h3>Klipper and Moonraker fixes</h3>
              <p>
                Snapmaker backports for stock <code>2.2.0</code> correct filament feed retries, preserve flow
                after runout and restore pause and cancel events without a WebSocket client.
              </p>
            </Link>
            <Link className="tile panel" href="/docs/helixscreen">
              <div className="tile-icons">
                <Monitor />
                <ArrowUpRight size={17} />
              </div>
              <h3>HelixScreen</h3>
              <p>
                Choose the stock touchscreen or the experimental HelixScreen interface. Firmware Config
                downloads HelixScreen on demand.
              </p>
            </Link>
          </div>
        </div>
        <div className="tile-grid">
          {features.map(([Icon, title, slug, text]) => (
            <Link className="tile panel" key={title} href={"/docs/" + slug}>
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
                <code>u1control</code> API v1
              </span>
            </h3>
            <Link href="/docs/u1_apis" className="inline-link">
              API reference <ArrowRight size={16} />
            </Link>
          </div>
          <p>
            Wave 7 adds feature discovery, job controls and health alerts. With{" "}
            <code>force_logins: true</code>, authenticate with <code>X-Api-Key</code>, a Bearer token, the{" "}
            <code>moonraker_token</code> cookie or a one-shot <code>?token=</code> value.
          </p>
          <details>
            <summary>
              Explore endpoints and controls <span>Read-only reference</span>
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
          ForgeU1 excludes the closed-source <code>fluid-u1</code> binaries. Preflight, quick reprint, chamber
          soak, quiet hours, night mode and view-only access are clean-room implementations under GPL-3.0.
        </p>
      </section>

      <section className="block-section" id="plugins">
        <div className="section-head">
          <div>
            <div className="eyebrow">Companion ecosystem</div>
            <h2>OrcaSlicer and Bespok3d plugins</h2>
          </div>
          <Link className="inline-link" href="/docs/plugins">
            Plugin guide <ArrowRight size={16} />
          </Link>
        </div>
        <h3 className="plugin-heading">OrcaSlicer plugins by @bloodf</h3>
        <div className="tile-grid ecosystem">
          <StudioImage
            src="https://cdn.snapmaker.com/assets/u1-redesign/u1-highlights/snapswap-v2.webp"
            width={1026}
            height={686}
            alt="Snapmaker U1 four SnapSwap toolheads and active carriage"
            caption="SnapSwap 4-toolhead changer"
          />
          {plugins.map(pluginCard)}
        </div>
        <h3 className="plugin-heading">Printer, hardware and desktop companions</h3>
        <div className="tile-grid ecosystem">{companions.map(pluginCard)}</div>
      </section>

      <section className="block-section">
        <div className="section-head">
          <div>
            <div className="eyebrow">Interface gallery</div>
            <h2>Printer interfaces</h2>
          </div>
        </div>
        <Gallery />
      </section>

      <section className="block-section" id="profiles">
        <div className="section-head">
          <div>
            <div className="eyebrow">Distribution</div>
            <h2>Build profiles</h2>
          </div>
          <a className="inline-link" href={releases}>
            View releases <ArrowUpRight size={16} />
          </a>
        </div>
        <div className="profiles">
          {profiles.map(([name, channel, text, slug]) => (
            <Link className="tile panel" href={"/docs/" + slug} key={name}>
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
            <div className="eyebrow">Setup</div>
            <h2>Install ForgeU1</h2>
          </div>
          <Link href="/docs/install" className="inline-link">
            Installation guide <ArrowRight size={16} />
          </Link>
        </div>
        <ol className="steps">
          {steps.map(([name, text, slug], i) => (
            <li key={name}>
              <Link href={"/docs/" + slug}>
                <span>0{i + 1}</span>
                <h3>{name}</h3>
                <p>{text}</p>
              </Link>
            </li>
          ))}
        </ol>
        <div className="closing panel">
          <div>
            <h3>Get ForgeU1</h3>
            <p>Match the release to your build profile before installing.</p>
          </div>
          <Actions />
        </div>
      </section>
    </main>
  );
}
