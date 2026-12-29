import type { Metadata } from "next";

import { ProblemView } from "@/components/problem";

export const metadata: Metadata = { title: "Practice" };

export default async function Page({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  return <ProblemView key={slug} slug={slug} />;
}
