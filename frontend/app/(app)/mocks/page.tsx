import type { Metadata } from "next";
import { Suspense } from "react";

import { MocksView } from "@/components/mocks";

export const metadata: Metadata = { title: "Mock tests" };

export default function Page() {
  return (
    <Suspense>
      <MocksView />
    </Suspense>
  );
}
