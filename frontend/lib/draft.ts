/** Unfinished work on a problem, kept in this browser until it is submitted. */
import type { Language } from "@/lib/runner";

export type Draft = {
  language: Language;
  code: Partial<Record<Language | "sql", string>>;
  seconds: number;
};

const PREFIX = "draft:";
const LANGUAGE = "language";
const LANGUAGES: readonly string[] = ["python", "java", "cpp", "javascript"] satisfies Language[];

/** The language picked last time, so nobody has to choose again on every problem. */
function empty(): Draft {
  const last = localStorage.getItem(LANGUAGE) ?? "";
  return {
    language: LANGUAGES.includes(last) ? (last as Language) : "python",
    code: {},
    seconds: 0,
  };
}

export function rememberLanguage(language: Language): void {
  try {
    localStorage.setItem(LANGUAGE, language);
  } catch {
    // Storage is blocked. Python stays the default.
  }
}

export function readDraft(slug: string): Draft {
  try {
    const raw = localStorage.getItem(PREFIX + slug);
    return raw ? { ...empty(), ...(JSON.parse(raw) as Draft) } : empty();
  } catch {
    return { language: "python", code: {}, seconds: 0 };
  }
}

export function writeDraft(slug: string, draft: Draft): void {
  try {
    localStorage.setItem(PREFIX + slug, JSON.stringify(draft));
  } catch {
    // Storage is blocked or full. The work stays on screen until the page closes.
  }
}

/** Called on sign-out so the next person on this computer does not see the code. */
export function clearDrafts(scope = ""): void {
  try {
    Object.keys(localStorage)
      .filter((key) => key.startsWith(PREFIX + scope))
      .forEach((key) => localStorage.removeItem(key));
  } catch {
    // Nothing was stored.
  }
}
