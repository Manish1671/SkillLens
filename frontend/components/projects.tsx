"use client";

import { ArrowUpRight, Plus } from "lucide-react";
import Link from "next/link";
import { useState, type FormEvent } from "react";

import { Badge, Checklist, Dialog, Empty, ErrorNote, Field, Meter, PageHeader, PageState } from "@/components/ui";
import { api } from "@/lib/api";
import { percent } from "@/lib/format";
import type { Account, CheckOption, Project, ProjectFields, ProjectList, Repo } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const BLANK: ProjectFields = {
  name: "",
  summary: "",
  tech: [],
  repo_url: "",
  live_url: "",
  checks: [],
};

const fromRepo = (repo: Repo): ProjectFields => ({
  ...BLANK,
  name: repo.name,
  summary: repo.description,
  tech: repo.language ? [repo.language] : [],
  repo_url: repo.url,
  live_url: /^https?:\/\//.test(repo.homepage) ? repo.homepage : "",
});

function ProjectForm({
  initial,
  id,
  options,
  onDone,
  onClose,
}: {
  initial: ProjectFields;
  id: string | null;
  options: CheckOption[];
  onDone: () => Promise<void>;
  onClose: () => void;
}) {
  const [checks, setChecks] = useState(initial.checks);
  const { busy, error, run } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const read = (name: string) => String(form.get(name) ?? "").trim();
    void run(async () => {
      await api(id ? `/me/projects/${id}` : "/me/projects", {
        method: id ? "PUT" : "POST",
        body: {
          name: read("name"),
          summary: read("summary"),
          tech: read("tech")
            .split(",")
            .map((item) => item.trim())
            .filter(Boolean),
          repo_url: read("repo_url"),
          live_url: read("live_url"),
          checks,
        } satisfies ProjectFields,
      });
      await onDone();
    });
  }

  return (
    <Dialog title={id ? "Edit project" : "Add a project"} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        <Field label="Name">
          <input name="name" className="input" required maxLength={120} defaultValue={initial.name} />
        </Field>
        <Field label="What it does, and for whom">
          <textarea
            name="summary"
            className="input min-h-20"
            maxLength={2000}
            defaultValue={initial.summary}
          />
        </Field>
        <Field label="Tech" hint="Separate with commas">
          <input name="tech" className="input" defaultValue={initial.tech.join(", ")} />
        </Field>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Code link">
            <input
              name="repo_url"
              type="url"
              className="input"
              placeholder="https://"
              defaultValue={initial.repo_url}
            />
          </Field>
          <Field label="Live link">
            <input
              name="live_url"
              type="url"
              className="input"
              placeholder="https://"
              defaultValue={initial.live_url}
            />
          </Field>
        </div>
        <fieldset>
          <legend className="mb-1 text-sm font-medium">Tick only what is true today</legend>
          <Checklist options={options} selected={checks} onChange={setChecks} />
        </fieldset>
        <ErrorNote message={error} />
        <div className="flex justify-end gap-2">
          <button type="button" className="btn btn-quiet" onClick={onClose}>
            Cancel
          </button>
          <button className="btn btn-primary" disabled={busy}>
            {busy ? "Saving…" : "Save project"}
          </button>
        </div>
      </form>
    </Dialog>
  );
}

export function ProjectsView() {
  const { data, error, reload } = useData<ProjectList>("/me/projects");
  const accounts = useData<Account[]>("/me/accounts");
  const [editing, setEditing] = useState<{ id: string | null; fields: ProjectFields } | null>(null);
  const remove = useAction();
  if (!data) return <PageState error={error} onRetry={reload} />;

  const github = accounts.data?.find((account) => account.provider === "github");
  const added = new Set(data.items.map((project) => project.repo_url));
  const repos = (github?.stats.top_repos ?? []).filter((repo) => !added.has(repo.url));

  function discard(project: Project) {
    if (!window.confirm(`Remove ${project.name}? This cannot be undone.`)) return;
    void remove.run(async () => {
      await api(`/me/projects/${project.id}`, { method: "DELETE" });
      await reload();
    });
  }

  const addButton = (
    <button
      type="button"
      className="btn btn-primary"
      onClick={() => setEditing({ id: null, fields: BLANK })}
    >
      <Plus />
      Add project
    </button>
  );

  return (
    <>
      <PageHeader title="Projects" area="projects" action={data.items.length ? addButton : null}>
        Two projects you can defend beat six you can&apos;t. Your best two count towards your score.
      </PageHeader>
      <ErrorNote message={remove.error ?? error} />

      {data.items.length ? (
        <ul className="stagger grid gap-4 md:grid-cols-2">
          {data.items.map((project) => {
            const missing = data.check_options.filter(({ key }) => !project.checks.includes(key));
            return (
              <li key={project.id} className="card lift flex flex-col p-5">
                <h2 className="text-lg">{project.name}</h2>
                <p className="mt-1 text-sm text-muted">{project.summary}</p>
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {project.tech.map((tech) => (
                    <Badge key={tech}>{tech}</Badge>
                  ))}
                </div>
                <div className="mt-4">
                  <div className="mb-1.5 flex justify-between text-sm">
                    <span>Interview-ready</span>
                    <span className="font-mono">{percent(project.score)}</span>
                  </div>
                  <Meter score={project.score} area="projects" label={`${project.name} interview readiness`} />
                  {missing[0] ? (
                    <p className="mt-2 text-sm text-muted">Next: {missing[0].label}</p>
                  ) : null}
                </div>
                <div className="-mx-2 mt-auto flex flex-wrap items-center gap-1 pt-4">
                  {(
                    [
                      ["Code", project.repo_url],
                      ["Live", project.live_url],
                    ] as const
                  ).map(([label, url]) =>
                    url ? (
                      <a
                        key={label}
                        href={url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="btn btn-quiet"
                      >
                        {label}
                        <ArrowUpRight />
                      </a>
                    ) : null,
                  )}
                  <Link href={`/interview?project=${project.id}`} className="btn btn-quiet">
                    Practise questions
                  </Link>
                  <button
                    type="button"
                    className="btn btn-quiet ml-auto"
                    aria-label={`Edit ${project.name}`}
                    onClick={() => setEditing({ id: project.id, fields: project })}
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    className="btn btn-danger"
                    aria-label={`Remove ${project.name}`}
                    disabled={remove.busy}
                    onClick={() => discard(project)}
                  >
                    Remove
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
      ) : (
        <Empty title="Add the project you'd talk about first" action={addButton}>
          You&apos;ll get a checklist of what interviewers usually ask about it.
        </Empty>
      )}

      <section className="mt-8">
        <h2 className="mb-2 text-lg">From your GitHub</h2>
        {repos.length ? (
          <ul className="card stagger divide-y divide-line">
            {repos.map((repo) => (
              <li key={repo.url} className="flex items-center justify-between gap-4 px-4 py-3">
                <span className="min-w-0">
                  <span className="block truncate font-medium">{repo.name}</span>
                  <span className="block truncate text-sm text-muted">
                    {[repo.language, repo.description].filter(Boolean).join(" · ")}
                  </span>
                </span>
                <button
                  type="button"
                  className="btn btn-secondary"
                  aria-label={`Add ${repo.name}`}
                  onClick={() => setEditing({ id: null, fields: fromRepo(repo) })}
                >
                  Add
                </button>
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-sm text-muted">
            {github ? (
              "Every repo we found is already added."
            ) : (
              <>
                <Link href="/profiles#github" className="link">
                  Connect GitHub
                </Link>{" "}
                to add a repo in one click.
              </>
            )}
          </p>
        )}
      </section>

      {editing ? (
        <ProjectForm
          id={editing.id}
          initial={editing.fields}
          options={data.check_options}
          onClose={() => setEditing(null)}
          onDone={async () => {
            await reload();
            setEditing(null);
          }}
        />
      ) : null}
    </>
  );
}
