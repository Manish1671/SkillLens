/** Fetch wrapper: keeps the session alive and turns every failure into one error type. */

import { clearDrafts } from "@/lib/draft";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly code: string,
  ) {
    super(message);
  }
}

const SESSION_KEY = "session-refreshed-at";
// The access cookie lasts 15 minutes; renew a little earlier.
const RENEW_AFTER_MS = 12 * 60 * 1000;

let renewing: Promise<boolean> | null = null;
const cache = new Map<string, unknown>();

function readStamp(): number | null {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    return raw ? Number(raw) : null;
  } catch {
    return null;
  }
}

function writeStamp(value: number | null) {
  try {
    if (value === null) localStorage.removeItem(SESSION_KEY);
    else localStorage.setItem(SESSION_KEY, String(value));
  } catch {
    // Storage is blocked. The 401 retry below still keeps the session alive.
  }
}

/** One refresh at a time, however many requests are waiting for it. */
function renew(): Promise<boolean> {
  renewing ??= fetch("/api/auth/refresh", { method: "POST", credentials: "include" })
    .then((response) => {
      if (response.ok) writeStamp(Date.now());
      else if (response.status === 401) writeStamp(null);
      return response.ok;
    })
    .catch(() => false)
    .finally(() => {
      renewing = null;
    });
  return renewing;
}

function messageFrom(body: unknown, status: number): string {
  const data = body as { detail?: unknown; errors?: { msg: string }[] } | null;
  if (status === 422 && data?.errors?.[0]) {
    return data.errors[0].msg.replace(/^Value error, /, "");
  }
  if (typeof data?.detail === "string") return data.detail;
  return "The server did not respond properly. It may be starting up, so try again in a minute.";
}

export async function api<T>(
  path: string,
  options: { method?: "GET" | "POST" | "PUT" | "DELETE"; body?: unknown } = {},
): Promise<T> {
  const isAuth = /^\/auth\/(login|register|logout|options|forgot|reset|verify$|unsubscribe)/.test(path);
  const send = () =>
    fetch(`/api${path}`, {
      method: options.method ?? "GET",
      credentials: "include",
      headers: options.body === undefined ? undefined : { "Content-Type": "application/json" },
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
    });

  const stamp = readStamp();
  // Public pages answer without a 401, so an expired session must be renewed up front.
  if (!isAuth && stamp !== null && Date.now() - stamp > RENEW_AFTER_MS) await renew();

  let response: Response;
  try {
    response = await send();
    if (response.status === 401 && !isAuth && (await renew())) response = await send();
  } catch {
    throw new ApiError("Could not reach the server. Check your connection.", 0, "offline");
  }

  if (response.status === 204) return undefined as T;
  const body: unknown = await response.json().catch(() => null);
  if (!response.ok || body === null) {
    const code = (body as { code?: string } | null)?.code ?? "unknown";
    throw new ApiError(messageFrom(body, response.status), response.status, code);
  }
  return body as T;
}

export async function signIn(email: string, password: string): Promise<void> {
  await api("/auth/login", { method: "POST", body: { email, password } });
  cache.clear();
  writeStamp(Date.now());
}

export async function register(
  displayName: string,
  email: string,
  password: string,
): Promise<void> {
  await api("/auth/register", {
    method: "POST",
    body: { display_name: displayName, email, password },
  });
  await signIn(email, password);
}

/** Forget everything this browser holds about the person who was signed in. */
function forget() {
  cache.clear();
  writeStamp(null);
  clearDrafts();
}

export async function signOut(): Promise<void> {
  await api("/auth/logout", { method: "POST" });
  forget();
}

/** The link in the email both proves who they are and signs them in. */
export async function resetPassword(token: string, password: string): Promise<void> {
  await api("/auth/reset", { method: "POST", body: { token, password } });
  cache.clear();
  writeStamp(Date.now());
}

export async function deleteAccount(password: string): Promise<void> {
  await api("/auth/delete-account", { method: "POST", body: { password } });
  forget();
}

export function cached<T>(path: string): T | undefined {
  return cache.get(path) as T | undefined;
}

export function remember(path: string, value: unknown): void {
  cache.set(path, value);
}

/** Follow `next_cursor` until every page is in one list. */
export async function listAll<T>(path: string): Promise<T> {
  const items: unknown[] = [];
  let cursor: string | null = null;
  do {
    const next: string = cursor ? `${path}&cursor=${encodeURIComponent(cursor)}` : path;
    const page: { items: unknown[]; next_cursor: string | null } = await api(next);
    items.push(...page.items);
    cursor = page.next_cursor;
  } while (cursor);
  return { items, next_cursor: null, has_more: false } as T;
}
