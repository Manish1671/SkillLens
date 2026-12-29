import { expect, it } from "vitest";

import { highlight } from "@/lib/highlight";

const kinds = (code: string, language: string) =>
  highlight(code, language)
    .filter((token) => token.kind)
    .map((token) => [token.text, token.kind]);

it("colours Python and never changes the code", () => {
  const code = 'def find(nums):  # look for "x"\n    return len(nums) + 10';
  expect(kinds(code, "python")).toEqual([
    ["def", "keyword"],
    ["find", "call"],
    ['# look for "x"', "comment"],
    ["return", "keyword"],
    ["len", "call"],
    ["10", "number"],
  ]);
  expect(highlight(code, "python").map((token) => token.text).join("")).toBe(code);
});

it("colours SQL in either case", () => {
  expect(kinds("SELECT name from t where city = 'Pune' -- one", "sql")).toEqual([
    ["SELECT", "keyword"],
    ["from", "keyword"],
    ["where", "keyword"],
    ["'Pune'", "string"],
    ["-- one", "comment"],
  ]);
});

it("leaves worked arithmetic plain", () => {
  expect(highlight("20 for 100", "text")).toEqual([{ text: "20 for 100" }]);
});
