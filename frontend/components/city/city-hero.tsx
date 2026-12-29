"use client";

import { ArrowLeft, ArrowUpRight, Flame, Rotate3d } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState, type PointerEvent } from "react";

import { Roundel } from "@/components/brand";
import { useCity, type CityScene, type Hit } from "@/components/city/use-city";
import { MapLegend, MetroMap, stationNote } from "@/components/metro-map";
import { Count } from "@/components/motion";
import { Segmented, Stop } from "@/components/ui";
import { closeUp, overview } from "@/lib/city/shots";
import { areaNote, plural } from "@/lib/format";
import type { AreaKey, AreaLine, Dashboard, Station } from "@/lib/types";

type View = "city" | "map";
const RANK = { done: 0, started: 1, open: 2 };
const byProgress = (a: Station, b: Station) => RANK[a.state] - RANK[b.state];

function useView(): [View, (view: View) => void] {
  const [view, setView] = useState<View>("city");
  useEffect(() => {
    try {
      if (localStorage.getItem("map-view") === "map") setView("map");
    } catch {
      // Private windows may refuse storage; the city is the default.
    }
  }, []);
  return [
    view,
    (next) => {
      setView(next);
      try {
        localStorage.setItem("map-view", next);
      } catch {
        // The choice still applies until the page is closed.
      }
    },
  ];
}

function Figures({ data }: { data: Dashboard }) {
  const figures = [
    data.days_left !== null ? { label: "Days left", value: data.days_left } : null,
    { label: "Day streak", value: data.totals.streak, flame: data.totals.streak > 0 },
    { label: "Done this week", value: data.week_count, of: data.weekly_goal },
  ].filter((figure) => figure !== null);
  return (
    <dl className="flex gap-6 sm:gap-8">
      {figures.map((figure) => (
        <div key={figure.label}>
          <dd className="flex items-center gap-1 font-display text-3xl font-black leading-none sm:text-4xl">
            <Count value={figure.value} />
            {"of" in figure ? <span className="text-lg text-muted">/{figure.of}</span> : null}
            {"flame" in figure && figure.flame ? (
              <Flame className="flame h-6 w-6 fill-[#ff8a1f] text-[#ff8a1f]" aria-hidden="true" />
            ) : null}
          </dd>
          <dt className="mt-1 text-xs text-muted sm:text-sm">{figure.label}</dt>
        </div>
      ))}
    </dl>
  );
}

function LineTab({ line, active, onSelect }: { line: AreaLine; active: boolean; onSelect: () => void }) {
  const share = Math.max(0, Math.min(1, line.score ?? 0));
  return (
    <li data-area={line.key} className="contents">
      <button
        type="button"
        aria-pressed={active}
        onClick={onSelect}
        className={`group relative flex min-w-0 flex-col gap-2 rounded-xl p-2.5 sm:p-3 text-left transition-colors duration-300 ${
          active ? "bg-tone text-tone-on" : "bg-surface/80 hover:bg-surface"
        }`}
      >
        <span className="flex items-center gap-1.5 sm:gap-2">
          <Roundel
            area={line.key}
            size="sm"
            className={`transition-transform duration-300 group-hover:-rotate-12 group-hover:scale-110 ${active ? "ring-2 ring-tone-on/60" : ""}`}
          />
          <span className="truncate text-[13px] font-medium sm:text-sm">{line.name}</span>
        </span>
        <span className="flex items-baseline gap-1 font-display text-2xl font-black leading-none">
          {line.score === null ? <span aria-label="Not measured">–</span> : <Count value={line.score * 100} />}
          {line.target ? (
            <span className={`text-sm font-bold ${active ? "opacity-80" : "text-muted"}`}>
              /{Math.round(line.target * 100)}
            </span>
          ) : null}
        </span>
        <span
          className={`relative h-1.5 rounded-full ${active ? "bg-tone-on/30" : "bg-tone/20"}`}
          aria-hidden="true"
        >
          <motion.span
            className={`absolute inset-y-0 left-0 rounded-full ${active ? "bg-tone-on" : "bg-tone"}`}
            initial={{ width: 0 }}
            animate={{ width: `${share * 100}%` }}
            transition={{ duration: 1.1, delay: 0.5, ease: [0.16, 1, 0.3, 1] }}
          />
          {line.target ? (
            <span
              className={`absolute -top-[3px] h-3 w-[3px] -translate-x-1/2 rounded-full ${active ? "bg-tone-on" : "bg-ink"}`}
              style={{ left: `${line.target * 100}%` }}
            />
          ) : null}
        </span>
      </button>
    </li>
  );
}

/** Every skill on the chosen line. Pointing at one lights up its building. */
function LinePanel({
  line,
  onPoint,
  onClose,
}: {
  line: AreaLine;
  onPoint: (key?: string) => void;
  onClose: () => void;
}) {
  return (
    <motion.section
      key={line.key}
      data-area={line.key}
      aria-label={`${line.name} skills`}
      initial={{ opacity: 0, x: 40 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 40 }}
      transition={{ type: "spring", stiffness: 260, damping: 30 }}
      className="z-20 flex flex-col overflow-hidden rounded-2xl border border-line bg-surface shadow-lift md:absolute md:bottom-4 md:right-4 md:top-4 md:w-72"
    >
      <div className="bg-tone p-4 text-tone-on">
        <button
          type="button"
          onClick={onClose}
          className="-ml-1 mb-2 inline-flex items-center gap-1 rounded px-1 text-sm font-medium opacity-90 hover:opacity-100"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" /> Whole city
        </button>
        <h2 className="text-2xl">{line.name}</h2>
        <p className="text-sm">
          {line.done} of {line.total} done. {areaNote(line)}.
        </p>
      </div>
      <ul className="max-h-72 flex-1 overflow-y-auto p-2 [scrollbar-width:thin] md:max-h-none">
        {[...line.stations].sort(byProgress).map((station, index) => (
          <motion.li
            key={station.key}
            initial={{ opacity: 0, x: 16 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.08 + index * 0.025 }}
          >
            <Link
              href={station.href}
              onMouseEnter={() => onPoint(station.key)}
              onMouseLeave={() => onPoint()}
              onFocus={() => onPoint(station.key)}
              onBlur={() => onPoint()}
              className="row-link flex items-center gap-3 rounded-lg px-2 py-2 text-sm"
            >
              <Stop state={station.state} />
              <span className="min-w-0 flex-1 truncate font-medium">{station.name}</span>
              <span className="font-mono text-xs tabular-nums text-muted">
                {station.score === null ? "" : `${station.estimated ? "~" : ""}${Math.round(station.score * 100)}`}
              </span>
            </Link>
          </motion.li>
        ))}
      </ul>
    </motion.section>
  );
}

function CityView({
  data,
  chosen,
  pointed,
  onChoose,
  onFail,
}: {
  data: Dashboard;
  chosen: AreaKey | null;
  pointed?: string;
  onChoose: (key: AreaKey | null) => void;
  onFail: () => void;
}) {
  const router = useRouter();
  const canvas = useRef<HTMLCanvasElement>(null);
  const tip = useRef<HTMLDivElement>(null);
  const names = useRef(new Map<string, HTMLSpanElement>());
  const aspect = useRef(2);
  const picked = useRef<AreaKey | null>(chosen);
  picked.current = chosen;
  const hit = useRef<Hit | null>(null);
  const [hover, setHover] = useState<Hit | null>(null);
  const press = useRef<{ x: number; moved: number } | null>(null);

  const aim = useCallback((scene: CityScene, instant = false) => {
    const line = scene.lines().find((item) => item.line.key === picked.current);
    const wide = aspect.current > 1.15;
    scene.look(
      line
        ? closeUp(line, aspect.current * (wide ? 0.66 : 1), { shiftX: wide ? -0.15 : 0, shiftY: 0.04 })
        : overview(aspect.current, { shiftY: wide ? 0.09 : 0.02 }),
      instant,
    );
    scene.highlight(line ? line.line.key : null);
  }, []);

  const { scene, status } = useCity(canvas, {
    lines: data.lines,
    score: data.score,
    onReady: (city) => aim(city, true),
    onResize: (city, width, height) => {
      const first = aspect.current === 2;
      aspect.current = width / height;
      aim(city, first);
    },
    onFrame: (city) => {
      const target = hit.current;
      if (target && tip.current) {
        const { station } = target;
        const spot = city.project(station.building.x, station.height + 1.2, station.building.z);
        const width = canvas.current?.clientWidth ?? 0;
        tip.current.style.transform = `translate(${Math.max(8, Math.min(width - 232, spot.x - 112))}px, ${Math.max(150, spot.y)}px) translateY(-100%)`;
      }
      for (const item of city.lines()) {
        const element = names.current.get(item.line.key);
        const end = item.stations[0];
        if (!element || !end) continue;
        const spot = city.project(end.x, 4.6, end.z);
        const edge = element.offsetWidth / 2 + 6;
        const x = Math.max(edge, Math.min((canvas.current?.clientWidth ?? 0) - edge, spot.x));
        element.style.transform = `translate(${x}px, ${spot.y}px) translate(-50%, -100%)`;
      }
    },
  });

  useEffect(() => {
    if (scene.current) aim(scene.current);
  }, [chosen, scene, aim]);
  useEffect(() => {
    scene.current?.mark(chosen, pointed);
  }, [chosen, pointed, scene]);
  useEffect(() => {
    if (status === "failed") onFail();
  }, [status, onFail]);

  function setHit(next: Hit | null) {
    if (next?.station.key === hit.current?.station.key && next?.area === hit.current?.area) return;
    hit.current = next;
    setHover(next);
    scene.current?.mark(next?.area ?? null, next?.station.key);
  }

  function move(event: PointerEvent<HTMLCanvasElement>) {
    const box = event.currentTarget.getBoundingClientRect();
    if (press.current) {
      const step = event.clientX - press.current.x;
      press.current.x = event.clientX;
      press.current.moved += Math.abs(step);
      scene.current?.spinBy(-step * 0.006);
    }
    setHit(
      scene.current?.point(
        ((event.clientX - box.left) / box.width) * 2 - 1,
        1 - ((event.clientY - box.top) / box.height) * 2,
      ) ?? null,
    );
  }

  function release() {
    const moved = press.current?.moved ?? 0;
    press.current = null;
    if (moved > 6 || !hit.current) return;
    if (hit.current.area === picked.current) router.push(hit.current.station.href);
    else onChoose(hit.current.area);
  }

  const station = hover?.station;
  return (
    <>
      <canvas
        ref={canvas}
        aria-hidden="true"
        className={`absolute inset-0 h-full w-full touch-pan-y transition-opacity duration-700 ${status === "ready" ? "opacity-100" : "opacity-0"} ${hover ? "cursor-pointer" : "cursor-grab active:cursor-grabbing"}`}
        onPointerDown={(event) => {
          press.current = { x: event.clientX, moved: 0 };
          event.currentTarget.setPointerCapture(event.pointerId);
          move(event);
        }}
        onPointerMove={move}
        onPointerUp={release}
        onPointerCancel={() => (press.current = null)}
        onPointerLeave={() => {
          scene.current?.point(null, null);
          setHit(null);
        }}
      />
      <div aria-hidden="true" className="pointer-events-none absolute inset-0 overflow-hidden">
        {data.lines.map((line) => (
          <span
            key={line.key}
            data-area={line.key}
            ref={(element) => {
              if (element) names.current.set(line.key, element);
              else names.current.delete(line.key);
            }}
            className={`absolute left-0 top-0 whitespace-nowrap rounded-full bg-tone px-2.5 py-0.5 font-display text-xs font-extrabold text-tone-on shadow-lift transition-opacity duration-500 ${
              status === "ready" && !chosen ? "opacity-100" : "opacity-0"
            }`}
          >
            {line.name}
          </span>
        ))}
        <div
          ref={tip}
          data-area={hover?.area}
          className={`absolute left-0 top-0 w-56 rounded-xl bg-board p-3 text-sm text-white shadow-lift transition-opacity duration-150 ${station ? "opacity-100" : "opacity-0"}`}
        >
          {station ? (
            <>
              <p className="font-display text-base font-extrabold leading-tight">{station.name}</p>
              <p className="mt-0.5 text-board-text">{stationNote(station)}</p>
              {station.guide && station.solved !== null ? (
                <p className="text-board-text">
                  {station.solved} of about {station.guide} problems solved
                </p>
              ) : null}
            </>
          ) : null}
        </div>
      </div>
      {status === "loading" ? (
        <p role="status" className="absolute inset-0 grid place-items-center text-sm text-muted">
          Building your city…
        </p>
      ) : null}
    </>
  );
}

/** The top of the dashboard: the score, and the whole preparation as a city you can explore. */
export function CityHero({ data }: { data: Dashboard }) {
  const [view, setView] = useView();
  const [failed, setFailed] = useState(false);
  const [chosen, setChosen] = useState<AreaKey | null>(null);
  const [pointed, setPointed] = useState<string>();
  const score = Math.round(data.score ?? 0);
  const reach = Math.round(data.potential);
  const line = data.lines.find((item) => item.key === chosen);
  const city = view === "city" && !failed;
  const fail = useCallback(() => setFailed(true), []);
  const title =
    data.score === null ? "Let's find out where you stand" : `You're at ${score} of 100 for ${data.target?.name}`;

  return (
    <section
      aria-label="Your placement map"
      className="sky relative -mx-4 -mt-6 overflow-hidden px-4 pb-4 pt-6 sm:-mx-6 sm:px-6 md:mx-0 md:mt-0 md:rounded-3xl md:border md:border-line md:p-6"
    >
      <header className="pointer-events-none relative z-10 flex flex-wrap items-start justify-between gap-x-8 gap-y-5">
        <div>
          <h1 aria-label={title} className="max-w-xl text-[2rem] leading-[1.04] sm:text-5xl">
            {data.score === null ? (
              title
            ) : (
              <span aria-hidden="true">
                You&apos;re at <Count value={score} /> of 100 for {data.target?.name}
              </span>
            )}
          </h1>
          <p className="mt-2 max-w-md text-muted">
            {data.score === null
              ? "Pick a target. Every skill you measure then becomes a building here."
              : reach > 0
                ? `${Math.round(data.proven)} of those points are proven. Reaching your targets would add ${plural(reach, "floor")} to the tower.`
                : "Every area is at its target. Keep it there with revision and mocks."}
          </p>
        </div>
        <Figures data={data} />
      </header>

      {city ? (
        <div className="relative">
          <div className="relative h-[22rem] md:static md:h-[25rem]">
            <div className="absolute -inset-x-4 inset-y-0 sm:-inset-x-6 md:-bottom-4 md:-top-32">
              <CityView data={data} chosen={chosen} pointed={pointed} onChoose={setChosen} onFail={fail} />
            </div>
          </div>
          <AnimatePresence>
            {line ? <LinePanel line={line} onPoint={setPointed} onClose={() => setChosen(null)} /> : null}
          </AnimatePresence>
        </div>
      ) : (
        <div className="relative my-6 rounded-2xl bg-surface p-4 sm:p-5">
          <MetroMap lines={data.lines} score={data.score} />
          <div className="mt-4 border-t border-line pt-4">
            <MapLegend />
          </div>
        </div>
      )}

      <div className="relative z-10">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-3 text-sm">
          {failed ? (
            <span />
          ) : (
            <Segmented
              label="View"
              value={view}
              options={[
                { value: "city", label: "City" },
                { value: "map", label: "Line map" },
              ]}
              onChange={setView}
            />
          )}
          {city ? (
            <span className="hidden items-center gap-1.5 text-muted lg:flex">
              <Rotate3d className="h-4 w-4" aria-hidden="true" />
              Taller buildings are stronger skills. Drag to turn, click a line to go closer.
            </span>
          ) : null}
          <Link href="/analysis" className="link inline-flex items-center gap-1">
            Full analysis <ArrowUpRight className="h-3.5 w-3.5" aria-hidden="true" />
          </Link>
        </div>
        {city ? (
          <ul className="grid grid-cols-3 gap-2 md:grid-cols-6">
            {data.lines.map((item) => (
              <LineTab
                key={item.key}
                line={item}
                active={item.key === chosen}
                onSelect={() => setChosen(item.key === chosen ? null : item.key)}
              />
            ))}
          </ul>
        ) : null}
      </div>
    </section>
  );
}
