import type { Metadata } from "next";

import { RevisionView } from "@/components/revision";

export const metadata: Metadata = { title: "Revision" };

export default function Page() {
  return <RevisionView />;
}
