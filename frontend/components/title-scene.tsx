import { seeded } from "@/lib/city/layout";

const WIDTH = 900;
const GROUND = 150;

type Tower = { x: number; width: number; height: number };

function street(seed: number, low: number, high: number): Tower[] {
  const random = seeded(seed);
  const towers: Tower[] = [];
  for (let x = 0; x < WIDTH; ) {
    const width = 26 + Math.round(random() * 30);
    // Taller to the right, so the text on the left keeps a quiet background.
    towers.push({ x, width, height: Math.round((low + random() * (high - low)) * (0.35 + (x / WIDTH) * 0.75)) });
    x += width + (random() < 0.25 ? 10 : 2);
  }
  return towers;
}
const FAR = street(11, 45, 120);
const NEAR = street(29, 25, 84);
const LIT = (() => {
  const random = seeded(5);
  return NEAR.flatMap((tower) => {
    const windows: { x: number; y: number }[] = [];
    for (let x = tower.x + 6; x < tower.x + tower.width - 7; x += 9) {
      for (let y = GROUND - tower.height + 8; y < GROUND - 8; y += 11) {
        if (random() < 0.42) windows.push({ x, y });
      }
    }
    return windows;
  });
})();

const FRAME = {
  viewBox: `0 0 ${WIDTH} 180`,
  preserveAspectRatio: "xMaxYMax slice",
  className: "title-frame absolute bottom-0 right-0 h-full w-full",
};

/** The city seen from the side. Goes behind the words. */
export function TitleSkyline() {
  return (
    <div className="title-scene pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
      <svg {...FRAME}>
        <g className="title-far">
          {FAR.map((tower) => (
            <rect key={tower.x} x={tower.x} y={GROUND - tower.height} width={tower.width} height={tower.height + 30} rx={2} />
          ))}
        </g>
        <g className="title-near">
          {NEAR.map((tower) => (
            <rect key={tower.x} x={tower.x} y={GROUND - tower.height} width={tower.width} height={tower.height + 30} rx={2} />
          ))}
        </g>
        <path d={LIT.map(({ x, y }) => `M${x} ${y}h4v5h-4z`).join("")} className="title-windows" />
      </svg>
    </div>
  );
}

/** The track along the bottom, with a train crossing in front of the landmark. */
export function TitleTrain({ area = "all" }: { area?: string }) {
  const cars = area === "all" ? ["dsa", "aptitude", "core_cs"] : [area, area, area];
  return (
    <div className="title-rail pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
      <svg {...FRAME}>
        <rect x={0} y={156} width={WIDTH} height={5} data-area={area === "all" ? undefined : area} className="title-track-line" />
        <g className="title-train">
          {cars.map((car, index) => (
            <g key={index} data-area={car} transform={`translate(${index * 47} 0)`}>
              <rect x={0} y={141} width={44} height={15} rx={4} className="fill-ink" />
              <rect x={0} y={150} width={44} height={3.5} className="fill-tone" />
              <path d="M6 144.5h7v4h-7zM18 144.5h7v4h-7zM30 144.5h7v4h-7z" className="fill-surface" opacity={0.75} />
            </g>
          ))}
        </g>
      </svg>
    </div>
  );
}
