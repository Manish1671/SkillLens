"use client";

import { Check, FileUp, Lock, TriangleAlert, X } from "lucide-react";
import { useDeferredValue, useMemo, useRef, useState, type FormEvent } from "react";
import { toast } from "sonner";

import { Ring } from "@/components/progress";
import { Badge, Checklist, ErrorNote, Field, PageHeader, PageState, Section } from "@/components/ui";
import { api } from "@/lib/api";
import { checkResume, readPdf, type CheckStatus } from "@/lib/resume";
import type { Analysis, Profile, ProfileFields } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const LOOK: Record<CheckStatus, { icon: typeof Check; className: string; label: string }> = {
  good: { icon: Check, className: "bg-good-soft text-good", label: "Good" },
  warn: { icon: TriangleAlert, className: "bg-warn-soft text-warn", label: "Could be better" },
  bad: { icon: X, className: "bg-bad-soft text-bad", label: "Fix this" },
};
const ORDER: CheckStatus[] = ["bad", "warn", "good"];

function Report({ text, job, pages, target }: { text: string; job: string; pages?: number; target?: string }) {
  const report = useMemo(() => checkResume(text, { target, job, pages }), [text, target, job, pages]);
  const passed = report.checks.filter((check) => check.status === "good").length;
  const sorted = [...report.checks].sort((a, b) => ORDER.indexOf(a.status) - ORDER.indexOf(b.status));
  return (
    <div className="space-y-5">
      <div className="card flex items-center gap-6 p-5" data-area="profile">
        <Ring value={(passed / report.checks.length) * 100} label="Checks passed" size={116}>
          {passed}
        </Ring>
        <p className="font-display text-3xl font-black leading-tight">
          {passed} of {report.checks.length} <span className="block text-xl text-muted">checks pass</span>
        </p>
      </div>
      <ul className="card stagger divide-y divide-line">
        {sorted.map((check) => {
          const { icon: Icon, className, label } = LOOK[check.status];
          return (
            <li key={check.key} className="flex gap-3 p-4">
              <span className={`grid h-7 w-7 shrink-0 place-items-center rounded-full ${className}`}>
                <Icon className="h-4 w-4" strokeWidth={2.6} aria-hidden="true" />
                <span className="sr-only">{label}</span>
              </span>
              <div className="min-w-0">
                <p className="font-medium">{check.title}</p>
                <p className="text-sm text-muted">{check.detail}</p>
                {check.examples && check.status !== "good" ? (
                  <ul className="mt-2 space-y-1 text-sm">
                    {check.examples.map((example) => (
                      <li key={example} className="border-l-2 border-line pl-3 text-muted">
                        {example}
                      </li>
                    ))}
                  </ul>
                ) : null}
              </div>
            </li>
          );
        })}
      </ul>
      {report.keywords.found.length || report.keywords.missing.length ? (
        <div>
          <h3 className="mb-2 text-base">Keywords</h3>
          <div className="flex flex-wrap gap-1.5">
            {report.keywords.missing.map((term) => (
              <Badge key={term} tone="bad">
                <X className="h-3 w-3" aria-label="Missing" /> {term}
              </Badge>
            ))}
            {report.keywords.found.map((term) => (
              <Badge key={term} tone="good">
                <Check className="h-3 w-3" aria-label="Found" /> {term}
              </Badge>
            ))}
          </div>
        </div>
      ) : null}
    </div>
  );
}

const LINES = [46, 88, 74, 92, 60, 40, 84, 90, 66];

/** A resume being read: a light passes over the page and marks what it finds. */
function Scan() {
  return (
    <div className="relative mx-auto h-60 w-44 -rotate-3 overflow-hidden rounded-lg bg-white p-4 shadow-lift" aria-hidden="true">
      <span className="block h-3 w-24 rounded-sm bg-[#1b2030]" />
      <span className="mt-1.5 block h-1.5 w-16 rounded-sm bg-[#aab2c4]" />
      <span className="mt-4 block space-y-2.5">
        {LINES.map((width, index) => (
          <span key={index} className="flex items-center gap-1.5">
            <span className="scan-mark h-2 w-2 shrink-0 rounded-full" data-found={index % 4 !== 1} style={{ animationDelay: `${index * 0.17}s` }} />
            <span className="h-1.5 rounded-sm bg-[#cfd5e2]" style={{ width: `${width}%` }} />
          </span>
        ))}
      </span>
      <span className="scan-light absolute inset-x-0 top-0 h-14" />
    </div>
  );
}

function Checker({ target }: { target?: string }) {
  const [text, setText] = useState("");
  const [job, setJob] = useState("");
  const [pages, setPages] = useState<number>();
  const [reading, setReading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const picker = useRef<HTMLInputElement>(null);
  const slowText = useDeferredValue(text);
  const slowJob = useDeferredValue(job);

  async function open(file: File | undefined) {
    if (!file) return;
    setReading(true);
    setError(null);
    try {
      if (/\.txt$/i.test(file.name)) {
        setText(await file.text());
        setPages(undefined);
      } else {
        const result = await readPdf(file);
        if (result.text.replace(/\s/g, "").length < 80) {
          setError("There is almost no text in this PDF. It may be an image, which screening software cannot read either. Export it from your editor as text.");
        } else {
          setText(result.text);
          setPages(result.pages);
        }
      }
    } catch {
      setError("That file could not be read. Use a PDF without a password, or paste the text.");
    } finally {
      setReading(false);
      if (picker.current) picker.current.value = "";
    }
  }

  return (
    <div className="grid gap-8 lg:grid-cols-2">
      <div className="space-y-4">
        <div
          onDragOver={(event) => event.preventDefault()}
          onDrop={(event) => {
            event.preventDefault();
            void open(event.dataTransfer.files[0]);
          }}
          className="rounded-2xl border-2 border-dashed border-line p-8 text-center transition-colors hover:border-tone"
        >
          <input
            ref={picker}
            type="file"
            accept="application/pdf,.pdf,.txt"
            className="sr-only"
            id="resume-file"
            onChange={(event) => void open(event.target.files?.[0])}
          />
          <label
            htmlFor="resume-file"
            className="btn btn-primary cursor-pointer has-[:focus-visible]:outline"
          >
            <FileUp /> {reading ? "Reading…" : "Choose a PDF"}
          </label>
          <p className="mt-3 text-sm text-muted">or drop it here</p>
          <p className="mt-3 flex items-center justify-center gap-1.5 text-sm">
            <Lock className="h-3.5 w-3.5" aria-hidden="true" /> It is read in this tab and never uploaded.
          </p>
        </div>
        <ErrorNote message={error} />
        <Field label="Or paste the text">
          <textarea
            className="input min-h-56 font-mono text-[13px]"
            value={text}
            onChange={(event) => {
              setText(event.target.value);
              setPages(undefined);
            }}
          />
        </Field>
        <Field label="Job description (optional)" hint="Paste one to see which of its skills your resume is missing">
          <textarea className="input min-h-28" value={job} onChange={(event) => setJob(event.target.value)} />
        </Field>
      </div>
      <div aria-live="polite">
        {slowText.trim().length > 60 ? (
          <Report text={slowText} job={slowJob} pages={pages} target={target} />
        ) : (
          <div className="night p-6 text-muted sm:p-8" data-area="profile">
            <Scan />
            <p className="mt-6 font-display text-2xl font-extrabold text-ink">What gets checked</p>
            <ul className="mt-3 list-disc space-y-1.5 pl-5">
              <li>Contact details and the headings screening software looks for</li>
              <li>Bullets that start with a verb and show a number</li>
              <li>Filler phrases, length and long lines</li>
              <li>Keywords for your target, or for a job you paste in</li>
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}

function ResumeDetails({ profile, onSaved }: { profile: Profile; onSaved: (profile: Profile) => void }) {
  const [checks, setChecks] = useState(profile.resume_checks);
  const { busy, error, run } = useAction();
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const { resume_check_options: _options, ...fields } = profile;
    void run(async () => {
      onSaved(
        await api<Profile>("/me/profile", {
          method: "PUT",
          body: {
            ...fields,
            linkedin_url: String(form.get("linkedin_url")).trim(),
            resume_url: String(form.get("resume_url")).trim(),
            resume_checks: checks,
          } satisfies ProfileFields,
        }),
      );
      toast("Saved");
    });
  }
  return (
    <form onSubmit={submit} className="card grid gap-6 p-5 sm:p-6 lg:grid-cols-2">
      <fieldset>
        <legend className="mb-1 font-medium">Tick only what is true today</legend>
        <Checklist options={profile.resume_check_options} selected={checks} onChange={setChecks} />
      </fieldset>
      <div className="space-y-4">
        <Field label="Resume link" hint="A public Google Drive or Overleaf link you send to companies">
          <input name="resume_url" type="url" className="input" placeholder="https://" defaultValue={profile.resume_url} />
        </Field>
        <Field label="LinkedIn link">
          <input name="linkedin_url" type="url" className="input" placeholder="https://" defaultValue={profile.linkedin_url} />
        </Field>
        <ErrorNote message={error} />
        <button className="btn btn-primary" disabled={busy}>
          {busy ? "Saving…" : "Save"}
        </button>
      </div>
    </form>
  );
}

export function ResumeView() {
  const { data, error, reload, setData } = useData<Profile>("/me/profile");
  const analysis = useData<Analysis>("/me/analysis");
  if (!data) return <PageState error={error} onRetry={reload} />;
  return (
    <div className="space-y-12">
      <PageHeader title="Resume" area="profile">
        See what a screening tool and a busy interviewer would notice first.
      </PageHeader>
      <Checker target={analysis.data?.target?.slug} />
      <Section title="Your checklist" note="These and the two links make up the Profile line on your map.">
        <ResumeDetails profile={data} onSaved={setData} />
      </Section>
    </div>
  );
}
