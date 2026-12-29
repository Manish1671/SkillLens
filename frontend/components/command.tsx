"use client";

import { Command } from "cmdk";
import { CornerDownLeft, FileCode2, GraduationCap, Moon, Search } from "lucide-react";
import { useRouter } from "next/navigation";
import type { ReactNode } from "react";

import { NAV, toggleTheme } from "@/components/shell";
import { listAll } from "@/lib/api";
import { DIFFICULTY } from "@/lib/format";
import type { ProblemList, Skill } from "@/lib/types";
import { useData } from "@/lib/use-data";

const ITEM =
  "flex min-h-10 cursor-pointer items-center gap-3 rounded-lg px-3 text-sm data-[selected=true]:bg-sunken";
const GROUP =
  "[&_[cmdk-group-heading]]:px-3 [&_[cmdk-group-heading]]:pb-1 [&_[cmdk-group-heading]]:pt-3 [&_[cmdk-group-heading]]:text-xs [&_[cmdk-group-heading]]:font-medium [&_[cmdk-group-heading]]:text-muted";

/** Jump to any page, lesson or problem from the keyboard. */
export default function CommandMenu({ onClose }: { onClose: () => void }) {
  const router = useRouter();
  const skills = useData<Skill[]>("/skills", { optional: true });
  const problems = useData<ProblemList>("/problems?activity_kind=coding&limit=2000", {
    optional: true,
    load: listAll,
  });

  function item(value: string, icon: ReactNode, label: string, go: () => void, note?: string) {
    return (
      <Command.Item
        key={value}
        value={value}
        className={ITEM}
        onSelect={() => {
          onClose();
          go();
        }}
      >
        <span className="text-muted [&_svg]:h-4 [&_svg]:w-4">{icon}</span>
        {label}
        {note ? <span className="ml-auto text-xs text-muted">{note}</span> : null}
      </Command.Item>
    );
  }

  return (
    <Command.Dialog
      open
      onOpenChange={(open) => !open && onClose()}
      label="Search SkillLens"
      overlayClassName="fixed inset-0 z-[60] bg-black/50"
      contentClassName="fixed left-1/2 top-[12vh] z-[61] w-[min(38rem,calc(100vw-1.5rem))] -translate-x-1/2 animate-none overflow-hidden rounded-2xl border border-line bg-surface shadow-lift"
    >
      <div className="flex items-center gap-3 border-b border-line px-4">
        <Search className="h-4 w-4 text-muted" aria-hidden="true" />
        <Command.Input
          placeholder="Go to a page, topic or problem"
          className="min-h-14 flex-1 bg-transparent text-base outline-none placeholder:text-muted"
        />
        <kbd className="font-mono text-xs text-muted">Esc</kbd>
      </div>
      <Command.List className="max-h-[52vh] overflow-y-auto p-2">
        <Command.Empty className="px-3 py-8 text-center text-sm text-muted">
          Nothing matches that. Try a topic such as &ldquo;graphs&rdquo;.
        </Command.Empty>
        <Command.Group heading="Pages" className={GROUP}>
          {NAV.flatMap((group) => group.items).map(({ href, label, icon: Icon, words }) =>
            item(`${label} ${words ?? ""}`, <Icon />, label, () => router.push(href)),
          )}
          {item("theme dark light mode", <Moon />, "Switch between light and dark", () => toggleTheme())}
        </Command.Group>
        <Command.Group heading="Topics" className={GROUP}>
          {skills.data?.map((skill) =>
            item(`topic ${skill.name}`, <GraduationCap />, skill.name, () =>
              router.push(`/skills/${skill.slug}`),
            ),
          )}
        </Command.Group>
        <Command.Group heading="Problems" className={GROUP}>
          {problems.data?.items.map((problem) =>
            item(
              `problem ${problem.title} ${problem.skills.map((skill) => skill.name).join(" ")}`,
              <FileCode2 />,
              problem.title,
              () => router.push(`/practice/${problem.slug}`),
              DIFFICULTY[problem.difficulty],
            ),
          )}
        </Command.Group>
      </Command.List>
      <p className="flex items-center gap-2 border-t border-line px-4 py-2 text-xs text-muted">
        <CornerDownLeft className="h-3 w-3" aria-hidden="true" /> to open
      </p>
    </Command.Dialog>
  );
}
