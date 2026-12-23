import Link from "next/link";
import {
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  Box,
  CalendarClock,
  Camera,
  Calculator,
  Cpu,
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
    "Firmware Config Studio",
    "firmware_config",
    <>
      Change settings and read guides offline. The printer serves <code>docs-bundle.json</code> and{" "}
      <code>docs-reference.json</code> locally.
    </>,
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
    "/firmware-config/api/capabilities",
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
    "/server/print_preflight · /last_job · /reprint",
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
    "OrcaSlicer 2.5+ plugin for toolhead mapping, live cameras, RFID profiles, Spoolman sync, file manager, and ForgeU1 settings.",
  ],
  [
    Package,
    "Spooler",
    "https://github.com/bloodf/spooler",
    "Spoolman inventory for OrcaSlicer with auto-synced filament profiles and live printer slots.",
  ],
  [
    Calculator,
    "Orca Print Calculator",
    "https://github.com/bloodf/orca_print_calculator",
    "Price every build plate with Spoolman filament cost, energy, labor, fees, batch pricing, and quotes.",
  ],
  [
    Magnet,
    "Embedder",
    "https://github.com/bloodf/embedder",
    "Create magnet and NFC pockets with automatic print pauses in OrcaSlicer 2.5+.",
  ],
  [
    Grid2x2,
    "Orca Organizer",
    "https://github.com/bloodf/orca_organizer",
    "Arrange build plates by real part shape so concave models interlock tightly.",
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
    "macOS Quick Look for 3D printing and CAD files (STL, multi-color 3MF, STEP, IGES, GLB, OBJ) and Markdown.",
  ],
] as const;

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
  ["extended-qemu", "Development", "Emulate ForgeU1 in QEMU for local development and testing.", "development#build-options"],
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

export default function Home() {
  return (
    <main id="content">
      <section className="hero">
        <div className="wrap hero-grid">
          <div className="hero-copy">
            <div className="platform inline-flex items-center gap-2">
              <Cpu size={16} /> Snapmaker U1 <span>/</span> Firmware
            </div>
            <h1>ForgeU1</h1>
            <p>Open-source modular custom firmware for the Snapmaker U1 4-toolhead 3D printer.</p>
            <div className="actions flex flex-wrap gap-3">
              <a className="btn primary" href={releases}>
                <Download size={18} />
                Download firmware
              </a>
              <Link className="btn" href="/docs">
                <BookOpen size={18} />
                Read docs
              </Link>
            </div>
            <div className="base-line flex items-center gap-3">
              <span>
                Stock base <b>2.2.0.262</b>
              </span>
              <i />
              GPL-3.0-or-later
            </div>
          </div>
          <Gantry />
        </div>
      </section>
      <div className="wrap">
        <section className="block-section updates">
          <div className="section-head">
            <h2>Modular updates</h2>
            <Link className="inline-link" href="/docs/modular_updates">
              How updates work <ArrowRight size={16} />
            </Link>
          </div>
          <div className="comparison grid md:grid-cols-2">
            <div>
              <div className="flex items-center gap-3">
                <Box />
                <h3>Base firmware</h3>
                <b>~260 MB</b>
              </div>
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
              <div className="flex items-center gap-3">
                <Layers3 />
                <h3>Modular layer</h3>
                <b>~8.3 MB</b>
              </div>
              <div className="bar">
                <i />
              </div>
              <p>
                Hot-swap the layer in <code>/oem/modules/extended</code> and reboot. Typical downloads range
                from 8 to 15 MB.
              </p>
              <code>{"U1_layer_<profile>_<version>.tar.gz"}</code>
            </div>
          </div>
          <p className="rollback">
            Sizes shown are for an <code>extended</code> build. After two failed boots, the printer
            automatically restores the previous layer or starts from the base.
          </p>
        </section>
        <section className="block-section" id="features">
          <div className="section-head">
            <h2>Firmware features</h2>
          </div>
          <div className="features grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {features.map(([Icon, title, slug, text]) => (
              <Link key={title} href={"/docs/" + slug}>
                <div className="flex justify-between">
                  <Icon />
                  <ArrowUpRight size={17} />
                </div>
                <h3>{title}</h3>
                <p>{text}</p>
              </Link>
            ))}
            <div className="api md:col-span-2 lg:col-span-3">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <h3 className="flex items-center gap-3">
                  <Terminal /> <code>u1control</code> API v1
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
                <summary>Explore endpoints and controls</summary>
                {api.map(([name, path, description]) => (
                  <div key={name}>
                    <strong>{name}</strong>
                    <code>{path}</code>
                    <span>{description}</span>
                  </div>
                ))}
              </details>
            </div>
          </div>
          <p className="rollback">
            ForgeU1 excludes the closed-source <code>fluid-u1</code> binaries. Preflight, quick reprint,
            chamber soak, quiet hours, night mode and view-only access are clean-room implementations under
            GPL-3.0.
          </p>
        </section>
        <section className="block-section" id="plugins">
          <div className="section-head">
            <h2>Companion plugins &amp; tools</h2>
            <Link className="inline-link" href="/docs/plugins">
              Plugin guide <ArrowRight size={16} />
            </Link>
          </div>
          <div className="features grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {plugins.map(([Icon, title, href, text]) => (
              <a key={title} href={href}>
                <div className="flex justify-between">
                  <Icon />
                  <ArrowUpRight size={17} />
                </div>
                <h3>{title}</h3>
                <p>{text}</p>
              </a>
            ))}
          </div>
        </section>
        <section className="block-section">
          <div className="section-head">
            <h2>Printer interfaces</h2>
          </div>
          <Gallery />
        </section>
        <section className="block-section" id="profiles">
          <div className="section-head">
            <h2>Build profiles</h2>
            <a className="inline-link" href={releases}>
              View releases <ArrowUpRight size={16} />
            </a>
          </div>
          <div className="profiles">
            {profiles.map(([name, channel, text, slug]) => (
              <Link href={"/docs/" + slug} key={name}>
                <code>{name}</code>
                <span>{channel}</span>
                <p>{text}</p>
                <ArrowUpRight size={17} />
              </Link>
            ))}
          </div>
        </section>
        <section className="block-section">
          <div className="section-head">
            <h2>Install ForgeU1</h2>
            <Link href="/docs/install" className="inline-link">
              Installation guide <ArrowRight size={16} />
            </Link>
          </div>
          <ol className="steps grid md:grid-cols-3 gap-7">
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
        </section>
      </div>
    </main>
  );
}
