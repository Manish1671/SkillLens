import type { Metadata } from "next";

import { LinkAction } from "@/components/account-links";

export const metadata: Metadata = { title: "Confirm your email", robots: { index: false } };

export default function Page() {
  return <LinkAction kind="verify" />;
}
