"use client";

import {
  Building2,
  CalendarDays,
  CalendarRange,
  ChartNoAxesColumn,
  Code2,
  FileText,
  FolderGit2,
  GraduationCap,
  House,
  Kanban,
  ListChecks,
  Menu,
  MessagesSquare,
  Moon,
  RefreshCcw,
  Search,
  Settings,
  Sun,
  Target,
  Timer,
  Users,
  X,
  type LucideIcon,
} from "lucide-react";
import { MotionConfig, motion } from "motion/react";
import dynamic from "next/dynamic";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { Toaster } from "sonner";

import { Logo } from "@/components/brand";
import { loginHref } from "@/lib/safe-next";
import type { User } from "@/lib/types";
import { useData } from "@/lib/use-data";

const CommandMenu = dynamic(() => import("@/components/command"), { ssr: false });

export type NavItem = { href: string; label: string; icon: LucideIcon; words?: string };

export const NAV: { heading: string; items: NavItem[] }[] = [
  {
    heading: "Overview",
    items: [
      { href: "/dashboard", label: "Dashboard", icon: House, words: "home score map" },
      { href: "/analysis", label: "Gap analysis", icon: Target, words: "weak lack missing" },
      { href: "/plan", label: "Study plan", icon: CalendarRange, words: "schedule today tasks" },
    ],
  },
  {
    heading: "Practise",
    items: [
      { href: "/practice", label: "Practice", icon: Code2, words: "coding sql quiz problems" },
      { href: "/sheet", label: "Problem sheet", icon: ListChecks, words: "leetcode list" },
      { href: "/skills", label: "Learn", icon: GraduationCap, words: "skills lessons notes" },
      { href: "/mocks", label: "Mock tests", icon: Timer, words: "assessment exam timed" },
      { href: "/revision", label: "Revision", icon: RefreshCcw, words: "review spaced" },
    ],
  },
  {
    heading: "Get hired",
    items: [
      { href: "/companies", label: "Companies", icon: Building2, words: "tcs amazon google" },
      { href: "/interview", label: "Interview", icon: MessagesSquare, words: "hr questions" },
      { href: "/projects", label: "Projects", icon: FolderGit2, words: "github portfolio" },
      { href: "/resume", label: "Resume", icon: FileText, words: "cv ats checker" },
      { href: "/applications", label: "Applications", icon: Kanban, words: "jobs tracker" },
    ],
  },
  {
    heading: "Track",
    items: [
      {
        href: "/profiles",
        label: "Coding profiles",
        icon: ChartNoAxesColumn,
        words: "leetcode codeforces github rating connect",
      },
      { href: "/contests", label: "Contests", icon: CalendarDays, words: "calendar" },
      { href: "/batch", label: "Batches", icon: Users, words: "college class placement officer students" },
    ],
  },
];

const ALL = NAV.flatMap((group) => group.items);
const TABS = ["/dashboard", "/plan", "/practice", "/mocks"];

export function toggleTheme(from?: Element | null) {
  const root = document.documentElement;
  const next = root.dataset.theme === "dark" ? "light" : "dark";
  const apply = () => {
    root.dataset.theme = next;
    try {
      localStorage.setItem("theme", next);
    } catch {
      // The choice still applies until the page is closed.
    }
  };
  // The new theme spreads out from the button, where the browser can do that.
  if (!document.startViewTransition || matchMedia("(prefers-reduced-motion: reduce)").matches) {
    apply();
    return;
  }
  const box = from?.getBoundingClientRect();
  const x = box ? box.left + box.width / 2 : innerWidth / 2;
  const y = box ? box.top + box.height / 2 : innerHeight / 2;
  root.style.setProperty("--from-x", `${x}px`);
  root.style.setProperty("--from-y", `${y}px`);
  root.style.setProperty("--spread", `${Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y))}px`);
  root.classList.add("theme-change");
  void document.startViewTransition(apply).finished.finally(() => root.classList.remove("theme-change"));
}

export function ThemeToggle({ className = "btn btn-quiet px-2.5" }: { className?: string }) {
  return (
    <button
      type="button"
      onClick={(event) => toggleTheme(event.currentTarget)}
      className={`group ${className}`}
      aria-label="Switch between light and dark"
    >
      <Sun className="col-start-1 row-start-1 hidden h-4 w-4 transition-transform duration-500 group-hover:rotate-90 dark-only" />
      <Moon className="light-only col-start-1 row-start-1 h-4 w-4 transition-transform duration-500 group-hover:-rotate-12" />
    </button>
  );
}

function NavLink({ item, active, board }: { item: NavItem; active: boolean; board?: boolean }) {
  const Icon = item.icon;
  const colours = board
    ? active
      ? "text-white"
      : "text-board-text hover:text-white"
    : active
      ? "bg-sunken text-ink"
      : "text-muted hover:text-ink";
  return (
    <Link
      href={item.href}
      aria-current={active ? "page" : undefined}
      title={board ? item.label : undefined}
      className={`group relative flex min-h-9 items-center gap-3 rounded-lg px-3 text-sm font-medium transition-colors ${colours} ${board ? "md:max-lg:justify-center" : ""}`}
    >
      {active && board ? (
        <motion.span
          layoutId="nav-stop"
          transition={{ type: "spring", stiffness: 420, damping: 34 }}
          className="absolute inset-0 rounded-lg bg-board-raised"
        >
          {/* The train: it runs along the edge to whichever page you open. */}
          <span className="line-train absolute -left-3 bottom-1.5 top-1.5 w-1 rounded-r-full" />
        </motion.span>
      ) : null}
      <Icon
        className="relative h-[18px] w-[18px] shrink-0 transition-transform duration-300 group-hover:scale-110"
        aria-hidden="true"
      />
      <span className={`relative ${board ? "transition-transform duration-300 group-hover:translate-x-0.5 md:max-lg:sr-only" : ""}`}>
        {item.label}
      </span>
    </Link>
  );
}

export function Shell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const { data: user } = useData<User>("/auth/me", { optional: true });
  const [open, setOpen] = useState(false);
  const [searching, setSearching] = useState(false);
  const isActive = (href: string) => pathname === href || pathname.startsWith(`${href}/`);

  useEffect(() => {
    setOpen(false);
    setSearching(false);
  }, [pathname]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key.toLowerCase() === "k" && (event.metaKey || event.ctrlKey)) {
        event.preventDefault();
        setSearching((value) => !value);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const nav = (board: boolean) =>
    NAV.map((group) => (
      <div key={group.heading} className={board ? "mb-4 md:max-lg:mb-2 md:max-lg:border-b md:max-lg:border-board-raised md:max-lg:pb-2 md:max-lg:last:border-0" : "mb-4"}>
        <p
          className={`px-3 pb-1 text-xs font-medium ${board ? "text-board-text md:max-lg:sr-only" : "text-muted"}`}
        >
          {group.heading}
        </p>
        {group.items.map((item) => (
          <NavLink key={item.href} item={item} active={isActive(item.href)} board={board} />
        ))}
      </div>
    ));

  return (
    <MotionConfig reducedMotion="user">
      <div className="min-h-dvh md:pl-[4.5rem] lg:pl-60">
        <a
          href="#main"
          className="btn btn-primary fixed left-3 top-3 z-50 -translate-y-20 focus:translate-y-0"
        >
          Skip to content
        </a>

        <aside aria-label="Sidebar" className="fixed inset-y-0 left-0 hidden w-[4.5rem] flex-col border-r border-board-raised bg-board text-white md:flex lg:w-60">
          <Link href="/dashboard" className="px-5 pb-4 pt-5 md:max-lg:mx-auto">
            <Logo compact />
          </Link>
          <button
            type="button"
            onClick={() => setSearching(true)}
            className="mx-3 mb-4 flex min-h-9 items-center gap-3 rounded-lg border border-board-raised px-3 text-sm text-board-text transition-colors hover:border-board-text hover:text-white md:max-lg:justify-center"
          >
            <Search className="h-4 w-4" aria-hidden="true" />
            <span className="md:max-lg:sr-only">Search</span>
            <kbd className="ml-auto font-mono text-xs md:max-lg:hidden">Ctrl K</kbd>
          </button>
          <nav aria-label="Main" className="flex-1 overflow-y-auto px-3 [color-scheme:dark] [scrollbar-width:thin]">
            {nav(true)}
          </nav>
          <div className="flex items-center gap-1 border-t border-board-raised p-3 md:max-lg:flex-col">
            {user ? (
              <Link
                href="/settings"
                className="flex min-w-0 flex-1 items-center gap-3 rounded-lg px-2 py-1.5 text-sm font-medium hover:bg-board-raised"
              >
                <span
                  aria-hidden="true"
                  className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-white font-display text-sm font-extrabold uppercase text-[#141518]"
                >
                  {user.display_name.slice(0, 1)}
                </span>
                <span className="truncate md:max-lg:sr-only">{user.display_name}</span>
                <Settings className="ml-auto h-4 w-4 shrink-0 text-board-text md:max-lg:hidden" aria-label="Settings" />
              </Link>
            ) : (
              <Link
                href={loginHref(pathname)}
                className="btn min-h-9 flex-1 bg-white text-[#141518] hover:bg-white/85"
              >
                Sign in
              </Link>
            )}
            <ThemeToggle className="grid h-9 w-9 shrink-0 place-items-center rounded-lg text-board-text hover:bg-board-raised hover:text-white" />
          </div>
        </aside>

        <header className="sticky top-0 z-30 flex items-center justify-between bg-board px-4 py-2 text-white md:hidden">
          <Link href="/dashboard">
            <Logo />
          </Link>
          <button
            type="button"
            aria-label="Search"
            onClick={() => setSearching(true)}
            className="grid h-10 w-10 place-items-center rounded-lg text-board-text"
          >
            <Search className="h-5 w-5" />
          </button>
        </header>

        <main
          id="main"
          className="mx-auto max-w-[80rem] px-4 pb-28 pt-6 sm:px-6 md:pb-20 lg:px-8 lg:pt-8"
        >
          {children}
        </main>

        {open ? (
          <div className="fixed inset-0 z-40 md:hidden">
            <button
              type="button"
              className="absolute inset-0 bg-black/50"
              aria-label="Close menu"
              onClick={() => setOpen(false)}
            />
            <nav
              aria-label="All pages"
              className="absolute inset-x-0 bottom-0 max-h-[85dvh] animate-rise overflow-y-auto rounded-t-2xl border-t border-line bg-surface p-4 pb-24"
            >
              <div className="grid grid-cols-2 gap-x-2">{nav(false)}</div>
              <div className="flex items-center gap-2 border-t border-line pt-4">
                <Link
                  href={user ? "/settings" : loginHref(pathname)}
                  className="btn btn-secondary flex-1"
                >
                  {user ? "Settings" : "Sign in"}
                </Link>
                <ThemeToggle className="btn btn-secondary px-3" />
              </div>
            </nav>
          </div>
        ) : null}

        <nav
          aria-label="Quick"
          className="fixed inset-x-0 bottom-0 z-50 grid grid-cols-5 border-t border-line bg-surface pb-[env(safe-area-inset-bottom)] md:hidden"
        >
          {ALL.filter((item) => TABS.includes(item.href)).map((item) => {
            const Icon = item.icon;
            const active = isActive(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={active ? "page" : undefined}
                className={`relative flex min-h-14 flex-col items-center justify-center gap-1 text-[11px] font-medium ${active ? "text-ink" : "text-muted"}`}
              >
                {active ? (
                  <motion.span
                    layoutId="tab-stop"
                    transition={{ type: "spring", stiffness: 420, damping: 34 }}
                    className="line-train-wide absolute top-0 h-1 w-10 rounded-b-full"
                  />
                ) : null}
                <Icon className="h-5 w-5" strokeWidth={active ? 2.5 : 2} aria-hidden="true" />
                {item.label}
              </Link>
            );
          })}
          <button
            type="button"
            aria-expanded={open}
            onClick={() => setOpen((value) => !value)}
            className="flex min-h-14 flex-col items-center justify-center gap-1 text-[11px] font-medium text-muted"
          >
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            More
          </button>
        </nav>

        {searching ? <CommandMenu onClose={() => setSearching(false)} /> : null}
        <Toaster
          position="bottom-center"
          offset={24}
          mobileOffset={76}
          toastOptions={{
            classNames: {
              toast: "!rounded-lg !border-0 !bg-ink !text-ink-on !font-sans",
              description: "!text-ink-on/70",
            },
          }}
        />
      </div>
    </MotionConfig>
  );
}
