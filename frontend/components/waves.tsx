"use client";

import { useEffect, useRef } from "react";

const BARS = 48;

/** Your voice while you speak, straight from the microphone. */
export function Waves({ stream }: { stream: MediaStream }) {
  const bars = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (typeof AudioContext === "undefined") return;
    const context = new AudioContext();
    const analyser = context.createAnalyser();
    analyser.fftSize = 256;
    analyser.smoothingTimeConstant = 0.75;
    context.createMediaStreamSource(stream).connect(analyser);
    const levels = new Uint8Array(analyser.frequencyBinCount);
    let frame = requestAnimationFrame(function draw() {
      analyser.getByteFrequencyData(levels);
      // Quiet in the middle of the row would look odd, so low tones sit there and spread outwards.
      [...(bars.current?.children ?? [])].forEach((bar, index) => {
        const level = levels[2 + Math.abs(index - BARS / 2)] / 255;
        (bar as HTMLElement).style.transform = `scaleY(${0.06 + level * 0.94})`;
      });
      frame = requestAnimationFrame(draw);
    });
    return () => {
      cancelAnimationFrame(frame);
      void context.close();
    };
  }, [stream]);
  return (
    <div ref={bars} data-area="interview" className="mt-4 flex h-20 items-center gap-1" aria-hidden="true">
      {Array.from({ length: BARS }, (_, index) => (
        <span key={index} className="h-full flex-1 rounded-full bg-tone" style={{ transform: "scaleY(0.06)" }} />
      ))}
    </div>
  );
}
