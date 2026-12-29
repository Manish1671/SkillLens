import type { Metadata } from "next";

import { ForgotPassword } from "@/components/account-links";

export const metadata: Metadata = { title: "Reset your password", robots: { index: false } };

export default function Page() {
  return <ForgotPassword />;
}
