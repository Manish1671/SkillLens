import { readFileSync } from "node:fs";

import { describe, expect, it } from "vitest";

import { nativeProgram, signatureOf } from "@/lib/native";
import { formatCall, languagesFor, starterCode } from "@/lib/runner";
import type { CodeSpec } from "@/lib/types";

type Reply = { type: string; results?: { passed: boolean; error?: string; output: string }[]; message?: string };

/** Run public/runner.js as the browser would, with a stand-in for the worker scope. */
async function runWorker(code: string, spec: CodeSpec): Promise<Reply> {
  const replies: Reply[] = [];
  const self: { postMessage: (reply: Reply) => void; onmessage?: (event: unknown) => Promise<void> } =
    { postMessage: (reply) => replies.push(reply) };
  new Function("self", "importScripts", readFileSync("public/runner.js", "utf8"))(self, () => {
    throw new Error("not in tests");
  });
  await self.onmessage!({ data: { language: "javascript", code, spec } });
  return replies.at(-1)!;
}

const spec = (extra: Partial<CodeSpec>): CodeSpec => ({
  fn: "solve",
  params: [["x", "json"]],
  returns: "json",
  compare: "exact",
  tests: [],
  ...extra,
});

describe("runner worker", () => {
  it("passes and fails on the returned value", async () => {
    const tests: CodeSpec["tests"] = [[[2], 4], [[3], 9]];
    const reply = await runWorker("function solve(x) { console.log(x); return x + 2; }", spec({ tests }));
    expect(reply.results!.map((row) => row.passed)).toEqual([true, false]);
    expect(reply.results![0].output).toBe("2\n");
  });

  it("converts linked lists and trees both ways", async () => {
    const list = spec({ params: [["head", "list"]], returns: "list", tests: [[[[1, 2, 3]], [3, 2, 1]]] });
    const reverse =
      "function solve(h) { let p = null; while (h) [h.next, p, h] = [p, h, h.next]; return p; }";
    expect((await runWorker(reverse, list)).results![0].passed).toBe(true);

    const tree = spec({
      params: [["root", "tree"]],
      returns: "tree",
      tests: [[[[1, 2, null, 3]], [1, null, 2, null, 3]]],
    });
    const invert =
      "function solve(n) { if (n) [n.left, n.right] = [solve(n.right), solve(n.left)]; return n; }";
    expect((await runWorker(invert, tree)).results![0].passed).toBe(true);
  });

  it("ignores order only when the spec says so", async () => {
    const tests: CodeSpec["tests"] = [[[0], [["b", "a"], ["c"]]]];
    const code = 'const solve = () => [["c"], ["a", "b"]];';
    expect((await runWorker(code, spec({ tests, compare: "sets" }))).results![0].passed).toBe(true);
    expect((await runWorker(code, spec({ tests }))).results![0].passed).toBe(false);
  });

  it("reports a missing function, a crash and a cycle", async () => {
    const tests: CodeSpec["tests"] = [[[1], 1]];
    expect((await runWorker("const a = 1;", spec({ tests }))).message).toContain("called solve");
    expect((await runWorker("function solve(x) { x.a.b; }", spec({ tests }))).results![0].error).toContain("TypeError");
    const loop = "function solve() { const n = new ListNode(1); n.next = n; return n; }";
    expect((await runWorker(loop, spec({ tests, returns: "list" }))).results![0].error).toContain("cycle");
  });

  it("does not let one test change the next one's input", async () => {
    const shared = [1, 2];
    const tests: CodeSpec["tests"] = [[[shared], 2], [[shared], 2]];
    const reply = await runWorker("function solve(x) { x.pop(); return x.length + 1; }", spec({ tests }));
    expect(reply.results!.every((row) => row.passed)).toBe(true);
  });
});

describe("starter code", () => {
  it("names the parameters and explains nodes", () => {
    const tree = spec({ params: [["root", "tree"], ["k", "json"]] });
    expect(starterCode(tree, "python")).toContain("def solve(root, k):");
    expect(starterCode(tree, "python")).toContain("TreeNode");
    expect(starterCode(spec({}), "javascript")).toBe("function solve(x) {\n  \n}\n");
    expect(formatCall(tree, [[1, null], 2])).toBe("root = [1,null], k = 2");
  });
});

describe("Java and C++", () => {
  const pairs = spec({
    fn: "pair_sum",
    params: [["nums", "json"], ["target", "json"]],
    tests: [[[[2, 7], 9], [0, 1]], [[[], 1], []]],
  });

  it("works out types from the tests and writes a starting point", () => {
    expect(starterCode(pairs, "java")).toContain("public int[] pairSum(int[] nums, int target) {");
    expect(starterCode(pairs, "cpp")).toContain("vector<int> pairSum(vector<int>& nums, int target) {");
    const lists = spec({ params: [["head", "list"]], returns: "list", tests: [[[[1]], [1]]] });
    expect(starterCode(lists, "cpp")).toContain("ListNode* solve(ListNode* head) {");
    const grid = spec({ tests: [[[[[1.5, 2]]], [["a"], []]]] });
    expect(starterCode(grid, "java")).toContain("public List<List<String>> solve(double[][] x) {");
    const big = spec({ tests: [[[3000000000], true]] });
    expect(starterCode(big, "cpp")).toContain("bool solve(long long x) {");
  });

  it("offers only Python and JavaScript when one list mixes types", () => {
    expect(languagesFor(spec({ tests: [[[[["push", 1], ["pop"]]], [null, 1]]] }))).toEqual(["python", "javascript"]);
    expect(languagesFor(pairs)).toContain("java");
  });

  it("keeps line numbers and quotes text safely", () => {
    const text = spec({ tests: [[['a"\\é'], 1]] });
    const java = nativeProgram(text, signatureOf(text)!, "public class Solution {\n}", "java");
    expect(java.split("\n")[1]).toBe("}");
    expect(java).not.toContain("public class Solution");
    expect(java).toContain(String.raw`"a\"\\\u00e9"`);
    expect(nativeProgram(text, signatureOf(text)!, "", "cpp")).toContain(String.raw`"a\042\134\303\251", 5`);
  });
});
