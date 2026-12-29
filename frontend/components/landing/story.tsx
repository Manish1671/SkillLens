"use client";

import { ArrowRight, ChevronDown } from "lucide-react";
import { motion } from "motion/react";
import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";

import { Logo, Roundel } from "@/components/brand";
import { useCity, type CityScene } from "@/components/city/use-city";
import { VIGNETTES } from "@/components/landing/vignettes";
import { MetroMap } from "@/components/metro-map";
import { ThemeToggle } from "@/components/shell";
import { EXAMPLE, EXAMPLE_SCORE } from "@/lib/city/example";
import type { Shot } from "@/lib/city/scene";
import { closeUp, overview } from "@/lib/city/shots";
import type { AreaKey } from "@/lib/types";

const CHAPTERS: { area: AreaKey; title: string; text: string }[] = [
  { area: "dsa", title: "Code in the browser", text: "240 problems in Python, Java, C++, JavaScript and SQL against real tests, with hints when you are stuck and a 170-problem interview sheet that ticks itself." },
  { area: "core_cs", title: "SQL and core CS", text: "Run queries on a live database. Short lessons on DBMS, operating systems, networks and OOP, with the questions interviewers ask." },
  { area: "aptitude", title: "Mocks against the clock", text: "Tests shaped like service and product screenings, scored by area, with every answer explained." },
  { area: "projects", title: "Projects you can defend", text: "Import repositories from GitHub and work through what an interviewer will ask about them." },
  { area: "interview", title: "Interview answers, out loud", text: "HR, project and technical questions with a two-minute timer. Record yourself and listen back." },
  { area: "profile", title: "Resume and applications", text: "Check your resume against a job description without uploading it. Track every company to the offer." },
];

const smooth = (value: number) => value * value * (3 - 2 * value);
function blend(a: Shot, b: Shot, share: number): Shot {
  const mix = (from = 0, to = 0) => from + (to - from) * share;
  // Pull back a little halfway, so the camera arcs over the city instead of sliding through it.
  const lift = Math.sin(share * Math.PI) * 22;
  return {
    x: mix(a.x, b.x),
    y: mix(a.y, b.y),
    z: mix(a.z, b.z),
    distance: mix(a.distance, b.distance) + lift,
    yaw: mix(a.yaw, b.yaw),
    pitch: mix(a.pitch, b.pitch) + lift * 0.006,
    shiftX: mix(a.shiftX, b.shiftX),
    shiftY: mix(a.shiftY, b.shiftY),
  };
}

/** The opening of the site: scroll, and the camera rides each line of an example student's city. */
export function Story() {
  const section = useRef<HTMLElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const shots = useRef<Shot[]>([]);
  const lit = useRef<AreaKey | null>(null);
  const [failed, setFailed] = useState(false);

  const frame = useCallback((scene: CityScene, width: number, height: number) => {
    const aspect = width / height;
    const wide = width >= 768;
    const lines = scene.lines();
    shots.current = [
      overview(aspect, wide ? { shiftY: 0.23, yaw: -0.4, pitch: 0.44 } : { shiftY: 0.2 }),
      ...CHAPTERS.map(({ area }, index) => {
        const item = lines.find((line) => line.line.key === area)!;
        return closeUp(item, aspect * (wide ? 0.6 : 1), wide ? { shiftX: index % 2 ? -0.2 : 0.2 } : { shiftY: -0.22, pitch: 0.6 });
      }),
      { x: 0, y: 7, z: 0, distance: wide ? 44 : 60, yaw: 0.5, pitch: 0.24, shiftX: wide ? 0.2 : 0, shiftY: wide ? 0 : -0.2 },
    ];
  }, []);

  const follow = useCallback((scene: CityScene | null, instant = false) => {
    const box = section.current?.getBoundingClientRect();
    if (!scene || !box || !shots.current.length) return;
    const last = shots.current.length - 1;
    let place = Math.max(0, Math.min(last, -box.top / innerHeight));
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) place = Math.round(place);
    const index = Math.min(last - 1, Math.floor(place));
    // Hold still while a chapter is being read, and travel in between.
    const share = smooth(Math.max(0, Math.min(1, (place - index - 0.15) / 0.7)));
    scene.look(blend(shots.current[index], shots.current[index + 1], share), instant);
    const area = CHAPTERS[Math.round(place) - 1]?.area ?? null;
    if (area !== lit.current) {
      lit.current = area;
      scene.highlight(area);
    }
  }, []);

  const { scene, status } = useCity(canvas, {
    lines: EXAMPLE,
    score: EXAMPLE_SCORE,
    onResize: (city, width, height) => {
      const first = !shots.current.length;
      frame(city, width, height);
      follow(city, first);
    },
  });

  useEffect(() => {
    const onScroll = () => follow(scene.current);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [follow, scene]);
  useEffect(() => {
    if (status === "failed") setFailed(true);
  }, [status]);

  return (
    <section ref={section} className="sky relative">
      <div className="sticky top-0 h-dvh overflow-hidden">
        {failed ? (
          <div className="absolute inset-x-4 bottom-6 mx-auto max-w-5xl rounded-2xl bg-surface p-5 shadow-lift sm:p-8">
            <MetroMap lines={EXAMPLE} score={EXAMPLE_SCORE} linked={false} />
          </div>
        ) : (
          <canvas
            ref={canvas}
            aria-hidden="true"
            className={`h-full w-full transition-opacity duration-1000 ${status === "ready" ? "opacity-100" : "opacity-0"}`}
          />
        )}
      </div>

      <div className="relative -mt-[100dvh]">
        <header className="absolute inset-x-0 top-0 z-10 mx-auto flex max-w-[80rem] items-center justify-between px-4 py-4 sm:px-8">
          <Logo />
          <nav className="flex items-center gap-1" aria-label="Account">
            <ThemeToggle className="grid h-10 w-10 place-items-center rounded-lg hover:bg-ink/10" />
            <Link href="/login" className="btn hover:bg-ink/10">
              Sign in
            </Link>
          </nav>
        </header>

        <div className="flex h-dvh flex-col items-center px-4 pt-24 text-center sm:px-8 lg:pt-[13vh]">
          <h1 className="max-w-[78rem] text-[2.7rem] font-black leading-[0.98] sm:text-7xl lg:text-[5.4rem]">
            {["Your whole placement prep,", "in one city."].map((part, index) => (
              <span key={part} className="block overflow-hidden pb-[0.08em]">
                <span className="rise-line block" style={{ animationDelay: `${index * 130}ms` }}>
                  {part}
                </span>
              </span>
            ))}
          </h1>
          <p className="mt-4 max-w-xl text-base text-ink/75 sm:text-lg">
            Every skill is a building and every subject a line. Practise, take mocks and connect your
            coding profiles, and watch it grow into an offer.
          </p>
          <div className="mt-6 flex flex-wrap justify-center gap-3">
            <Link href="/register" className="btn btn-primary group min-h-12 px-6 text-base">
              Build my city
              <ArrowRight className="transition-transform duration-300 group-hover:translate-x-1" />
            </Link>
            <Link href="/practice" className="btn btn-secondary min-h-12 px-6 text-base">
              Try a problem
            </Link>
          </div>
          <a href="#dsa" className="mb-5 mt-auto flex items-center gap-1.5 rounded-full bg-surface px-4 py-2 text-sm font-medium shadow-lift" aria-label="Ride the lines">
            Ride the lines
            <ChevronDown className="nudge h-4 w-4" aria-hidden="true" />
          </a>
        </div>

        {CHAPTERS.map((chapter, index) => {
          const Vignette = VIGNETTES[chapter.area];
          return (
            <div
              key={chapter.area}
              id={chapter.area}
              data-area={chapter.area}
              className={`mx-auto flex min-h-dvh max-w-[80rem] items-end px-4 pb-8 sm:px-8 md:items-center md:pb-0 ${index % 2 ? "md:justify-end" : ""}`}
            >
              <motion.article
                initial={{ opacity: 0, y: 60 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ amount: 0.35 }}
                transition={{ type: "spring", stiffness: 90, damping: 18 }}
                className="w-full overflow-hidden rounded-3xl bg-surface shadow-lift md:w-[26rem]"
              >
                <div className="p-6 sm:p-7">
                  <Roundel area={chapter.area} size="lg" />
                  <h2 className="mt-4 text-3xl leading-[1.05] sm:text-4xl">{chapter.title}</h2>
                  <p className="mt-2 text-muted">{chapter.text}</p>
                </div>
                <div className="bg-tone p-4 text-tone-on sm:p-5">
                  <Vignette />
                </div>
              </motion.article>
            </div>
          );
        })}

        <div className="mx-auto flex min-h-dvh max-w-[80rem] items-end px-4 pb-10 sm:px-8 md:items-center md:pb-0">
          <motion.div
            initial={{ opacity: 0, y: 60 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ amount: 0.35 }}
            transition={{ type: "spring", stiffness: 90, damping: 18 }}
            className="max-w-lg rounded-3xl bg-surface p-6 shadow-lift sm:p-8"
          >
            <h2 className="text-4xl leading-[1.02] sm:text-5xl">
              It all adds up to one tower
            </h2>
            <p className="mt-3 text-muted">
              A hundred floors, one for each point. Every floor takes the colour of the subject that
              earned it, so one look tells you what is carrying you and what is missing.
            </p>
          </motion.div>
        </div>
      </div>
    </section>
  );
}
