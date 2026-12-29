/** Transit tracks as background art, in the current text colour. */
export function TrackLines({ className = "" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 400 200"
      preserveAspectRatio="xMaxYMid slice"
      fill="none"
      stroke="currentColor"
      strokeWidth={14}
      strokeLinejoin="round"
      aria-hidden="true"
      className={`pointer-events-none absolute inset-0 h-full w-full opacity-[0.12] ${className}`}
    >
      <path d="M150 230l90-90h60l80-80h60" pathLength={1} className="animate-draw" strokeDasharray="1 2" />
      <path d="M210 260l80-80h50l80-80" pathLength={1} className="animate-draw" strokeDasharray="1 2" />
      <circle cx="300" cy="140" r="22" strokeWidth={12} />
    </svg>
  );
}
