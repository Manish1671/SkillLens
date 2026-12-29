import { ArrowRight } from "lucide-react";
import { motion } from "motion/react";

import { Roundel } from "@/components/brand";
import { SmartLink } from "@/components/plan-task";
import { Badge } from "@/components/ui";
import type { Gap } from "@/lib/types";

// Percent gaps arrive as 0–1 shares, everything else as plain counts.
const number = (value: number, unit: string) =>
  unit === "%" ? `${Math.round(value * 100)}%` : Math.round(value).toLocaleString("en-IN");

/** Where you are on the way to where you need to be. */
export function GapBar({ gap }: { gap: Gap }) {
  if (gap.target === null) return null;
  const share = Math.min(1, (gap.current ?? 0) / gap.target);
  return (
    <div className="mt-2.5 flex items-center gap-3 text-xs text-muted">
      <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-sunken">
        <motion.div
          className="h-full rounded-full bg-tone"
          initial={{ width: 0 }}
          whileInView={{ width: `${share * 100}%` }}
          viewport={{ once: true }}
          transition={{ duration: 0.9, ease: [0.16, 1, 0.3, 1] }}
        />
      </div>
      <span className="shrink-0 tabular-nums">
        {gap.current === null
          ? `Target ${number(gap.target, gap.unit)}`
          : `${number(gap.current, gap.unit)} of ${number(gap.target, gap.unit)}`}
        {gap.unit === "%" ? "" : ` ${gap.unit}`}
      </span>
    </div>
  );
}

export function GapCard({ gap, rank, detailed }: { gap: Gap; rank?: number; detailed?: boolean }) {
  return (
    <li data-area={gap.area}>
      <SmartLink href={gap.href} className="row-link group flex gap-4 px-5 py-4">
        {rank ? (
          <span className="w-6 shrink-0 pt-1 text-right font-display text-2xl font-black tabular-nums leading-none text-muted">
            {rank}
          </span>
        ) : null}
        <Roundel area={gap.area} className="transition-transform duration-300 group-hover:-rotate-12 group-hover:scale-110" />
        <span className="min-w-0 flex-1">
          <span className="flex flex-wrap items-center gap-2">
            <span className="font-medium group-hover:underline">{gap.title}</span>
            {gap.points >= 0.5 ? <Badge tone="good">+{Math.round(gap.points)} points</Badge> : null}
          </span>
          <span className="mt-0.5 block text-sm text-muted">{gap.why}</span>
          {detailed ? (
            <>
              <GapBar gap={gap} />
              <span className="mt-2.5 flex items-center gap-1.5 text-sm">
                {gap.fix}
                <ArrowRight
                  className="h-3.5 w-3.5 shrink-0 transition-transform group-hover:translate-x-1"
                  aria-hidden="true"
                />
              </span>
            </>
          ) : null}
        </span>
      </SmartLink>
    </li>
  );
}
