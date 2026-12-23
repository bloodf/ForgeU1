"use client";

import { useState } from "react";
import { ArrowUpRight } from "lucide-react";

const screenshots = [
  ["Firmware Config", "firmware-config", 2880, 1800],
  ["Updates & Plugins", "firmware-config-updates", 2880, 1800],
  ["Settings", "firmware-config-settings", 2880, 1800],
  ["Filament Manager", "filament-manager", 1600, 991],
  ["Fluidd top bar", "firmware-config-topbar", 2880, 700],
  ["Mainsail top bar", "firmware-config-topbar-mainsail", 2880, 700],
] as const;

export function Gallery() {
  const [active, setActive] = useState(0);
  const [label, name, width, height] = screenshots[active];
  const src = "/docs-assets/screenshots/" + name + ".png";
  return (
    <div className="gallery panel">
      <div className="flex gap-2 flex-wrap" role="group" aria-label="Select screenshot">
        {screenshots.map(([text], i) => (
          <button key={text} aria-pressed={active === i} onClick={() => setActive(i)}>
            {text}
          </button>
        ))}
      </div>
      <a href={src} target="_blank" rel="noreferrer" aria-label={`Open full-size ${label} screenshot`}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img loading="lazy" src={src} alt={label + " on the U1"} width={width} height={height} />
        <span className="capture-caption">
          <span>
            {label} · {width} × {height}
          </span>
          <span>
            Full size <ArrowUpRight size={16} />
          </span>
        </span>
      </a>
    </div>
  );
}
