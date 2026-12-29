"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import { ErrorNote, Field } from "@/components/ui";
import { register, signIn } from "@/lib/api";
import { safeInternalPath } from "@/lib/safe-next";
import { useAction } from "@/lib/use-data";

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const router = useRouter();
  const next = safeInternalPath(useSearchParams().get("next"));
  const { busy, error, run } = useAction();
  const [slow, setSlow] = useState(false);
  const isNew = mode === "register";

  // The free server sleeps when idle, so the first request can take most of a minute.
  useEffect(() => {
    if (!busy) return setSlow(false);
    const timer = setTimeout(() => setSlow(true), 4000);
    return () => clearTimeout(timer);
  }, [busy]);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const read = (name: string) => String(form.get(name) ?? "");
    void run(async () => {
      if (isNew) await register(read("name").trim(), read("email"), read("password"));
      else await signIn(read("email"), read("password"));
      router.push(next);
    });
  }

  const other = `${isNew ? "/login" : "/register"}?next=${encodeURIComponent(next)}`;
  return (
    <>
      <h1 className="text-3xl">{isNew ? "Create your account" : "Welcome back"}</h1>
      <form onSubmit={submit} className="mt-6 space-y-4">
        {isNew ? (
          <Field label="Name">
            <input name="name" className="input" autoComplete="name" required maxLength={120} />
          </Field>
        ) : null}
        <Field label="Email">
          <input name="email" type="email" className="input" autoComplete="email" required />
        </Field>
        <Field label="Password" hint={isNew ? "At least 8 characters" : undefined}>
          <input
            name="password"
            type="password"
            className="input"
            autoComplete={isNew ? "new-password" : "current-password"}
            minLength={isNew ? 8 : undefined}
            maxLength={128}
            required
          />
        </Field>
        {isNew ? null : (
          <p className="text-right text-sm">
            <Link href="/forgot" className="link">
              Forgot your password?
            </Link>
          </p>
        )}
        <ErrorNote message={error} />
        <button className="btn btn-primary w-full" disabled={busy}>
          {busy ? "One moment…" : isNew ? "Create account" : "Sign in"}
        </button>
        {slow ? (
          <p role="status" className="text-center text-sm text-muted">
            The server is waking up. This can take up to a minute.
          </p>
        ) : null}
      </form>
      <p className="mt-6 text-center text-sm text-muted">
        {isNew ? "Already have an account? " : "New here? "}
        <Link href={other} className="link">
          {isNew ? "Sign in" : "Create an account"}
        </Link>
      </p>
    </>
  );
}
