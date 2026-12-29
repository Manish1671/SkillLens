import type { Metadata } from "next";

import { SkillsView } from "@/components/skills";

export const metadata: Metadata = { title: "Learn" };

export default function Page() {
  return <SkillsView />;
}
