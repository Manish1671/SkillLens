"use client";

import { animate, motion, useReducedMotion } from "motion/react";
import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";

const useBrowserLayoutEffect = typeof window === "undefined" ? useEffect : useLayoutEffect;

/** A number that counts up the first time it is seen, and rolls to a new value after that. */
export function Count({ value, className, locale }: { value: number; className?: string; locale?: boolean }) {
  const ref = useRef<HTMLSpanElement>(null);
  const shown = useRef(0);
  const still = useReducedMotion();
  const text = (number: number) => (locale ? Math.round(number).toLocaleString("en-IN") : String(Math.round(number)));

  useBrowserLayoutEffect(() => {
    const element = ref.current;
    if (!element || still || typeof IntersectionObserver === "undefined") return;
    element.textContent = text(shown.current);
    let controls: { stop: () => void } | undefined;
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      observer.disconnect();
      controls = animate(shown.current, value, {
        duration: 1.1,
        ease: [0.16, 1, 0.3, 1],
        onUpdate: (now) => {
          shown.current = now;
          element.textContent = text(now);
        },
      });
    });
    observer.observe(element);
    return () => {
      observer.disconnect();
      controls?.stop();
    };
  }, [value, still]);

  return (
    <span className={className}>
      <span className="sr-only">{text(value)}</span>
      <span ref={ref} aria-hidden="true" className="tabular-nums">
        {text(value)}
      </span>
    </span>
  );
}

/** Content that slides up into place when it scrolls into view. */
export function Reveal({
  children,
  delay = 0,
  className,
}: {
  children: ReactNode;
  delay?: number;
  className?: string;
}) {
  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y: 26 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "0px 0px -60px 0px" }}
      transition={{ duration: 0.65, delay, ease: [0.16, 1, 0.3, 1] }}
    >
      {children}
    </motion.div>
  );
}

const LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const DIGITS = "0123456789";

function Leaf({ char, order }: { char: string; order: number }) {
  const still = useReducedMotion();
  const [state, setState] = useState({ now: char, before: char, step: 0 });

  useEffect(() => {
    if (still) {
      setState({ now: char, before: char, step: 0 });
      return;
    }
    const pool = /\d/.test(char) ? DIGITS : LETTERS;
    const turns = char === " " ? 1 : 3 + (order % 5);
    let done = 0;
    let timer: ReturnType<typeof setTimeout>;
    const flip = () => {
      done += 1;
      const next = done >= turns ? char : pool[(char.charCodeAt(0) * 7 + done * 5 + order) % pool.length];
      setState((old) => ({ now: next, before: old.now, step: old.step + 1 }));
      if (done < turns) timer = setTimeout(flip, 85);
    };
    timer = setTimeout(flip, 60 + order * 45);
    return () => clearTimeout(timer);
  }, [char, order, still]);

  return (
    <span className="flap">
      <span className="flap-now">{state.now}</span>
      {state.step ? (
        <span key={state.step} className="flap-leaf">
          <span>{state.before}</span>
        </span>
      ) : null}
    </span>
  );
}

/** Split-flap letters, as on a station's departure board. */
export function Flaps({ text, className = "", start = 0 }: { text: string; className?: string; start?: number }) {
  return (
    <span className={`inline-flex gap-[0.08em] ${className}`}>
      <span className="sr-only">{text}</span>
      <span aria-hidden="true" className="contents">
        {[...text].map((char, index) => (
          <Leaf key={index} char={char} order={start + index} />
        ))}
      </span>
    </span>
  );
}

const LINE_COLOURS = ["--dsa", "--core_cs", "--aptitude", "--projects", "--interview", "--profile"];

/** A short burst of the six line colours from a point on the screen. */
export function celebrate(from: Element | null) {
  if (!from || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const box = from.getBoundingClientRect();
  const canvas = document.createElement("canvas");
  const context = canvas.getContext("2d");
  if (!context) return;
  const ratio = Math.min(devicePixelRatio, 2);
  canvas.width = innerWidth * ratio;
  canvas.height = innerHeight * ratio;
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.cssText = "position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:90";
  document.body.append(canvas);
  context.scale(ratio, ratio);
  const css = getComputedStyle(document.documentElement);
  const colours = LINE_COLOURS.map((name) => `rgb(${css.getPropertyValue(name).trim().split(/\s+/).join(",")})`);
  const bits = Array.from({ length: 46 }, (_, index) => {
    const angle = -Math.PI / 2 + (Math.random() - 0.5) * 2.6;
    const speed = 190 + Math.random() * 330;
    return {
      x: box.left + box.width / 2,
      y: box.top + box.height / 2,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      turn: Math.random() * 6,
      spin: (Math.random() - 0.5) * 14,
      size: 4 + Math.random() * 5,
      colour: colours[index % colours.length],
      round: index % 3 === 0,
    };
  });
  let last = performance.now();
  const begun = last;
  const draw = (now: number) => {
    const delta = Math.min((now - last) / 1000, 0.04);
    const age = (now - begun) / 1100;
    last = now;
    context.clearRect(0, 0, innerWidth, innerHeight);
    if (age >= 1) {
      canvas.remove();
      return;
    }
    context.globalAlpha = age > 0.6 ? 1 - (age - 0.6) / 0.4 : 1;
    for (const bit of bits) {
      bit.vy += 900 * delta;
      bit.vx *= 0.985;
      bit.x += bit.vx * delta;
      bit.y += bit.vy * delta;
      bit.turn += bit.spin * delta;
      context.save();
      context.translate(bit.x, bit.y);
      context.rotate(bit.turn);
      context.fillStyle = bit.colour;
      context.beginPath();
      if (bit.round) context.arc(0, 0, bit.size / 2, 0, 7);
      else context.roundRect(-bit.size, -bit.size / 4, bit.size * 2, bit.size / 2, bit.size / 4);
      context.fill();
      context.restore();
    }
    requestAnimationFrame(draw);
  };
  requestAnimationFrame(draw);
}
