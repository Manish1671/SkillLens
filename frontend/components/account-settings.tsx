"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { toast } from "sonner";

import { Badge, Dialog, ErrorNote, Field, Section } from "@/components/ui";
import { api, deleteAccount } from "@/lib/api";
import type { Notifications, Profile, SiteOptions, User } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const EMAILS: { key: keyof Notifications; title: string; text: string }[] = [
  { key: "weekly_email", title: "Weekly report", text: "Your score, what you did, and what to work on next." },
  { key: "reminder_email", title: "A nudge when you go quiet", text: "After three days without practice, twice a week at most." },
];

export function EmailSettings({
  user,
  profile,
  onSaved,
}: {
  user: User;
  profile: Profile;
  onSaved: (next: Profile) => void;
}) {
  const options = useData<SiteOptions>("/auth/options");
  const { busy, error, run } = useAction();
  const [sent, setSent] = useState(false);
  const off = options.data ? !options.data.email : false;

  function toggle(key: keyof Notifications) {
    void run(async () => {
      const body: Notifications = { weekly_email: profile.weekly_email, reminder_email: profile.reminder_email };
      onSaved(await api<Profile>("/me/notifications", { method: "PUT", body: { ...body, [key]: !body[key] } }));
    });
  }

  return (
    <div id="emails" className="scroll-mt-24">
      <Section
        title="Emails"
        note={off ? "This site does not send email yet. Your choices are kept for when it does." : undefined}
        action={user.email_verified ? <Badge tone="good">Email confirmed</Badge> : null}
      >
        <div className="card divide-y divide-line">
          {options.data?.email && !user.email_verified ? (
            <div className="flex flex-wrap items-center justify-between gap-3 px-5 py-4">
              <p className="max-w-md text-sm">
                Confirm <strong>{user.email}</strong> first. We only write to confirmed addresses.
              </p>
              <button
                type="button"
                className="btn btn-secondary"
                disabled={busy || sent}
                onClick={() =>
                  void run(async () => {
                    await api("/auth/verify/resend", { method: "POST" });
                    setSent(true);
                  })
                }
              >
                {sent ? "Sent. Check your inbox" : "Send the link"}
              </button>
            </div>
          ) : null}
          {EMAILS.map((item) => (
            <label key={item.key} className="flex cursor-pointer items-start gap-3 px-5 py-4">
              <input
                type="checkbox"
                className="mt-1 h-4 w-4 shrink-0 accent-[rgb(var(--ink))]"
                checked={profile[item.key]}
                disabled={busy}
                onChange={() => toggle(item.key)}
              />
              <span>
                <span className="block font-medium">{item.title}</span>
                <span className="text-sm text-muted">{item.text}</span>
              </span>
            </label>
          ))}
        </div>
        <ErrorNote message={error} />
      </Section>
    </div>
  );
}

export function PasswordSettings() {
  const { busy, error, run } = useAction();
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const read = (name: string) => String(new FormData(form).get(name) ?? "");
    const body = { current_password: read("current"), password: read("next") };
    void run(async () => {
      await api("/auth/password", { method: "PUT", body });
      form.reset();
      toast("Password changed. Other devices are signed out.");
    });
  }
  return (
    <Section title="Password">
      <form onSubmit={submit} className="card space-y-4 p-5 sm:p-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Current password">
            <input name="current" type="password" className="input" autoComplete="current-password" maxLength={128} required />
          </Field>
          <Field label="New password" hint="At least 8 characters">
            <input name="next" type="password" className="input" autoComplete="new-password" minLength={8} maxLength={128} required />
          </Field>
        </div>
        <ErrorNote message={error} />
        <button className="btn btn-secondary" disabled={busy}>
          {busy ? "Saving…" : "Change password"}
        </button>
      </form>
    </Section>
  );
}

export function DeleteAccount() {
  const router = useRouter();
  const [asking, setAsking] = useState(false);
  const { busy, error, run } = useAction();
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const password = String(new FormData(event.currentTarget).get("password") ?? "");
    void run(async () => {
      await deleteAccount(password);
      router.replace("/");
    });
  }
  return (
    <Section title="Delete your account">
      <div className="card flex flex-wrap items-center justify-between gap-4 p-5">
        <p className="max-w-md text-sm text-muted">
          Removes your account and everything in it: scores, answers, plans, projects and
          applications.
        </p>
        <button type="button" className="btn btn-danger" onClick={() => setAsking(true)}>
          Delete account
        </button>
      </div>
      {asking ? (
        <Dialog title="Delete everything?" onClose={() => setAsking(false)}>
          <form onSubmit={submit} className="space-y-4">
            <p>This cannot be undone. Batches you run are deleted too.</p>
            <Field label="Your password">
              <input name="password" type="password" className="input" autoComplete="current-password" maxLength={128} required />
            </Field>
            <ErrorNote message={error} />
            <div className="flex justify-end gap-2">
              <button type="button" className="btn btn-quiet" onClick={() => setAsking(false)}>
                Keep my account
              </button>
              <button className="btn btn-danger" disabled={busy}>
                {busy ? "Deleting…" : "Delete for good"}
              </button>
            </div>
          </form>
        </Dialog>
      ) : null}
    </Section>
  );
}
