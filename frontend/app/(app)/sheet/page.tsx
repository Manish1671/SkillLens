import type { Metadata } from "next";
import { Suspense } from "react";

import { SheetView } from "@/components/sheet";

export const metadata: Metadata = { title: "Problem sheet" };

export default function Page() {
  return (
    <Suspense>
      <SheetView />
    </Suspense>
  );
}
