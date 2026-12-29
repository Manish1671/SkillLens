import type { Metadata } from "next";

import { ProfilesView } from "@/components/profiles";

export const metadata: Metadata = { title: "Coding profiles" };

export default function Page() {
  return <ProfilesView />;
}
