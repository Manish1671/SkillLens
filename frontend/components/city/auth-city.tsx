"use client";

import { useRef } from "react";

import { useCity } from "@/components/city/use-city";
import { EXAMPLE, EXAMPLE_SCORE } from "@/lib/city/example";
import { overview } from "@/lib/city/shots";

/** The example city beside the sign-in form. */
export function AuthCity() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const placed = useRef(false);
  const { status } = useCity(canvas, {
    lines: EXAMPLE,
    score: EXAMPLE_SCORE,
    onResize: (city, width, height) => {
      city.look({ ...overview(width / height), distance: 78, pitch: 0.5, yaw: -0.75, shiftY: 0.16 }, !placed.current);
      placed.current = true;
    },
  });
  return (
    <canvas
      ref={canvas}
      aria-hidden="true"
      className={`absolute inset-0 h-full w-full transition-opacity duration-1000 ${status === "ready" ? "opacity-100" : "opacity-0"}`}
    />
  );
}
