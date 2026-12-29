import { expect, it } from "vitest";

import { toCsv } from "@/lib/csv";

it("quotes cells and makes formulas harmless", () => {
  expect(toCsv([["Name", "Score"], ['=HYPERLINK("x")', -3], ["Rao, A", null]])).toBe(
    'Name,Score\r\n"\'=HYPERLINK(""x"")",-3\r\n"Rao, A",',
  );
});
