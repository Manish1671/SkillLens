import type { Metadata } from "next";

import { CompaniesView } from "@/components/companies";

export const metadata: Metadata = { title: "Companies" };

export default function Page() {
  return <CompaniesView />;
}
