"use client";

import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { useEffect, useMemo, useRef, useState } from "react";

import { Roundel } from "@/components/brand";
import { Stop } from "@/components/ui";
import { areaNote } from "@/lib/format";
import { layoutMetro, type PlacedStation } from "@/lib/metro";
import type { AreaKey, AreaLine, Station } from "@/lib/types";

const MIN_MAP_WIDTH = 690;

const STATE_TEXT = { done: "Done", started: "In progress", open: "Not started" };

export function stationNote(station: Station): string {
  if (station.score === null) return STATE_TEXT[station.state];
  const score = `${Math.round(station.score * 100)}%`;
  if (station.estimated) return `${score}, estimated from what you solved elsewhere`;
  return station.results ? `${score} from ${station.results} results` : score;
}

export function MapLegend() {
  return (
    <ul className="flex flex-wrap gap-x-5 gap-y-2 text-sm text-muted">
      {(["done", "started", "open"] as const).map((state) => (
        <li key={state} className="hidden items-center gap-2 sm:flex">
          <Stop state={state} />
          {STATE_TEXT[state]}
        </li>
      ))}
      <li className="hidden sm:list-item">Thicker lines count for more of your score.</li>
    </ul>
  );
}

function ScoreText({ line }: { line: AreaLine }) {
  return (
    <span className="tabular-nums">
      {line.score === null ? "–" : Math.round(line.score * 100)}
      {line.target ? (
        <span className="font-normal text-muted"> / {Math.round(line.target * 100)}</span>
      ) : null}
    </span>
  );
}

/** Phones: one row per line, since a map would not fit. */
function MapRows({ lines, linked }: { lines: AreaLine[]; linked: boolean }) {
  return (
    <ul className="divide-y divide-line">
      {lines.map((line) => {
        const stations = [...line.stations].sort(
          (a, b) => ["done", "started", "open"].indexOf(a.state) - ["done", "started", "open"].indexOf(b.state),
        );
        const next = stations.find((station) => station.state !== "done");
        return (
          <li key={line.key} data-area={line.key} className="py-4 first:pt-0 last:pb-0">
            <div className="flex items-center gap-3">
              <Roundel area={line.key} />
              <span className="flex-1 font-display text-base font-extrabold">{line.name}</span>
              <span className="font-display text-lg font-extrabold">
                <ScoreText line={line} />
              </span>
            </div>
            <div className="relative mt-3 flex justify-between" aria-hidden="true">
              <span className="absolute inset-x-1 top-1/2 h-1 -translate-y-1/2 rounded-full bg-tone/25" />
              {stations.map((station) => (
                <span
                  key={station.key}
                  className={`relative h-3.5 w-3.5 rounded-full border-[3px] ${
                    station.state === "open"
                      ? "border-tone/40 bg-surface"
                      : station.state === "done"
                        ? "border-tone bg-tone"
                        : "border-tone bg-surface"
                  }`}
                />
              ))}
            </div>
            <p className="mt-2 text-sm text-muted">
              {line.done} of {line.total} done.{" "}
              {next && linked ? (
                <Link href={next.href} className="link">
                  Next: {next.name}
                </Link>
              ) : (
                areaNote(line)
              )}
            </p>
          </li>
        );
      })}
    </ul>
  );
}

/** Six areas as six lines, every skill a station, all ending at the placement score. */
export function MetroMap({
  lines,
  score,
  linked = true,
}: {
  lines: AreaLine[];
  score: number | null;
  linked?: boolean;
}) {
  const frame = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(0);
  const [active, setActive] = useState<{ area: AreaKey; station: PlacedStation } | null>(null);

  useEffect(() => {
    const element = frame.current;
    if (!element) return;
    setWidth(Math.round(element.clientWidth));
    if (typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(([entry]) => setWidth(Math.round(entry.contentRect.width)));
    observer.observe(element);
    return () => observer.disconnect();
  }, []);

  const layout = useMemo(() => layoutMetro(lines, Math.max(width, MIN_MAP_WIDTH)), [lines, width]);
  const { hub, height } = layout;

  if (width < MIN_MAP_WIDTH) {
    return (
      <div ref={frame} className={width ? "" : "min-h-80"}>
        {width ? <MapRows lines={lines} linked={linked} /> : null}
      </div>
    );
  }

  return (
    <div ref={frame} className="relative" style={{ height }}>
      <svg width={width} height={height} className="absolute inset-0 overflow-visible" aria-hidden="true">
        {layout.lines.map(({ line, path, width: stroke, covered, stations }, index) => (
          <g key={line.key} data-area={line.key}>
            <path
              d={path}
              fill="none"
              className="stroke-tone"
              strokeWidth={stroke}
              strokeLinecap="round"
              opacity={0.22}
            />
            {covered ? (
              <path
                d={path}
                fill="none"
                className="animate-draw stroke-tone"
                strokeWidth={stroke}
                strokeLinecap="round"
                pathLength={1}
                strokeDasharray={`${covered} 2`}
                style={{ animationDelay: `${index * 60}ms` }}
              />
            ) : null}
            {stations.map((station) => {
              const here = active?.area === line.key && active.station.key === station.key;
              return (
                <g key={station.key}>
                  <circle
                    cx={station.x}
                    cy={station.y}
                    r={here ? 10 : 7.5}
                    strokeWidth={3.5}
                    className={`transition-[r] ${
                      station.state === "open"
                        ? "fill-surface stroke-muted/60"
                        : station.state === "done"
                          ? "fill-ink stroke-ink"
                          : "fill-surface stroke-tone"
                    }`}
                  />
                  {station.state === "done" ? (
                    <path
                      d={`M${station.x - 3.6} ${station.y + 0.2}l2.6 2.6 4.8-5.2`}
                      fill="none"
                      strokeWidth={2}
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      className="stroke-surface"
                    />
                  ) : null}
                  {station.state === "started" && !here ? (
                    <circle cx={station.x} cy={station.y} r={3.2} className="fill-tone" />
                  ) : null}
                </g>
              );
            })}
          </g>
        ))}
        <circle cx={hub.x} cy={hub.y} r={hub.r} strokeWidth={9} className="fill-surface stroke-ink" />
      </svg>

      <div
        className="absolute grid -translate-x-1/2 -translate-y-1/2 place-items-center text-center"
        style={{ left: hub.x, top: hub.y }}
      >
        <span className="font-display text-[2.6rem] font-black leading-none tabular-nums tracking-tight">
          {score === null ? "–" : Math.round(score)}
        </span>
        <span className="text-xs text-muted">out of 100</span>
      </div>

      <ul>
        {layout.lines.map(({ line, y, stations, next }) => (
          <li key={line.key}>
            <div
              className="absolute flex w-40 -translate-y-1/2 items-center gap-2.5"
              style={{ left: 0, top: y }}
            >
              <Roundel area={line.key} />
              <div className="leading-tight">
                <p className="font-display text-[15px] font-extrabold">{line.name}</p>
                <p className="text-sm font-medium">
                  <ScoreText line={line} />
                </p>
              </div>
            </div>
            {stations.map((station) => {
              const show = () => setActive({ area: line.key, station });
              const name = `${line.name}: ${station.name}. ${stationNote(station)}`;
              const place = {
                className: "absolute h-9 w-6 -translate-x-1/2 -translate-y-1/2 rounded-full",
                style: { left: station.x, top: station.y },
                onMouseEnter: show,
                onMouseLeave: () => setActive(null),
                onFocus: show,
                onBlur: () => setActive(null),
              };
              return linked ? (
                <Link key={station.key} href={station.href} aria-label={name} {...place} />
              ) : (
                <span key={station.key} role="img" aria-label={name} {...place} />
              );
            })}
            {next && !active ? (
              <span
                aria-hidden="true"
                className="pointer-events-none absolute max-w-36 -translate-x-1/2 animate-rise truncate text-xs font-medium text-muted"
                style={{ left: next.x, top: y + 11 }}
              >
                {next.name}
              </span>
            ) : null}
          </li>
        ))}
      </ul>

      {active ? (
        <div
          data-area={active.area}
          className="pointer-events-none absolute z-10 w-56 rounded-lg bg-board p-3 text-sm text-white shadow-lift"
          style={{
            left: Math.min(Math.max(active.station.x - 112, 0), width - 224),
            top: active.station.y + (active.station.y > height / 2 ? -16 : 18),
            transform: active.station.y > height / 2 ? "translateY(-100%)" : undefined,
          }}
        >
          <p className="font-display text-base font-extrabold">{active.station.name}</p>
          <p className="text-board-text">{stationNote(active.station)}</p>
          {active.station.guide && active.station.solved !== null ? (
            <p className="text-board-text">
              {active.station.solved} of about {active.station.guide} problems solved
            </p>
          ) : null}
          {linked ? (
            <p className="mt-1.5 flex items-center gap-1 font-medium">
              Open <ArrowRight className="h-3.5 w-3.5" />
            </p>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
