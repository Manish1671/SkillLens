import { SiteMark } from "@/components/site-mark";
import { PROVIDERS } from "@/lib/providers";

const TRACK = ["--aptitude", "--ink", "--dsa", "--interview", "--projects", "--profile"];

/** Six sites on the left, one page on the right, and your results travelling between them. */
export function SitesFlow() {
  return (
    <div className="grid grid-cols-[minmax(0,1fr)_4rem_6.5rem] items-center sm:grid-cols-[minmax(0,1fr)_minmax(6rem,13rem)_11rem]">
      <ul className="space-y-3">
        {PROVIDERS.map((site) => (
          <li key={site.key} className="card flex h-16 items-center gap-3 px-3 sm:px-4">
            <SiteMark provider={site.key} />
            <span className="min-w-0">
              <span className="block truncate font-medium">{site.name}</span>
              <span className="hidden truncate text-sm text-muted sm:block">{site.gives}</span>
            </span>
          </li>
        ))}
      </ul>
      {/* Rows are 64px tall and 12px apart. */}
      <svg viewBox="0 0 200 444" preserveAspectRatio="none" className="h-[444px] w-full" fill="none" aria-hidden="true">
        {PROVIDERS.map((site, index) => {
          const y = 32 + index * 76;
          const end = 222 + (index - 2.5) * 13;
          const line = `M0 ${y}C110 ${y} 90 ${end} 200 ${end}`;
          return (
            <g key={site.key} style={{ stroke: `rgb(var(${TRACK[index]}))` }}>
              <path d={line} strokeWidth={5} opacity={0.22} vectorEffect="non-scaling-stroke" />
              <path
                d={line}
                strokeWidth={5}
                strokeLinecap="round"
                vectorEffect="non-scaling-stroke"
                pathLength={100}
                strokeDasharray="14 86"
                className="travel"
                style={{ animationDelay: `${-index * 0.62}s` }}
              />
            </g>
          );
        })}
      </svg>
      <div className="grid aspect-square place-items-center rounded-3xl bg-ink text-center text-ink-on shadow-lift">
        <span>
          <span className="block font-display text-4xl font-black leading-none sm:text-6xl">1</span>
          <span className="mt-1 block px-2 text-sm font-medium">page to check</span>
        </span>
      </div>
    </div>
  );
}
