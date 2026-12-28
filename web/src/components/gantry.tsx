"use client";

import { useMessages } from "@/components/messages";
import { useState } from "react";
import { ArrowUpRight } from "lucide-react";
import Link from "next/link";
import { docUrl } from "@/lib/site";
import type { Locale } from "@/lib/i18n";

const tools = [
  ["#ff853d", "Filament detection", "design/filament_detect"],
  ["#57c5f8", "Flow calibration", "u1_apis#calibration-api"],
  ["#8cd7a3", "Spool tracking", "spoolman"],
  ["#c4a1ff", "Tool change statistics", "u1_apis#health-telemetry"],
];

function Tool() {
  return (
    <g>
      <path d="M-21-14h42V8h-42z" fill="url(#steel)" stroke="#11151a" />
      <rect x="-12" y="-31" width="24" height="20" rx="4" fill="url(#metal)" stroke="#14161c" />
      <rect x="-15" y="-25" width="30" height="6" rx="2" fill="#212730" stroke="#646e77" />
      <path d="M-28 166v22l12 10h32l12-10v-22" fill="url(#metal)" stroke="#05080b" />
      {Array.from({ length: 4 }, (_, i) => (
        <rect key={i} x="-20" y={183 + i * 5} width="40" height="3" rx="1" fill="url(#steel)" />
      ))}
      <path d="M-12 201h24v10L3 222h-6l-9-11Z" fill="url(#brass)" stroke="#21180d" />
      <path d="M-12 211h24" stroke="#53391d" />
      <path d="M-60 11-47 0h94l13 11v136l-23 30h-74l-23-30Z" fill="url(#metal)" stroke="#939ba5" />
      <path d="M-60 11h120M-55 146h110" stroke="#bfc6cb" opacity=".55" />
      <path d="M-56 13h112v132l-22 28h-68l-22-28Z" fill="url(#case)" stroke="#080a0e" strokeWidth="2" />
      <rect x="-49" y="21" width="98" height="119" rx="6" fill="url(#panel)" stroke="#131820" />
      <path d="M-47 23h94" stroke="#737b85" />
      <rect x="-23" y="29" width="46" height="5" rx="2" fill="currentColor" />
      <circle cy="85" r="43" fill="#080b0f" stroke="#626975" />
      <g transform="translate(0 85)">
        {Array.from({ length: 11 }, (_, i) => (
          <path
            key={i}
            transform={`rotate(${(i * 360) / 11})`}
            d="M-7-13Q-15-30 0-40L14-37Q0-29 0-13Z"
            fill="url(#blade)"
            stroke="#171a1e"
          />
        ))}
        {[19, 27, 35, 40].map((r) => (
          <circle key={r} r={r} fill="none" stroke="#30363c" strokeWidth="1.6" />
        ))}
        {[0, 90, 180, 270].map((r) => (
          <path key={r} d="M0-42V-12" transform={`rotate(${r + 45})`} stroke="#41474e" strokeWidth="3" />
        ))}
        <circle r="15" fill="url(#metal)" stroke="black" />
        <circle r="12" fill="#232830" stroke="#41484f" />
        <circle r="5" fill="currentColor" />
      </g>
      {[-42, 42].map((x) => [31, 132].map((y) => <use key={x + y} href="#bolt" x={x} y={y} />))}
      {[-1, 1].map((k) => (
        <path key={k} transform={`scale(${k} 1)`} d="M25 148h21l-13 18H21Z" fill="#090c11" stroke="#444951" />
      ))}
      <path d="M-30 175h60" stroke="currentColor" strokeWidth="2" />
    </g>
  );
}

export function Gantry({ locale }: { locale: Locale }) {
  const m = useMessages();
  const [active, setActive] = useState(0);
  const [color, , href] = tools[active];
  const names = [m.gantryFilament, m.gantryFlow, m.gantrySpool, m.gantryChanges];
  const feature = names[active];
  return (
    <figure className="gantry panel">
      <div className="gantry-label">
        <h3>{m.gantryTitle}</h3>
        <span>
          <i style={{ color }} /> T{active}
        </span>
      </div>
      <svg
        viewBox="0 0 680 390"
        className="assembly"
        role="img"
        aria-label={m.gantryImage}
      >
        <defs>
          {Object.entries({
            metal: ["#181b20", "#87919a", "#484f58", "#13161c", "#6d747c"],
            steel: ["#364046", "#e2e5e7", "#a9afb6", "#393f46", "#8d959d"],
            brass: ["#875329", "#ffe2a2", "#d0964b", "#865229", "#ffcf87"],
            case: ["#454d57", "#252931", "#171b21", "#10141b"],
            blade: ["#525b66", "#191e24", "#2b3239"],
            panel: ["#494f57", "#343a43", "#262b31"],
            rail: ["#858c96", "#252d35", "#484e54", "#10141a", "#31363c", "#0b0e12"],
          }).map(([name, colors]) => (
            <linearGradient
              key={name}
              id={name}
              x2={["rail", "panel", "case"].includes(name) ? 0 : 1}
              y2={["rail", "panel", "case"].includes(name) ? 1 : 0}
            >
              {colors.map((c, i) => (
                <stop key={i} offset={i / (colors.length - 1)} stopColor={c} />
              ))}
            </linearGradient>
          ))}
          <g id="bolt">
            <circle r="4" fill="#14171e" stroke="#747b82" />
            <path d="m-2 0 1-2h2l1 2-1 2h-2Z" fill="#616873" />
          </g>
          <g id="tool">
            <Tool />
          </g>
          <pattern id="teeth" width="6" height="10" patternUnits="userSpaceOnUse">
            <path d="M2 0v10" stroke="#656e76" strokeWidth="2" />
          </pattern>
        </defs>
        <g stroke="var(--ruler)" strokeDasharray="3 5">
          <path d="M15 58H665M15 313H665" />
          {tools.map((_, i) => (
            <path key={i} d={`M${118 + i * 148} 8v366`} />
          ))}
        </g>
        {[20, 660].map((x) =>
          [58, 313].map((y) => <path key={x + y} d={`M${x - 6} ${y}h12m-6-6v12`} stroke="var(--muted)" />),
        )}
        <rect x="12" y="121" width="656" height="86" fill="url(#rail)" stroke="#070a0f" />
        <rect x="12" y="134" width="656" height="15" fill="#121619" />
        <rect x="12" y="137" width="656" height="8" fill="url(#teeth)" />
        <path d="M12 158H668M12 193H668" stroke="#87909b" strokeWidth="3" />
        <path d="M12 172H668" stroke="#0a0c10" strokeWidth="13" />
        {[15, 635].map((x) => (
          <g key={x} transform={`translate(${x} 115)`}>
            <rect width="30" height="98" rx="3" fill="url(#case)" stroke="#6b7281" />
            <use href="#bolt" x="15" y="13" />
            <use href="#bolt" x="15" y="85" />
          </g>
        ))}
        {tools.map(([accent], i) => (
          <g key={i} transform={`translate(${118 + i * 148} 0)`} color={accent}>
            <path
              d={`M0 94C0 25 ${(i - 1.5) * 24} 42 ${(i - 1.5) * 32} 5`}
              fill="none"
              stroke="#626e79"
              strokeWidth="12"
            />
            <path
              d={`M0 94C0 25 ${(i - 1.5) * 24} 42 ${(i - 1.5) * 32} 5`}
              fill="none"
              stroke="currentColor"
              strokeWidth="6"
            />
            <g
              className={active === i ? "head selected" : "head"}
              style={{ transform: `translateY(${active === i ? 90 : 67}px)` }}
            >
              <use href="#tool" />
              <text
                textAnchor="middle"
                y="163"
                fill="currentColor"
                fontFamily="var(--jet)"
                fontWeight="700"
                fontSize="17"
              >
                T{i}
              </text>
            </g>
            <path d={`M0 ${active === i ? 319 : 297}V350`} stroke="currentColor" strokeDasharray="4 4" />
          </g>
        ))}
      </svg>
      <div role="group" aria-label={m.gantryExplore} className="tool-buttons">
        {tools.map(([c], i) => (
          <button
            key={i}
            aria-pressed={i === active}
            aria-label={`T${i} — ${names[i]}`}
            onClick={() => setActive(i)}
            style={{ borderColor: i === active ? c : undefined }}
          >
            <span style={{ color: c }} />T{i}
          </button>
        ))}
      </div>
      <figcaption className="flex justify-center items-center gap-3" aria-live="polite">
        <span>{m.gantryInspect.replace("{tool}", `T${active}`)}</span>
        <span style={{ color }}>/</span>
        <Link href={docUrl(href, locale)}>
          {feature}
          <ArrowUpRight size={14} />
        </Link>
      </figcaption>
    </figure>
  );
}
