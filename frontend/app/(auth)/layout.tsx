import Link from "next/link";

import { Logo } from "@/components/brand";
import { AuthCity } from "@/components/city/auth-city";
import { TitleSkyline, TitleTrain } from "@/components/title-scene";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="grid min-h-dvh md:grid-cols-[1fr_1.1fr] xl:grid-cols-[1fr_1.5fr]">
      <div className="relative flex flex-col px-5 py-6 sm:px-10">
        <div className="absolute inset-x-0 bottom-0 h-44 bg-gradient-to-b from-transparent to-[rgb(var(--sky-top))] md:hidden">
          <TitleSkyline />
          <TitleTrain />
        </div>
        <header className="relative">
          <Link href="/" className="inline-block">
            <Logo />
          </Link>
        </header>
        <main className="page-in relative m-auto w-full max-w-sm pb-40 pt-10 md:pb-10">{children}</main>
      </div>
      <aside aria-label="About SkillLens" className="sky relative hidden overflow-hidden md:block">
        <AuthCity />
        <p className="relative max-w-2xl p-8 font-display text-4xl font-black leading-[1.02] tracking-tight lg:p-12 lg:text-5xl xl:text-6xl">
          Six lines, one tower. Keep building.
        </p>
      </aside>
    </div>
  );
}
