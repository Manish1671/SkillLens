import type { Metadata } from "next";

import { ResumeView } from "@/components/resume";

export const metadata: Metadata = { title: "Resume" };

export default function Page() {
  return <ResumeView />;
}
