import type { Metadata } from "next";

import { BatchView } from "@/components/batch";

export const metadata: Metadata = { title: "Batches" };

export default function Page() {
  return <BatchView />;
}
