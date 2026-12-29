import type { Metadata } from "next";

import { PlanView } from "@/components/plan";

export const metadata: Metadata = { title: "Study plan" };

export default function Page() {
  return <PlanView />;
}
