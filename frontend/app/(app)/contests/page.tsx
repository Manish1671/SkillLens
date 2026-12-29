import type { Metadata } from "next";

import { ContestsView } from "@/components/contests";

export const metadata: Metadata = { title: "Contests" };

export default function Page() {
  return <ContestsView />;
}
