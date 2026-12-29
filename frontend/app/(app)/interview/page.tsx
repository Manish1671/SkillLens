import type { Metadata } from "next";
import { Suspense } from "react";

import { InterviewView } from "@/components/interview";

export const metadata: Metadata = { title: "Interview practice" };

export default function Page() {
  return (
    <Suspense>
      <InterviewView />
    </Suspense>
  );
}
