/**
 * Java and C++ for the in-browser runner. Tests are stored as plain JSON, so the types a
 * compiled language needs are worked out from the values, and each test becomes a call.
 */
import type { CodeSpec } from "@/lib/types";

export type NativeLanguage = "java" | "cpp";
type Base = "int" | "long" | "double" | "bool" | "string";
/** `depth` counts array levels: `int[][]` is `{ base: "int", depth: 2 }`. */
type Shape = { base: Base | null; depth: number };
type Slot = Shape | "list" | "tree";
export type Signature = { name: string; params: [string, Slot][]; returns: Slot };

const INT_MAX = 2 ** 31 - 1;
const RANK: Base[] = ["int", "long", "double"];

function shapeOf(value: unknown): Shape | null {
  if (typeof value === "boolean") return { base: "bool", depth: 0 };
  if (typeof value === "string") return { base: "string", depth: 0 };
  if (typeof value === "number") {
    if (!Number.isInteger(value)) return { base: "double", depth: 0 };
    return { base: Math.abs(value) > INT_MAX ? "long" : "int", depth: 0 };
  }
  if (!Array.isArray(value)) return null;
  const inner = join(value.map(shapeOf));
  return inner && { base: inner.base, depth: inner.depth + 1 };
}

/** One type that holds every value, or null when the values do not share one. */
function join(shapes: (Shape | null)[]): Shape | null {
  let found: Shape = { base: null, depth: 0 };
  for (const shape of shapes) {
    if (!shape) return null;
    if (found.base && shape.base && found.depth !== shape.depth) return null;
    if (found.base && shape.base && found.base !== shape.base) {
      const [a, b] = [RANK.indexOf(found.base), RANK.indexOf(shape.base)];
      if (a < 0 || b < 0) return null;
      found = { base: RANK[Math.max(a, b)], depth: found.depth };
    } else if (shape.base) {
      if (found.depth > shape.depth) return null;
      found = shape;
    } else if (shape.depth > found.depth) {
      if (found.base) return null;
      found = shape;
    }
  }
  return found;
}

export const camel = (name: string) =>
  name.replace(/_+([a-z0-9])/gi, (_, letter: string) => letter.toUpperCase());

/** Null when the problem mixes types in one list, which Java and C++ cannot express simply. */
export function signatureOf(spec: CodeSpec): Signature | null {
  const slot = (kind: CodeSpec["returns"], values: unknown[]): Slot | null => {
    if (kind !== "json") return kind;
    const shape = join(values.map(shapeOf));
    return shape && { base: shape.base ?? "int", depth: shape.depth };
  };
  const params: [string, Slot][] = [];
  for (const [index, [name, kind]] of spec.params.entries()) {
    const found = slot(kind, spec.tests.map(([args]) => args[index]));
    if (!found) return null;
    params.push([camel(name), found]);
  }
  const returns = slot(spec.returns, spec.tests.map(([, expected]) => expected));
  return returns && { name: camel(spec.fn), params, returns };
}

const JAVA: Record<Base, string> = { int: "int", long: "long", double: "double", bool: "boolean", string: "String" };
const BOXED: Record<Base, string> = { int: "Integer", long: "Long", double: "Double", bool: "Boolean", string: "String" };
const CPP: Record<Base, string> = { int: "int", long: "long long", double: "double", bool: "bool", string: "string" };

const nest = (open: string, inner: string, depth: number): string =>
  depth === 0 ? inner : `${open}<${nest(open, inner, depth - 1)}>`;

function typeName(slot: Slot, language: NativeLanguage, returned = false): string {
  if (slot === "list") return language === "java" ? "ListNode" : "ListNode*";
  if (slot === "tree") return language === "java" ? "TreeNode" : "TreeNode*";
  const base = slot.base ?? "int";
  if (language === "cpp") return nest("vector", CPP[base], slot.depth);
  // Results of unknown length are easier to build as lists.
  if (returned && slot.depth > 1) return nest("List", BOXED[base], slot.depth);
  return JAVA[base] + "[]".repeat(slot.depth);
}

const NODES: Record<NativeLanguage, Record<"list" | "tree", string>> = {
  java: {
    list: "// ListNode has int val and ListNode next, and is already defined.\n",
    tree: "// TreeNode has int val, TreeNode left and TreeNode right, and is already defined.\n",
  },
  cpp: {
    list: "// ListNode has int val and ListNode* next, and is already defined.\n",
    tree: "// TreeNode has int val, TreeNode* left and TreeNode* right, and is already defined.\n",
  },
};

function emptyResult(slot: Slot, language: NativeLanguage): string {
  if (typeof slot === "string") return language === "java" ? "null" : "nullptr";
  if (slot.depth) {
    if (language === "cpp") return "{}";
    return slot.depth > 1 ? "new ArrayList<>()" : `new ${JAVA[slot.base ?? "int"]}[0]`;
  }
  return { int: "0", long: "0", double: "0", bool: "false", string: '""' }[slot.base ?? "int"];
}

export function nativeStarter(signature: Signature, language: NativeLanguage): string {
  const { name, params, returns } = signature;
  const kinds = new Set([...params.map(([, slot]) => slot), returns]);
  const notes = (["list", "tree"] as const)
    .filter((kind) => kinds.has(kind))
    .map((kind) => NODES[language][kind])
    .join("");
  const list = params
    .map(([param, slot]) => {
      const big = typeof slot !== "string" && slot.depth > 0;
      return `${typeName(slot, language)}${language === "cpp" && big ? "&" : ""} ${param}`;
    })
    .join(", ");
  const head = `${typeName(returns, language, true)} ${name}(${list}) {`;
  const body = `return ${emptyResult(returns, language)};`;
  return language === "java"
    ? `${notes}class Solution {\n    public ${head}\n        ${body}\n    }\n}\n`
    : `${notes}class Solution {\npublic:\n    ${head}\n        ${body}\n    }\n};\n`;
}

/** Quotes text for both languages. Anything outside plain ASCII is escaped. */
function quote(value: string, language: NativeLanguage): string {
  if (language === "java") {
    return `"${JSON.stringify(value).slice(1, -1).replace(/[^ -~]/g, (char) => `\\u${char.charCodeAt(0).toString(16).padStart(4, "0")}`)}"`;
  }
  let out = "";
  for (const byte of new TextEncoder().encode(value)) {
    const char = String.fromCharCode(byte);
    out += byte < 32 || byte > 126 || char === '"' || char === "\\" || char === "?"
      ? `\\${byte.toString(8).padStart(3, "0")}`
      : char;
  }
  return `string("${out}", ${new TextEncoder().encode(value).length})`;
}

function literal(value: unknown, slot: Slot, language: NativeLanguage): string {
  if (typeof slot === "string") {
    const items = (value as (number | null)[]).map((item) => (item === null ? "SL_NULL" : String(item)));
    const make = slot === "list" ? "slList" : "slTree";
    return language === "java" ? `Main.${make}(new long[]{${items}})` : `${make}({${items}})`;
  }
  if (slot.depth) {
    const inner = { base: slot.base, depth: slot.depth - 1 };
    const items = (value as unknown[]).map((item) => literal(item, inner, language)).join(", ");
    return language === "java" ? `new ${typeName(slot, "java")}{${items}}` : `${typeName(slot, "cpp")}{${items}}`;
  }
  if (slot.base === "string") return quote(value as string, language);
  if (slot.base === "long") return `${value}${language === "java" ? "L" : "LL"}`;
  if (slot.base === "double") return Number.isInteger(value) ? `${value}.0` : String(value);
  // -2147483648 is not one literal in C++, so it is written as a sum.
  return value === -INT_MAX - 1 ? `(-${INT_MAX} - 1)` : String(value);
}

const JAVA_IMPORTS =
  "import java.util.*; import java.util.function.*; import java.util.stream.*; import java.math.*; ";

/** The helpers sit after the learner's code so that line numbers in errors stay right. */
const JAVA_SUPPORT = `
class ListNode {
  int val; ListNode next;
  ListNode() {} ListNode(int val) { this.val = val; }
  ListNode(int val, ListNode next) { this.val = val; this.next = next; }
}
class TreeNode {
  int val; TreeNode left, right;
  TreeNode() {} TreeNode(int val) { this.val = val; }
  TreeNode(int val, TreeNode left, TreeNode right) { this.val = val; this.left = left; this.right = right; }
}
class Main {
  static final long SL_NULL = Long.MIN_VALUE;
  static ListNode slList(long[] values) {
    ListNode head = null;
    for (int i = values.length - 1; i >= 0; i--) head = new ListNode((int) values[i], head);
    return head;
  }
  static TreeNode slTree(long[] values) {
    if (values.length == 0) return null;
    TreeNode root = new TreeNode((int) values[0]);
    ArrayDeque<TreeNode> queue = new ArrayDeque<>();
    queue.add(root);
    for (int i = 1; i < values.length && !queue.isEmpty(); ) {
      TreeNode node = queue.poll();
      if (values[i] != SL_NULL) queue.add(node.left = new TreeNode((int) values[i]));
      i++;
      if (i < values.length) {
        if (values[i] != SL_NULL) queue.add(node.right = new TreeNode((int) values[i]));
        i++;
      }
    }
    return root;
  }
  static void slText(StringBuilder out, String text) {
    out.append('"');
    for (int i = 0; i < text.length(); i++) {
      char c = text.charAt(i);
      if (c == '"' || c == '\\\\') out.append('\\\\').append(c);
      else if (c < 32 || c > 126) {
        String hex = Integer.toHexString(c);
        out.append("\\\\u").append("0000".substring(hex.length())).append(hex);
      } else out.append(c);
    }
    out.append('"');
  }
  static void slOut(StringBuilder out, Object value) {
    if (value == null) out.append("null");
    else if (value instanceof String || value instanceof Character) slText(out, value.toString());
    else if (value instanceof int[]) { List<Object> all = new ArrayList<>(); for (int v : (int[]) value) all.add(v); slOut(out, all); }
    else if (value instanceof long[]) { List<Object> all = new ArrayList<>(); for (long v : (long[]) value) all.add(v); slOut(out, all); }
    else if (value instanceof double[]) { List<Object> all = new ArrayList<>(); for (double v : (double[]) value) all.add(v); slOut(out, all); }
    else if (value instanceof boolean[]) { List<Object> all = new ArrayList<>(); for (boolean v : (boolean[]) value) all.add(v); slOut(out, all); }
    else if (value instanceof char[]) { List<Object> all = new ArrayList<>(); for (char v : (char[]) value) all.add(v); slOut(out, all); }
    else if (value instanceof Object[]) slOut(out, Arrays.asList((Object[]) value));
    else if (value instanceof Collection) {
      out.append('[');
      boolean first = true;
      for (Object item : (Collection<?>) value) { if (!first) out.append(','); first = false; slOut(out, item); }
      out.append(']');
    } else if (value instanceof ListNode) {
      List<Object> all = new ArrayList<>();
      for (ListNode node = (ListNode) value; node != null; node = node.next) {
        all.add(node.val);
        if (all.size() > 10000) throw new IllegalStateException("The returned list has a cycle.");
      }
      slOut(out, all);
    } else if (value instanceof TreeNode) {
      List<Object> all = new ArrayList<>();
      LinkedList<TreeNode> queue = new LinkedList<>();
      queue.add((TreeNode) value);
      while (!queue.isEmpty()) {
        TreeNode node = queue.poll();
        all.add(node == null ? null : (Object) node.val);
        if (node != null) { queue.add(node.left); queue.add(node.right); }
        if (all.size() > 10000) throw new IllegalStateException("The returned tree has a cycle.");
      }
      while (all.get(all.size() - 1) == null) all.remove(all.size() - 1);
      slOut(out, all);
    } else out.append(value);
  }
  interface Call { Object get() throws Throwable; }
  static void slRun(boolean node, Call call) {
    System.out.print((char) 30);
    StringBuilder out = new StringBuilder();
    boolean ok = true;
    try {
      Object value = call.get();
      if (node && value == null) out.append("[]"); else slOut(out, value);
    } catch (Throwable error) {
      ok = false;
      out.setLength(0);
      String name = error.getClass().getName();
      String message = error.getMessage();
      slText(out, name.substring(name.lastIndexOf('.') + 1) + (message == null ? "" : ": " + message));
    }
    System.out.print((char) 31);
    System.out.print(ok ? "1" : "0");
    System.out.print(out);
  }
  public static void main(String[] args) {
`;

const CPP_SUPPORT = `
constexpr long long SL_NULL = LLONG_MIN;
struct ListNode {
  int val; ListNode* next;
  ListNode(int x = 0, ListNode* n = nullptr) : val(x), next(n) {}
};
struct TreeNode {
  int val; TreeNode *left, *right;
  TreeNode(int x = 0, TreeNode* l = nullptr, TreeNode* r = nullptr) : val(x), left(l), right(r) {}
};
inline ListNode* slList(vector<long long> v) {
  ListNode* head = nullptr;
  for (size_t i = v.size(); i-- > 0;) head = new ListNode((int)v[i], head);
  return head;
}
inline TreeNode* slTree(vector<long long> v) {
  if (v.empty()) return nullptr;
  TreeNode* root = new TreeNode((int)v[0]);
  queue<TreeNode*> q; q.push(root);
  for (size_t i = 1; i < v.size() && !q.empty();) {
    TreeNode* node = q.front(); q.pop();
    if (v[i] != SL_NULL) q.push(node->left = new TreeNode((int)v[i]));
    if (++i < v.size()) { if (v[i] != SL_NULL) q.push(node->right = new TreeNode((int)v[i])); ++i; }
  }
  return root;
}
inline void slOut(string& o, bool v) { o += v ? "true" : "false"; }
inline void slOut(string& o, int v) { o += to_string(v); }
inline void slOut(string& o, long v) { o += to_string(v); }
inline void slOut(string& o, long long v) { o += to_string(v); }
inline void slOut(string& o, unsigned v) { o += to_string(v); }
inline void slOut(string& o, unsigned long v) { o += to_string(v); }
inline void slOut(string& o, unsigned long long v) { o += to_string(v); }
inline void slOut(string& o, double v) { char b[40]; snprintf(b, sizeof b, "%.12g", v); o += b; }
inline void slOut(string& o, const string& v) {
  o += '"';
  for (unsigned char c : v) {
    if (c == '"' || c == '\\\\') { o += '\\\\'; o += (char)c; }
    else if (c < 32) { char b[8]; snprintf(b, sizeof b, "\\\\u%04x", c); o += b; }
    else o += (char)c;
  }
  o += '"';
}
inline void slOut(string& o, const char* v) { slOut(o, string(v)); }
inline void slOut(string& o, char v) { slOut(o, string(1, v)); }
template <class A, class B> void slOut(string& o, const pair<A, B>& v) {
  o += '['; slOut(o, v.first); o += ','; slOut(o, v.second); o += ']';
}
template <class T> auto slOut(string& o, const T& v) -> decltype(v.begin(), v.end(), void()) {
  o += '['; bool first = true;
  for (const auto& item : v) {
    if (!first) o += ',';
    first = false;
    slOut(o, (const typename T::value_type&)item);
  }
  o += ']';
}
inline void slStop(const char* why) { printf("%c0\\"%s\\"", 31, why); fflush(stdout); exit(0); }
inline void slOut(string& o, ListNode* v) {
  vector<int> all;
  for (; v; v = v->next) { all.push_back(v->val); if (all.size() > 10000) slStop("The returned list has a cycle."); }
  slOut(o, all);
}
inline void slOut(string& o, TreeNode* v) {
  vector<string> all; queue<TreeNode*> q;
  if (v) q.push(v);
  while (!q.empty()) {
    TreeNode* node = q.front(); q.pop();
    all.push_back(node ? to_string(node->val) : "null");
    if (node) { q.push(node->left); q.push(node->right); }
    if (all.size() > 10000) slStop("The returned tree has a cycle.");
  }
  while (!all.empty() && all.back() == "null") all.pop_back();
  o += '[';
  for (size_t i = 0; i < all.size(); i++) { if (i) o += ','; o += all[i]; }
  o += ']';
}
template <class T> void slShow(const T& value) {
  string out; slOut(out, value);
  cout.flush(); printf("%c1%s", 31, out.c_str()); fflush(stdout);
}
`;

/** A whole program: the learner's code, then one call for each test. */
export function nativeProgram(
  spec: CodeSpec,
  signature: Signature,
  code: string,
  language: NativeLanguage,
): string {
  const { name, params, returns } = signature;
  const calls = spec.tests.map(([args]) => args.map((arg, i) => literal(arg, params[i][1], language)));
  if (language === "java") {
    const user = code.replace(/\bpublic(\s+(?:final\s+)?class\s+Solution\b)/, "      $1");
    const node = typeof returns === "string";
    // One method for each test keeps every method under Java's size limit.
    const tests = calls.map((args, i) => `  static Object slTest${i}() throws Throwable { return new Solution().${name}(${args.join(", ")}); }`);
    const runs = calls.map((_, i) => `    slRun(${node}, () -> slTest${i}());`);
    return `${JAVA_IMPORTS}${user}\n${JAVA_SUPPORT}${runs.join("\n")}\n  }\n${tests.join("\n")}\n}\n`;
  }
  const cases = calls.map((args, i) => {
    const names = args.map((_, k) => `a${k}`);
    const lets = args.map((arg, k) => `auto a${k} = ${arg};`).join(" ");
    return `    case ${i}: { ${lets} slShow(Solution().${name}(${names.join(", ")})); break; }`;
  });
  return `#include <bits/stdc++.h>\nusing namespace std;\n${CPP_SUPPORT}#line 1 "solution.cpp"\n${code}\n#line 1 "tests.cpp"\nint main(int argc, char** argv) {\n  switch (argc > 1 ? atoi(argv[1]) : 0) {\n${cases.join("\n")}\n  }\n}\n`;
}
