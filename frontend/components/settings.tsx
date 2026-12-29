"use client";

import { LogOut } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import type { FormEvent } from "react";
import { toast } from "sonner";

import { DeleteAccount, EmailSettings, PasswordSettings } from "@/components/account-settings";
import { TargetPicker } from "@/components/target-picker";
import { ErrorNote, Field, PageHeader, PageState, Section } from "@/components/ui";
import { api, signOut } from "@/lib/api";
import type { Analysis, Profile, ProfileFields, User } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

function DetailsForm({ profile, onSaved }: { profile: Profile; onSaved: (next: Profile) => void }) {
  const { busy, error, run } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const read = (name: string) => String(form.get(name) ?? "").trim();
    const { resume_check_options: _options, ...fields } = profile;
    void run(async () => {
      const next = await api<Profile>("/me/profile", {
        method: "PUT",
        body: {
          ...fields,
          headline: read("headline"),
          college: read("college"),
          degree: read("degree"),
          graduation_year: read("graduation_year") ? Number(read("graduation_year")) : null,
          weekly_goal: Number(read("weekly_goal")),
        } satisfies ProfileFields,
      });
      onSaved(next);
      toast("Saved");
    });
  }

  return (
    <form onSubmit={submit} className="card space-y-5 p-5 sm:p-6">
      <div className="grid gap-4 sm:grid-cols-2">
        <Field label="Headline">
          <input
            name="headline"
            className="input"
            maxLength={160}
            placeholder="Final-year CSE, backend developer"
            defaultValue={profile.headline}
          />
        </Field>
        <Field label="College">
          <input name="college" className="input" maxLength={160} defaultValue={profile.college} />
        </Field>
        <Field label="Degree">
          <input
            name="degree"
            className="input"
            maxLength={120}
            placeholder="B.Tech CSE"
            defaultValue={profile.degree}
          />
        </Field>
        <Field label="Graduation year">
          <input
            name="graduation_year"
            type="number"
            min={1990}
            max={2100}
            className="input"
            defaultValue={profile.graduation_year ?? ""}
          />
        </Field>
        <Field label="Weekly goal" hint="Questions and problems you want to finish each week">
          <input
            name="weekly_goal"
            type="number"
            min={1}
            max={100}
            required
            className="input"
            defaultValue={profile.weekly_goal}
          />
        </Field>
      </div>
      <ErrorNote message={error} />
      <div className="flex items-center gap-3">
        <button className="btn btn-primary" disabled={busy}>
          {busy ? "Saving…" : "Save details"}
        </button>
      </div>
    </form>
  );
}

export function SettingsView() {
  const router = useRouter();
  const user = useData<User>("/auth/me");
  const profile = useData<Profile>("/me/profile");
  const analysis = useData<Analysis>("/me/analysis");
  const leave = useAction();
  if (!user.data || !profile.data) {
    return (
      <PageState
        error={user.error ?? profile.error}
        onRetry={() => void Promise.all([user.reload(), profile.reload()])}
      />
    );
  }
  return (
    <div className="max-w-3xl space-y-10">
      <PageHeader
        title={user.data.display_name}
        action={
          <button
            type="button"
            className="btn btn-secondary"
            disabled={leave.busy}
            onClick={() =>
              void leave.run(async () => {
                await signOut();
                router.push("/login");
              })
            }
          >
            <LogOut /> Sign out
          </button>
        }
      >
        {user.data.email}
      </PageHeader>
      <ErrorNote message={leave.error} />
      <Section title="What you're aiming for" note="Your score, plan and gaps are all weighted for this.">
        <TargetPicker current={analysis.data?.target?.slug ?? null} onChange={analysis.reload} />
      </Section>
      <Section
        title="About you"
        action={
          <Link href="/profiles" className="link text-sm">
            Coding profiles
          </Link>
        }
      >
        <DetailsForm profile={profile.data} onSaved={profile.setData} />
      </Section>
      <EmailSettings user={user.data} profile={profile.data} onSaved={profile.setData} />
      <PasswordSettings />
      <DeleteAccount />
    </div>
  );
}
