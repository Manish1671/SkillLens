import { PROVIDERS } from "@/lib/providers";

/** A small tile in the site's own colour. Initials only: we do not copy anyone's logo. */
export function SiteMark({ provider, className = "h-9 w-9" }: { provider: string; className?: string }) {
  const site = PROVIDERS.find((item) => item.key === provider);
  const dark = provider === "leetcode";
  return (
    <span
      aria-hidden="true"
      className={`grid shrink-0 place-items-center rounded-lg font-display text-[13px] font-black tracking-tight ring-1 ring-inset ring-white/15 ${className}`}
      style={{ background: site?.mark ?? "#24292F", color: dark ? "#1a1a1a" : "#fff" }}
    >
      {site?.initials ?? "?"}
    </span>
  );
}
