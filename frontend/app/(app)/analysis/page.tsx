import type { Metadata } from "next";

import { AnalysisView } from "@/components/analysis";

export const metadata: Metadata = { title: "Gap analysis" };

export default function Page() {
  return <AnalysisView />;
}
