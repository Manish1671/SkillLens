import { ArrowRight } from "lucide-react";
import { cookies } from "next/headers";
import Link from "next/link";
import { redirect } from "next/navigation";

import { Board } from "@/components/landing/board";
import { SitesFlow } from "@/components/landing/sites-flow";
import { Story } from "@/components/landing/story";
import { Targets } from "@/components/landing/targets";
import { Reveal } from "@/components/motion";
import { TrackLines } from "@/components/track-lines";

export default async function LandingPage() {
  const session = await cookies();
  if (session.has("skilllens_refresh_token")) redirect("/dashboard");

  return (
    <>
      <main>
        <Story />

        <div className="mx-auto max-w-[80rem] space-y-28 px-4 py-24 sm:px-8 lg:space-y-40 lg:py-36">
          <section className="grid items-center gap-10 lg:grid-cols-[0.8fr_1.2fr] lg:gap-16">
            <Reveal>
              <h2 className="text-4xl leading-[1.02] sm:text-6xl">Stop checking six tabs</h2>
              <p className="mt-4 max-w-md text-lg text-muted">
                Add your usernames once. What you already solved becomes your first estimate, topic by
                topic, and stays up to date. No passwords.
              </p>
            </Reveal>
            <Reveal delay={0.1}>
              <SitesFlow />
            </Reveal>
          </section>

          <section>
            <Reveal className="mb-9 flex flex-wrap items-end justify-between gap-6">
              <h2 className="max-w-2xl text-4xl leading-[1.02] sm:text-6xl">Know what to do each morning</h2>
              <p className="max-w-sm text-lg text-muted">
                Give a date and the hours you have. The plan starts with what costs you the most points,
                and changes as your scores do.
              </p>
            </Reveal>
            <Reveal>
              <Board />
            </Reveal>
          </section>

          <section className="grid gap-10 lg:grid-cols-[0.8fr_1.2fr] lg:gap-16">
            <Reveal>
              <h2 className="text-4xl leading-[1.02] sm:text-6xl">Different companies, different bars</h2>
              <p className="mt-4 max-w-md text-lg text-muted">
                Your score is weighted for the kind of company you pick. These are our own models, not
                any company&apos;s official criteria.
              </p>
            </Reveal>
            <Reveal delay={0.1}>
              <Targets />
            </Reveal>
          </section>
        </div>

        <section className="night relative overflow-hidden !rounded-none px-4 py-28 text-center sm:px-8 sm:py-40">
          <TrackLines className="text-[rgb(var(--dsa))] !opacity-30" />
          <Reveal className="relative">
            <h2 className="mx-auto max-w-3xl text-5xl leading-[0.98] sm:text-7xl">See your city in two minutes</h2>
            <Link href="/register" className="btn group mt-9 min-h-14 bg-white px-8 text-lg text-[#11131a] hover:bg-white/85">
              Create a free account
              <ArrowRight className="transition-transform duration-300 group-hover:translate-x-1" />
            </Link>
          </Reveal>
        </section>
      </main>
      <footer className="night !rounded-none border-t border-line px-4 py-6 text-center text-sm text-muted sm:px-8">
        Scores guide your preparation. They do not predict whether you will be hired.
      </footer>
    </>
  );
}
