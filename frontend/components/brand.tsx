import {
  Calculator,
  Code2,
  Database,
  FileUser,
  Hammer,
  MessagesSquare,
  Timer,
  type LucideIcon,
} from "lucide-react";

import type { AreaKey } from "@/lib/types";

export function Logo({ className = "", compact }: { className?: string; compact?: boolean }) {
  return (
    <span
      className={`inline-flex items-center gap-2.5 font-display text-lg font-black tracking-tight ${className}`}
    >
      <svg viewBox="0 0 32 32" className="h-8 w-8" fill="none" aria-hidden="true">
        <rect x="0.5" y="0.5" width="31" height="31" rx="7" fill="#141518" stroke="#3A3C44" />
        <g strokeWidth="3.6" strokeLinejoin="round">
          <path d="M3 8h7l8 8h3" stroke="#4A80FF" />
          <path d="M3 16h18" stroke="#F0A500" />
          <path d="M3 24h7l8-8h3" stroke="#E5352B" />
        </g>
        <circle cx="22.5" cy="16" r="5" fill="#141518" stroke="#fff" strokeWidth="3" />
      </svg>
      <span className={compact ? "md:max-lg:sr-only" : ""}>SkillLens</span>
    </span>
  );
}

export const AREAS: { key: AreaKey; name: string; icon: LucideIcon }[] = [
  { key: "dsa", name: "DSA", icon: Code2 },
  { key: "core_cs", name: "Core CS", icon: Database },
  { key: "aptitude", name: "Aptitude", icon: Calculator },
  { key: "projects", name: "Projects", icon: Hammer },
  { key: "interview", name: "Interview", icon: MessagesSquare },
  { key: "profile", name: "Profile", icon: FileUser },
];

export const areaName = (key: string) => AREAS.find((area) => area.key === key)?.name ?? key;

const SIZES = { sm: "h-6 w-6", md: "h-8 w-8", lg: "h-11 w-11" };

/** The line symbol of an area: its colour plus an icon, so colour never works alone. */
export function Roundel({
  area,
  size = "md",
  className = "",
}: {
  area: string;
  size?: keyof typeof SIZES;
  className?: string;
}) {
  const Icon = AREAS.find((item) => item.key === area)?.icon ?? Timer;
  return (
    <span
      data-area={area}
      aria-hidden="true"
      className={`grid shrink-0 place-items-center rounded-full bg-tone text-tone-on ${SIZES[size]} ${className}`}
    >
      <Icon className="h-[52%] w-[52%]" strokeWidth={2.4} />
    </span>
  );
}
