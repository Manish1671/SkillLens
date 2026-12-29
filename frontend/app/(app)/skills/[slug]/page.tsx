import type { Metadata } from "next";

import { SkillView } from "@/components/skills";

export const metadata: Metadata = { title: "Skill" };

export default async function Page({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  return <SkillView key={slug} slug={slug} />;
}
