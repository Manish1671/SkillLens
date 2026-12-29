import type { Metadata } from "next";

import { LinkAction } from "@/components/account-links";

export const metadata: Metadata = { title: "Stop emails", robots: { index: false } };

export default function Page() {
  return <LinkAction kind="unsubscribe" />;
}
