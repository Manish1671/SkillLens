import type { CSSProperties, ReactNode } from "react";

/*
 * One landmark per page, so each has a face of its own in the same city.
 * Drawn from the ground up: x = 0 is the middle, y = 0 the street, and up is negative.
 */

const AREA_ORDER = ["dsa", "core_cs", "aptitude", "projects", "interview", "profile"];

function Windows({ x, y, columns, rows, gap = 9 }: { x: number; y: number; columns: number; rows: number; gap?: number }) {
  const cells = Array.from({ length: columns * rows }, (_, index) => [index % columns, Math.floor(index / columns)]);
  return (
    <path
      className="lm-glass"
      d={cells.map(([column, row]) => `M${x + column * gap} ${y + row * 11}h4.5v6h-4.5z`).join("")}
    />
  );
}

/** Practice: a building site. The crane keeps adding floors. */
const crane = (
  <>
    <rect className="lm-wall" x={-52} y={-44} width={44} height={44} rx={2} />
    <Windows x={-46} y={-37} columns={4} rows={3} />
    <path className="lm-line" strokeWidth={2} d="M-52-44v-12M-41-44v-12M-30-44v-12M-19-44v-12M-8-44v-12M-52-50h44" />
    <path className="lm-line" strokeWidth={2.4} d="M22 0v-118M32 0v-118M22 0l10-14l-10-14l10-14l-10-14l10-14l-10-14l10-14l-10-14" />
    <g className="lm-sway">
      <path className="lm-line" strokeWidth={2.4} d="M-54-118h104M-54-118l81-18l23 18M27-136v18" />
      <rect className="lm-dark" x={42} y={-119} width={14} height={13} rx={1.5} />
      <g className="lm-hoist">
        <path className="lm-line" strokeWidth={1.4} d="M-34-118v36" />
        <rect data-area="dsa" className="fill-tone" x={-45} y={-82} width={22} height={11} rx={1.5} />
      </g>
    </g>
    <rect data-area="aptitude" className="fill-tone" x={20} y={-112} width={14} height={13} rx={2} />
  </>
);

/** Problem sheet: a tower of rooms. One lights up after another, like the ticks on the sheet. */
const ticks = (
  <>
    <rect className="lm-wall" x={-40} y={-126} width={80} height={126} rx={3} />
    {Array.from({ length: 20 }, (_, index) => {
      const x = -32 + (index % 4) * 17;
      const y = -30 - Math.floor(index / 4) * 21;
      return (
        <g key={index} data-area="dsa">
          <rect className="lm-shade" x={x} y={y} width={13} height={14} rx={2} opacity={0.5} />
          <g className="lm-light" style={{ animationDelay: `${index * 0.4}s` }}>
            <rect className="fill-tone" x={x} y={y} width={13} height={14} rx={2} />
            <path d={`M${x + 3.5} ${y + 7}l2.5 2.8l4-5`} stroke="#fff" strokeWidth={1.8} fill="none" />
          </g>
        </g>
      );
    })}
  </>
);

/** Learn: the public library. */
const library = (
  <>
    <path className="lm-shade" d="M-58-72h116v-7h-116z" />
    <path className="lm-wall" d="M0-112l60 34h-120z" />
    <rect className="lm-wall" x={-54} y={-72} width={108} height={60} />
    {[-48, -26, -4, 18, 40].map((x) => (
      <path key={x} className="lm-shade" d={`M${x}-72h8v56h-8z`} />
    ))}
    <rect className="lm-dark" x={-10} y={-44} width={20} height={32} rx={10} />
    <path className="lm-wall" d="M-60-12h120v6h-120z" />
    <path className="lm-shade" d="M-66-6h132v6h-132z" />
    <g data-area="dsa" className="lm-book">
      <path className="fill-tone" d="M0-84c-6-5-13-6-19-4v-17c6-2 13-1 19 4c6-5 13-6 19-4v17c-6-2-13-1-19 4z" />
      <path d="M0-101v17" stroke="#fff" strokeWidth={1.6} />
    </g>
  </>
);

/** Mock tests: the station clock, which does not wait. */
const clock = (
  <>
    <rect className="lm-wall" x={-20} y={-88} width={40} height={88} />
    <path className="lm-shade" d="M8-88h12v88h-12z" opacity={0.6} />
    <Windows x={-13} y={-50} columns={2} rows={3} gap={11} />
    <rect className="lm-dark" x={-8} y={-15} width={16} height={15} rx={8} />
    <path className="lm-wall" d="M-26-130h52v44h-52z" />
    <path data-area="core_cs" className="fill-tone" d="M-30-130l30-22l30 22z" />
    <circle className="lm-dark" cx={0} cy={-108} r={18.5} />
    <circle fill="#fff" cx={0} cy={-108} r={15.5} />
    <path className="lm-turn" style={{ transformOrigin: "0 -108px", animationDuration: "90s" }} d="M0-108v-7.5" stroke="#15171c" strokeWidth={3} strokeLinecap="round" />
    <g data-area="core_cs">
      <path className="lm-turn stroke-tone" style={{ transformOrigin: "0 -108px", animationDuration: "8s" }} d="M0-108v-11.5" strokeWidth={2} strokeLinecap="round" />
    </g>
    <circle cx={0} cy={-108} r={2} fill="#15171c" />
  </>
);

/** Revision: a big wheel. Everything comes round again. */
const wheel = (
  <>
    <path className="lm-line" strokeWidth={4} d="M-30 0l30-70l30 70" />
    <g className="lm-turn" style={{ transformOrigin: "0 -72px", animationDuration: "40s" }}>
      <circle className="lm-line" strokeWidth={3} cx={0} cy={-72} r={54} />
      <circle className="lm-line" strokeWidth={1.2} cx={0} cy={-72} r={44} />
      {Array.from({ length: 6 }, (_, index) => {
        const angle = (index / 6) * Math.PI * 2;
        const x = Math.round(Math.cos(angle) * 540) / 10;
        const y = Math.round(Math.sin(angle) * 540) / 10 - 72;
        return (
          <g key={index} data-area={AREA_ORDER[index]}>
            <path className="lm-line" strokeWidth={1.6} d={`M0-72L${x} ${y}`} />
            <circle className="fill-tone" cx={x} cy={y} r={8.5} />
            <circle cx={x} cy={y} r={3.2} fill="#fff" opacity={0.85} />
          </g>
        );
      })}
    </g>
    <circle className="lm-dark" cx={0} cy={-72} r={6} />
  </>
);

/** Companies: three head offices. */
const offices = (
  <>
    <rect className="lm-shade" x={-56} y={-82} width={32} height={82} rx={2} />
    <Windows x={-50} y={-74} columns={3} rows={6} />
    <rect className="lm-wall" x={-20} y={-126} width={38} height={126} rx={2} />
    <Windows x={-14} y={-104} columns={3} rows={9} gap={11} />
    <g data-area="dsa"><rect className="fill-tone" x={-20} y={-126} width={38} height={13} rx={2} /></g>
    <path className="lm-line" strokeWidth={2} d="M-1-126v-18" />
    <circle data-area="core_cs" className="lm-beacon fill-tone" cx={-1} cy={-146} r={3} />
    <path className="lm-wall" d="M22-72l34-18v90h-34z" />
    <Windows x={28} y={-62} columns={3} rows={5} />
    <g data-area="projects"><path className="fill-tone" d="M22-72l34-18v9l-34 18z" /></g>
  </>
);

/** Interview: two people talking, one answer at a time. */
const talk = (
  <>
    <g className="lm-say">
      <path data-area="interview" className="fill-tone" d="M-50-128h58a7 7 0 0 1 7 7v22a7 7 0 0 1-7 7h-36l-11 13v-13h-11a7 7 0 0 1-7-7v-22a7 7 0 0 1 7-7z" />
      <path d="M-46-117h48M-46-107h33" stroke="#fff" strokeWidth={3.4} strokeLinecap="round" />
    </g>
    <g className="lm-say" style={{ animationDelay: "-2.5s" }}>
      <path className="lm-wall" d="M8-86h40a6 6 0 0 1 6 6v15a6 6 0 0 1-6 6h-6v11l-10-11h-24a6 6 0 0 1-6-6v-15a6 6 0 0 1 6-6z" />
      <path className="lm-line" strokeWidth={3} strokeLinecap="round" d="M12-77h32M12-68h18" />
    </g>
    <circle className="lm-dark" cx={-36} cy={-50} r={10} />
    <path className="lm-dark" d="M-54 0v-22a18 15 0 0 1 36 0v22z" />
    <circle className="lm-shade" cx={36} cy={-34} r={8.5} />
    <path className="lm-shade" d="M20 0v-11a16 13 0 0 1 32 0v11z" />
    <path className="lm-wall" d="M-16-14h34v4h-34zM-1-10h4v10h-4z" />
  </>
);

/** Projects: a workshop with the gears turning. */
const workshop = (
  <>
    <rect className="lm-shade" x={34} y={-104} width={13} height={104} />
    <g data-area="projects"><path className="fill-tone" d="M34-104h13v9h-13z" /></g>
    {[0, 1, 2].map((puff) => (
      <circle key={puff} className="lm-wall lm-puff" style={{ animationDelay: `${puff * -1.3}s` }} cx={40} cy={-112} r={6} />
    ))}
    <path className="lm-wall" d="M-58 0v-62l26-18v18l26-18v18l26-18v18h34v62z" />
    <path className="lm-dark" d="M26-28h20v28h-20z" />
    <g data-area="projects" className="lm-turn" style={{ transformOrigin: "-22px -31px", animationDuration: "12s" }}>
      <circle className="stroke-tone" fill="none" strokeWidth={8} cx={-22} cy={-31} r={13} />
      <circle className="stroke-tone" fill="none" strokeWidth={6} strokeDasharray="6.5 7.114" cx={-22} cy={-31} r={19.5} />
    </g>
  </>
);

/** Resume: your page on a billboard, with a light running down it. */
const billboard = (
  <>
    <path className="lm-line" strokeWidth={4} d="M-24 0v-30M24 0v-30" />
    <rect className="lm-dark" x={-40} y={-138} width={80} height={110} rx={5} />
    <rect fill="#fff" x={-34} y={-132} width={68} height={98} rx={2} />
    <g data-area="profile">
      <path className="fill-tone" d="M-34-132h68v24h-68z" />
      <circle cx={-20} cy={-120} r={7} fill="#fff" />
      <path d="M-7-123h32M-7-116h20" stroke="#fff" strokeWidth={3} />
      <path d="M-26-98h52M-26-89h42M-26-80h48M-26-66h30M-26-57h52M-26-48h38" stroke="#c3cbd9" strokeWidth={3.2} />
      <rect className="lm-scan fill-tone" x={-34} y={-132} width={68} height={5} opacity={0.55} />
    </g>
  </>
);

/** Applications: a letter box, with one on its way. */
const post = (
  <>
    <g className="lm-post">
      <rect fill="#fff" x={-17} y={-140} width={34} height={23} rx={2} />
      <path d="M-17-138l17 12l17-12" stroke="#9aa6bb" strokeWidth={2} fill="none" />
    </g>
    <g data-area="core_cs">
      <path className="fill-tone" d="M-26 0v-84a26 20 0 0 1 52 0v84z" />
      <path className="lm-dark" d="M-31-6h62v6h-62z" />
      <rect className="lm-dark" x={-16} y={-81} width={32} height={6} rx={3} />
      <rect fill="#fff" x={-13} y={-62} width={26} height={24} rx={2} />
      <path d="M-8-55h16M-8-49h16M-8-43h9" stroke="#9aa6bb" strokeWidth={2} />
    </g>
  </>
);

/** Coding profiles: one bar for each site, all in one place. */
const bars = (
  <>
    {[54, 88, 70, 122, 98, 140].map((height, index) => (
      <g key={height} data-area={AREA_ORDER[index]}>
        <rect className="lm-bar fill-tone" style={{ animationDelay: `${0.25 + index * 0.09}s` }} x={-57 + index * 19.5} y={-height} width={16} height={height} rx={3} />
        <circle cx={-49 + index * 19.5} cy={-height + 9} r={3} fill="#fff" opacity={0.85} />
      </g>
    ))}
  </>
);

/** Contests: the stadium with its lights on. */
const stadium = (
  <>
    <path className="lm-line" strokeWidth={3} d="M-52-30v-84M52-30v-84" />
    <path className="lm-dark" d="M-64-126h24v13h-24zM40-126h24v13h-24z" />
    <path className="lm-glow" d="M-52-113l-10 64h92zM52-113l10 64h-92z" />
    <path className="lm-wall" d="M-66 0v-34q66-30 132 0v34z" />
    <path className="lm-shade" d="M-66-34q66-30 132 0q-66 26-132 0z" />
    <ellipse data-area="projects" className="fill-tone" cx={0} cy={-35} rx={44} ry={8} />
    {[-44, -22, 0, 22, 44].map((x) => (
      <path key={x} className="lm-dark" d={`M${x - 6} 0v-12a6 6 0 0 1 12 0v12z`} />
    ))}
    <path className="lm-line" strokeWidth={2} d="M0-50v-34" />
    <path data-area="core_cs" className="fill-tone lm-flag" d="M0-84h22l-6 7l6 7h-22z" />
  </>
);

/** Batches: the college. */
const college = (
  <>
    <rect className="lm-wall" x={-62} y={-50} width={124} height={50} rx={2} />
    <Windows x={-55} y={-42} columns={4} rows={3} gap={10} />
    <Windows x={20} y={-42} columns={4} rows={3} gap={10} />
    <rect className="lm-shade" x={-18} y={-74} width={36} height={74} />
    <path data-area="dsa" className="fill-tone" d="M-22-74a22 24 0 0 1 44 0z" />
    <path className="lm-line" strokeWidth={2} d="M0-98v-30" />
    <path data-area="aptitude" className="fill-tone lm-flag" d="M0-128h24l-7 7l7 7h-24z" />
    <path className="lm-dark" d="M-8 0v-24a8 8 0 0 1 16 0v24z" />
    <circle cx={0} cy={-52} r={8} fill="#fff" />
    <path d="M0-52v-5M0-52h4" stroke="#15171c" strokeWidth={1.6} />
  </>
);

/** Study plan: the signals ahead, turning green in order. */
const signals = (
  <>
    <path className="lm-line" strokeWidth={5} d="M-54 0v-118h108v118" />
    <path className="lm-line" strokeWidth={2} d="M-54-106h108M-54-118l12 12l12-12l12 12l12-12l12 12l12-12l12 12l12-12l12 12" />
    {[-33, 0, 33].map((x, index) => (
      <g key={x}>
        <rect className="lm-dark" x={x - 11} y={-104} width={22} height={46} rx={7} />
        <circle cx={x} cy={-92} r={6.5} fill="#3a4153" />
        <circle cx={x} cy={-71} r={6.5} fill="#3a4153" />
        <circle className="lm-wait" style={{ animationDelay: `${index * 1.4}s` }} cx={x} cy={-92} r={6.5} fill="#ffb224" />
        <circle className="lm-go" style={{ animationDelay: `${index * 1.4}s` }} cx={x} cy={-71} r={6.5} fill="#22c17f" />
      </g>
    ))}
  </>
);

/** Gap analysis: the observatory, looking for what is missing. */
const observatory = (
  <>
    <rect className="lm-shade" x={-48} y={-22} width={96} height={22} rx={2} />
    <rect className="lm-wall" x={-34} y={-62} width={68} height={62} />
    <Windows x={-25} y={-50} columns={5} rows={2} gap={11} />
    <rect className="lm-dark" x={-7} y={-19} width={14} height={19} rx={2} />
    <g className="lm-look">
      <path className="lm-glow" d="M34-112l54-54l22 26l-68 40z" />
      <path data-area="interview" className="fill-tone" d="M4-92l30-28l12 13l-30 28z" />
    </g>
    <path className="lm-shade" d="M-38-62a38 40 0 0 1 76 0z" />
    <path className="lm-dark" d="M4-62q2-26 14-34l10 9q-9 9-10 25z" />
  </>
);

/** Each drawing with its box: left edge, width and height. */
const LANDMARKS: Record<string, [drawing: ReactNode, left: number, width: number, height: number]> = {
  analysis: [observatory, -48, 140, 140],
  plan: [signals, -54, 108, 118],
  practice: [crane, -54, 112, 136],
  sheet: [ticks, -40, 80, 126],
  skills: [library, -66, 132, 112],
  mocks: [clock, -30, 60, 152],
  revision: [wheel, -74, 148, 141],
  companies: [offices, -56, 112, 149],
  interview: [talk, -57, 110, 128],
  projects: [workshop, -58, 118, 145],
  resume: [billboard, -40, 80, 138],
  applications: [post, -31, 62, 140],
  profiles: [bars, -57, 114, 134],
  contests: [stadium, -66, 132, 126],
  batch: [college, -62, 124, 131],
};

/** Takes its own place in the title's grid, so it never covers the words or the buttons. */
export function Landmark({ page }: { page: string }) {
  const landmark = LANDMARKS[page];
  if (!landmark) return null;
  const [drawing, left, width, height] = landmark;
  return (
    <svg
      viewBox={`${left} ${-height} ${width} ${height}`}
      preserveAspectRatio="xMidYMax meet"
      className="landmark"
      style={{ "--w": width, "--h": height } as CSSProperties}
      fill="none"
      aria-hidden="true"
    >
      <g className="lm-rise">{drawing}</g>
    </svg>
  );
}
