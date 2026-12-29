import type { Metadata } from "next";
import { Suspense } from "react";

import { PracticeView } from "@/components/practice";

export const metadata: Metadata = { title: "Practice" };

export default function Page() {
  return (
    <Suspense>
      <PracticeView />
    </Suspense>
  );
}
