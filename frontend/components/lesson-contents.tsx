"use client";

import { useEffect, useRef, useState } from "react";

/** The parts of the lesson as a short line. The train follows you as you read. */
export function LessonContents() {
  const [stops, setStops] = useState<{ name: string; element: HTMLElement }[]>([]);
  const [at, setAt] = useState(0);
  const [top, setTop] = useState(0);
  const list = useRef<HTMLOListElement>(null);

  useEffect(() => {
    const found = [...document.querySelectorAll<HTMLElement>("[data-stop]")].map((element) => ({
      name: element.dataset.stop!,
      element,
    }));
    setStops(found);
    let frame = 0;
    const follow = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const line = window.innerHeight * 0.4;
        setAt(Math.max(0, found.findLastIndex(({ element }) => element.getBoundingClientRect().top < line)));
      });
    };
    follow();
    window.addEventListener("scroll", follow, { passive: true });
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", follow);
    };
  }, []);

  useEffect(() => {
    const row = list.current?.children[at] as HTMLElement | undefined;
    if (row) setTop(row.offsetTop + row.offsetHeight / 2);
  }, [at, stops]);

  if (!stops.length) return null;
  return (
    <nav aria-label="In this lesson" className="sticky top-6 hidden lg:block">
      <h2 className="mb-2 text-base">In this lesson</h2>
      <ol ref={list} className="relative">
        {stops.map((stop, index) => (
          <li key={stop.name} className="relative">
            {index < stops.length - 1 ? (
              <span className={`absolute left-[9px] top-1/2 h-full w-1.5 ${index < at ? "bg-tone" : "bg-tone/25"}`} aria-hidden="true" />
            ) : null}
            <button
              type="button"
              aria-current={index === at ? "step" : undefined}
              onClick={() =>
                stop.element.scrollIntoView({
                  behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth",
                })
              }
              className={`relative flex w-full items-center gap-3 py-1.5 text-left text-sm hover:text-ink ${index === at ? "font-medium text-ink" : "text-muted"}`}
            >
              <span
                className={`mx-[3px] h-[18px] w-[18px] shrink-0 rounded-full border-4 bg-surface ${index <= at ? "border-tone" : "border-line"}`}
                aria-hidden="true"
              />
              {stop.name}
            </button>
          </li>
        ))}
        <li
          aria-hidden="true"
          className="absolute -left-0.5 top-0 h-7 w-7 overflow-hidden rounded-md bg-ink shadow-lift transition-transform duration-500 ease-out"
          style={{ transform: `translateY(${top - 14}px)` }}
        >
          <span className="absolute inset-x-1 top-1 h-2.5 rounded-sm bg-surface/75" />
          <span className="absolute inset-x-0 bottom-0 h-2 bg-tone" />
        </li>
      </ol>
    </nav>
  );
}
