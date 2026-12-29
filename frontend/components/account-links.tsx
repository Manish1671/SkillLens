"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState, type FormEvent } from "react";

import { ErrorNote, Field } from "@/components/ui";
import { api, resetPassword } from "@/lib/api";
import type { SiteOptions } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

/** The secret after the # in an emailed link. It is taken out of the address bar at once. */
function useLinkToken(): string | null | undefined {
  const [token, setToken] = useState<string | null>();
  const read = useRef(false);
  useEffect(() => {
    if (read.current) return;
    read.current = true;
    setToken(window.location.hash.slice(1) || null);
    window.history.replaceState(null, "", window.location.pathname);
  }, []);
  return token;
}

const BadLink = ({ again }: { again?: boolean }) => (
  <>
    <h1 className="text-3xl">This link is incomplete</h1>
    <p className="mt-3 text-muted">Open it again from the email, or copy the whole address.</p>
    <Link href={again ? "/forgot" : "/login"} className="btn btn-primary mt-6">
      {again ? "Send a new link" : "Go to sign in"}
    </Link>
  </>
);

export function ForgotPassword() {
  const options = useData<SiteOptions>("/auth/options", { optional: true });
  const { busy, error, run } = useAction();
  const [sent, setSent] = useState<string | null>(null);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const email = String(new FormData(event.currentTarget).get("email") ?? "").trim();
    void run(async () => {
      await api("/auth/forgot", { method: "POST", body: { email } });
      setSent(email);
    });
  }

  if (options.data && !options.data.email) {
    return (
      <>
        <h1 className="text-3xl">Ask for a reset link</h1>
        <p className="mt-3 text-muted">
          This site does not send email yet. Contact whoever runs it, and they can give you a link
          to choose a new password.
        </p>
        <Link href="/login" className="btn btn-primary mt-6">
          Back to sign in
        </Link>
      </>
    );
  }
  return (
    <>
      <h1 className="text-3xl">{sent ? "Check your email" : "Reset your password"}</h1>
      {sent ? (
        <p className="mt-3 text-muted" role="status">
          If {sent} has an account, a link is on its way. It works for one hour. Look in spam if it
          does not arrive.
        </p>
      ) : (
        <form onSubmit={submit} className="mt-6 space-y-4">
          <Field label="Email" hint="We'll send a link to choose a new password.">
            <input name="email" type="email" className="input" autoComplete="email" required />
          </Field>
          <ErrorNote message={error ?? options.error} />
          <button className="btn btn-primary w-full" disabled={busy}>
            {busy ? "Sending…" : "Send the link"}
          </button>
        </form>
      )}
      <p className="mt-6 text-center text-sm">
        <Link href="/login" className="link">
          Back to sign in
        </Link>
      </p>
    </>
  );
}

export function ResetPassword() {
  const token = useLinkToken();
  const router = useRouter();
  const { busy, error, run } = useAction();
  if (token === undefined) return null;
  if (token === null) return <BadLink again />;

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const password = String(new FormData(event.currentTarget).get("password") ?? "");
    void run(async () => {
      await resetPassword(token!, password);
      router.replace("/dashboard");
    });
  }

  return (
    <>
      <h1 className="text-3xl">Choose a new password</h1>
      <p className="mt-2 text-muted">You will be signed out everywhere else.</p>
      <form onSubmit={submit} className="mt-6 space-y-4">
        <Field label="New password" hint="At least 8 characters">
          <input
            name="password"
            type="password"
            className="input"
            autoComplete="new-password"
            minLength={8}
            maxLength={128}
            required
          />
        </Field>
        <ErrorNote message={error} />
        <button className="btn btn-primary w-full" disabled={busy}>
          {busy ? "Saving…" : "Save and sign in"}
        </button>
      </form>
      <p className="mt-6 text-center text-sm">
        <Link href="/forgot" className="link">
          Send a new link
        </Link>
      </p>
    </>
  );
}

const ACTIONS = {
  verify: {
    title: "Confirm your email",
    text: "One click, and you can reset your password and get weekly reports.",
    button: "Confirm email",
    done: "Your email is confirmed",
  },
  unsubscribe: {
    title: "Stop the emails?",
    text: "This turns off weekly reports and reminders. You can turn them on again in Settings.",
    button: "Stop the emails",
    done: "You won't get these emails again",
  },
};

/** The button matters: mail scanners open links, and opening one must not change anything. */
export function LinkAction({ kind }: { kind: keyof typeof ACTIONS }) {
  const token = useLinkToken();
  const { busy, error, run } = useAction();
  const [done, setDone] = useState(false);
  const words = ACTIONS[kind];
  if (token === undefined) return null;
  if (token === null) return <BadLink />;
  if (done) {
    return (
      <div role="status">
        <h1 className="text-3xl">{words.done}</h1>
        <Link href="/dashboard" className="btn btn-primary mt-6">
          Open the dashboard
        </Link>
      </div>
    );
  }
  return (
    <>
      <h1 className="text-3xl">{words.title}</h1>
      <p className="mb-6 mt-3 text-muted">{words.text}</p>
      <ErrorNote message={error} />
      <button
        type="button"
        className="btn btn-primary mt-3 w-full"
        disabled={busy}
        onClick={() =>
          void run(async () => {
            await api(`/auth/${kind}`, { method: "POST", body: { token } });
            setDone(true);
          })
        }
      >
        {busy ? "One moment…" : words.button}
      </button>
    </>
  );
}
