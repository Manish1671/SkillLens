"use client";

import { ErrorNote } from "@/components/ui";
import { api } from "@/lib/api";
import type { Target } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

export function TargetPicker({
  current,
  onChange,
}: {
  current: string | null;
  onChange: () => void | Promise<void>;
}) {
  const { data, error, reload } = useData<{ items: Target[] }>("/target-profiles");
  const save = useAction();

  function choose(slug: string) {
    void save.run(async () => {
      await api("/me/target", { method: "PUT", body: { profile_slug: slug } });
      await onChange();
    });
  }

  return (
    <div className="space-y-3">
      <div className="stagger grid gap-3 md:grid-cols-3">
        {data || error ? null : [0, 1, 2].map((item) => <div key={item} className="shimmer h-36 rounded-2xl" />)}
        {data?.items.map((target) => {
          const chosen = target.slug === current;
          return (
            <button
              key={target.slug}
              type="button"
              aria-pressed={chosen}
              disabled={save.busy}
              onClick={() => choose(target.slug)}
              className={`lift rounded-2xl border p-5 text-left disabled:opacity-60 ${
                chosen ? "border-ink bg-surface ring-1 ring-ink" : "border-line bg-surface"
              }`}
            >
              <span className="font-display text-lg font-extrabold">{target.name}</span>
              <span className="mt-1 block text-sm text-muted">{target.description}</span>
            </button>
          );
        })}
      </div>
      <ErrorNote message={save.error} />
      <ErrorNote message={error} onRetry={reload} />
    </div>
  );
}
