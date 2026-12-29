"use client";

import { useEffect, useRef, useState, type RefObject } from "react";

import type { CityScene, Hit } from "@/lib/city/scene";
import type { AreaLine } from "@/lib/types";

export type CityStatus = "loading" | "ready" | "failed";

/**
 * Runs the 3D city inside `canvas`. The 3D code loads on its own after the page, stops whenever
 * the canvas is off screen, and reports "failed" on devices without WebGL.
 */
export function useCity(
  canvas: RefObject<HTMLCanvasElement | null>,
  {
    lines,
    score,
    enabled = true,
    onReady,
    onResize,
    onFrame,
  }: {
    lines: AreaLine[];
    score: number | null;
    enabled?: boolean;
    onReady?: (scene: CityScene) => void;
    onResize?: (scene: CityScene, width: number, height: number) => void;
    onFrame?: (scene: CityScene) => void;
  },
) {
  const scene = useRef<CityScene | null>(null);
  const [status, setStatus] = useState<CityStatus>("loading");
  const grown = useRef(false);
  const handlers = useRef({ onReady, onResize, onFrame });
  handlers.current = { onReady, onResize, onFrame };
  const shape = JSON.stringify([lines.map((line) => [line.key, line.score, line.stations.map((s) => [s.key, s.state, s.score])]), score]);
  const data = useRef({ lines, score });
  data.current = { lines, score };

  useEffect(() => {
    const element = canvas.current;
    if (!enabled || !element) return;
    if (typeof IntersectionObserver === "undefined" || !window.WebGLRenderingContext) {
      setStatus("failed");
      return;
    }
    let live = true;
    let clean = () => {};
    void import("@/lib/city/scene")
      .then(({ CityScene }) => {
        if (!live) return;
        const root = document.documentElement;
        const city = new CityScene(element, {
          ...data.current,
          night: root.dataset.theme === "dark",
          still: matchMedia("(prefers-reduced-motion: reduce)").matches,
          grow: !grown.current,
          onFrame: (current) => handlers.current.onFrame?.(current),
        });
        grown.current = true;
        scene.current = city;

        let visible = false;
        const run = () => (visible && !document.hidden ? city.start() : city.stop());
        const size = new ResizeObserver(([entry]) => {
          const { width, height } = entry.contentRect;
          if (!width || !height) return;
          handlers.current.onResize?.(city, width, height);
          city.resize(width, height);
        });
        const seen = new IntersectionObserver(([entry]) => {
          visible = entry.isIntersecting;
          run();
        });
        const theme = new MutationObserver(() => city.setNight(root.dataset.theme === "dark"));
        const lost = (event: Event) => {
          event.preventDefault();
          setStatus("failed");
        };
        size.observe(element);
        seen.observe(element);
        theme.observe(root, { attributeFilter: ["data-theme"] });
        document.addEventListener("visibilitychange", run);
        element.addEventListener("webglcontextlost", lost);
        clean = () => {
          size.disconnect();
          seen.disconnect();
          theme.disconnect();
          document.removeEventListener("visibilitychange", run);
          element.removeEventListener("webglcontextlost", lost);
          city.dispose();
          scene.current = null;
        };
        handlers.current.onReady?.(city);
        setStatus("ready");
      })
      .catch(() => live && setStatus("failed"));
    return () => {
      live = false;
      clean();
    };
  }, [canvas, enabled, shape]);

  return { scene, status };
}

export type { CityScene, Hit };
