import { describe, expect, it } from "vitest";

import { loginHref, safeInternalPath } from "./safe-next";

describe("safeInternalPath", () => {
  it("allows in-app paths", () => {
    expect(safeInternalPath("/skills")).toBe("/skills");
    expect(safeInternalPath("/skills/sliding-window")).toBe("/skills/sliding-window");
  });

  it("rejects open redirects", () => {
    expect(safeInternalPath("https://evil.example")).toBe("/dashboard");
    expect(safeInternalPath("//evil.example")).toBe("/dashboard");
    expect(safeInternalPath("/\\evil")).toBe("/dashboard");
    expect(safeInternalPath(null)).toBe("/dashboard");
  });

  it("builds a login href with next", () => {
    expect(loginHref("/skills")).toBe("/login?next=%2Fskills");
  });
});
