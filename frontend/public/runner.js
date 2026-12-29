/*
 * Runs a learner's solution against test cases inside a Web Worker, so an endless
 * loop can be stopped without freezing the page. Nothing is sent to a server.
 * Message in:  { language: "javascript" | "python" | "java" | "cpp" | "sql", code, spec, tables? }
 * For Java and C++, `code` is the whole program built by lib/native.ts.
 * Messages out: { type: "status" | "result" | "error", ... }
 */
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.29.0/full/";
const OUTPUT_LIMIT = 4000;
let pyodide = null;
let sqlite = null;

class ListNode {
  constructor(val = 0, next = null) {
    this.val = val;
    this.next = next;
  }
}

class TreeNode {
  constructor(val = 0, left = null, right = null) {
    this.val = val;
    this.left = left;
    this.right = right;
  }
}

const NODE_LIMIT = 10000;

function toList(values) {
  return values.reduceRight((next, value) => new ListNode(value, next), null);
}

function fromList(head) {
  const out = [];
  for (let node = head; node; node = node.next) {
    out.push(node.val);
    if (out.length > NODE_LIMIT) throw new Error("The returned list has a cycle.");
  }
  return out;
}

function toTree(values) {
  if (!values.length) return null;
  const root = new TreeNode(values[0]);
  const queue = [root];
  let index = 1;
  while (queue.length && index < values.length) {
    const node = queue.shift();
    for (const side of ["left", "right"]) {
      const value = values[index++];
      if (value !== null && value !== undefined) {
        node[side] = new TreeNode(value);
        queue.push(node[side]);
      }
    }
  }
  return root;
}

function fromTree(root) {
  const out = [];
  const queue = [root];
  while (queue.length) {
    const node = queue.shift();
    out.push(node ? node.val : null);
    if (node) queue.push(node.left, node.right);
    if (out.length > NODE_LIMIT) throw new Error("The returned tree has a cycle.");
  }
  while (out.length && out[out.length - 1] === null) out.pop();
  return out;
}

const DECODE = { json: (v) => v, list: toList, tree: toTree };
const ENCODE = { json: (v) => v, list: fromList, tree: fromTree };

function canonical(value, unordered) {
  if (Array.isArray(value)) {
    const items = value.map((item) => canonical(item, unordered));
    return `[${(unordered ? items.sort() : items).join(",")}]`;
  }
  if (value === undefined) return "undefined";
  return Object.is(value, -0) ? "0" : JSON.stringify(value);
}

function same(actual, expected, spec) {
  const unordered = spec.compare === "sets";
  return canonical(actual, unordered) === canonical(expected, unordered);
}

function clip(text) {
  return text.length > OUTPUT_LIMIT ? `${text.slice(0, OUTPUT_LIMIT)}\n…` : text;
}

function runJavaScript(code, spec) {
  let output = "";
  const show = (value) => (typeof value === "string" ? value : JSON.stringify(value));
  const log = (...args) => {
    if (output.length <= OUTPUT_LIMIT) output += `${args.map(show).join(" ")}\n`;
  };
  const solution = new Function(
    "ListNode",
    "TreeNode",
    "console",
    `"use strict";\n${code}\nreturn typeof ${spec.fn} === "function" ? ${spec.fn} : null;`,
  )(ListNode, TreeNode, { log, info: log, warn: log, error: log });
  if (!solution) throw new Error(`Define a function called ${spec.fn}.`);
  return spec.tests.map(([args, expected]) => {
    output = "";
    try {
      const inputs = structuredClone(args).map((arg, i) => DECODE[spec.params[i][1]](arg));
      const actual = ENCODE[spec.returns](solution(...inputs));
      return {
        passed: same(actual, expected, spec),
        actual: canonical(actual, false),
        output: clip(output),
      };
    } catch (error) {
      return { passed: false, error: String(error), output: clip(output) };
    }
  });
}

const PYTHON_HARNESS = `
import contextlib, io, json, traceback
from collections import deque

class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def _to_list(values):
    head = None
    for value in reversed(values):
        head = ListNode(value, head)
    return head

def _from_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
        if len(out) > ${NODE_LIMIT}:
            raise ValueError("The returned list has a cycle.")
    return out

def _to_tree(values):
    if not values:
        return None
    root = TreeNode(values[0])
    queue, rest = deque([root]), deque(values[1:])
    while queue and rest:
        node = queue.popleft()
        for side in ("left", "right"):
            if rest:
                value = rest.popleft()
                if value is not None:
                    setattr(node, side, TreeNode(value))
                    queue.append(getattr(node, side))
    return root

def _from_tree(root):
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        out.append(node.val if node else None)
        if node:
            queue.extend([node.left, node.right])
        if len(out) > ${NODE_LIMIT}:
            raise ValueError("The returned tree has a cycle.")
    while out and out[-1] is None:
        out.pop()
    return out

_same = lambda value: value
_decode = {"json": _same, "list": _to_list, "tree": _to_tree}
_encode = {"json": _same, "list": _from_list, "tree": _from_tree}

def _run(code, spec_json):
    spec = json.loads(spec_json)
    scope = {"ListNode": ListNode, "TreeNode": TreeNode, "__name__": "solution"}
    try:
        exec(compile("from typing import *\\n" + code, "solution.py", "exec"), scope)
    except Exception as error:
        line = getattr(error, "lineno", None)
        where = f" (line {line - 1})" if line else ""
        return json.dumps({"fatal": f"{type(error).__name__}: {getattr(error, 'msg', error)}{where}"})
    solution = scope.get(spec["fn"])
    if not callable(solution):
        return json.dumps({"fatal": f"Define a function called {spec['fn']}."})
    results = []
    for args, _ in spec["tests"]:
        printed = io.StringIO()
        try:
            inputs = [_decode[kind](arg) for arg, (_, kind) in zip(args, spec["params"])]
            with contextlib.redirect_stdout(printed):
                value = _encode[spec["returns"]](solution(*inputs))
            row = {"actual": json.loads(json.dumps(value))}
        except Exception as error:
            frames = [f for f in traceback.extract_tb(error.__traceback__) if f.filename == "solution.py"]
            where = f" (line {frames[-1].lineno - 1})" if frames else ""
            row = {"error": f"{type(error).__name__}: {error}{where}"}
        results.append({**row, "output": printed.getvalue()[:${OUTPUT_LIMIT}]})
    return json.dumps({"results": results})
`;

async function runPython(code, spec) {
  if (!pyodide) {
    self.postMessage({ type: "status", status: "loading" });
    importScripts(`${PYODIDE}pyodide.js`);
    pyodide = await self.loadPyodide({ indexURL: PYODIDE });
    pyodide.runPython(PYTHON_HARNESS);
  }
  self.postMessage({ type: "status", status: "running" });
  const reply = JSON.parse(pyodide.globals.get("_run")(code, JSON.stringify(spec)));
  if (reply.fatal) throw new Error(reply.fatal);
  return reply.results.map((row, index) => {
    if (row.error) return { passed: false, error: row.error, output: row.output };
    return {
      passed: same(row.actual, spec.tests[index][1], spec),
      actual: canonical(row.actual, false),
      output: row.output,
    };
  });
}

/* Java and C++ print, for each test: 0x1E, anything the learner prints, 0x1F, "1" or "0", JSON. */
function readRun(text, test, spec) {
  const [output, reply] = text.split("\x1f");
  if (reply === undefined) return null;
  const value = JSON.parse(reply.slice(1));
  if (reply[0] === "0") return { passed: false, error: value, output: clip(output) };
  const actual = value === null && spec.returns !== "json" ? [] : value;
  return {
    passed: same(actual, test[1], spec),
    actual: canonical(actual, false),
    output: clip(output),
  };
}

const COMPILE_LIMIT = 1500;
const compileError = (text) =>
  new Error(text.length > COMPILE_LIMIT ? `${text.slice(0, COMPILE_LIMIT)}\n…` : text);

/* The Java engine is written as a worker of its own. It is loaded into this one, and its
   message handlers are kept apart from ours, because not every browser allows nested workers. */
let java = null;
let javaReady = false;

async function askJava(message) {
  const post = self.postMessage;
  try {
    return await new Promise((resolve, reject) => {
      self.postMessage = (data) => {
        if (data.type !== "progress") resolve(data);
      };
      java({ data: message }).catch(reject);
    });
  } finally {
    self.postMessage = post;
  }
}

/* Some mistakes stop the program itself, so Java cannot name them. The browser can. */
function javaCrash(message) {
  if (/out of bounds/i.test(message)) return "Stopped: an index outside the array.";
  if (/null/i.test(message)) return "Stopped: something was null when it was used.";
  if (/cast/i.test(message)) return "Stopped: a value was cast to the wrong type.";
  if (/stack|recursion/i.test(message)) return "Stopped: the recursion never ends or goes too deep.";
  const last = message.trim().split("\n").pop();
  return `The program crashed${last ? `: ${last}` : ". Look for an index outside an array, or a null value."}`;
}

async function runJava(program, spec) {
  if (!javaReady) {
    self.postMessage({ type: "status", status: "loading" });
    if (!java) {
      const ours = self.onmessage;
      importScripts("/java/worker-java.js");
      java = self.onmessage;
      self.onmessage = ours;
    }
    const base = new URL("/java/teavm/", self.location.origin).href;
    const reply = await askJava({ cmd: "init", baseUrl: base });
    if (reply.type === "init-error") {
      throw new Error(
        "Java could not start. It needs a recent browser: Chrome 119, Firefox 120, Safari 18.2 or later.",
      );
    }
    javaReady = true;
  }
  self.postMessage({ type: "status", status: "compiling" });
  // The engine compiles and runs in one step. It starts the program when it calls this.
  const { instantiate } = WebAssembly;
  const post = self.postMessage.bind(self);
  WebAssembly.instantiate = (...args) => {
    post({ type: "status", status: "running" });
    return instantiate.apply(WebAssembly, args);
  };
  const reply = await askJava({ cmd: "run", source: program, mainClass: "Main" }).finally(() => {
    WebAssembly.instantiate = instantiate;
  });
  // A crash inside the compiler leaves it unusable, so the next run starts a new one.
  if (reply.compileMs === undefined) javaReady = false;
  if (!javaReady) {
    throw new Error("The Java compiler stopped. Look for a sum it can work out early, such as 1 / 0.");
  }
  const parts = (reply.stdout || "").split("\x1e").slice(1);
  if (!parts.length) {
    const lines = (reply.stderr || reply.error || "The program did not start.")
      .replaceAll("Main.java:", "Line ")
      .split("\n")
      .filter((line) => !/^Line \d+: .*unchecked|deprecat/.test(line));
    throw compileError(lines.join("\n"));
  }
  return spec.tests.map((test, index) => {
    const found = parts[index] === undefined ? null : readRun(parts[index], test, spec);
    if (found) return found;
    const crashed = parts[index] !== undefined;
    return {
      passed: false,
      error: crashed
        ? javaCrash(reply.stderr || "")
        : "Not run, because an earlier test crashed.",
      output: crashed ? clip(parts[index]) : "",
    };
  });
}

/* clang compiled to WebAssembly. About 27 MB the first time, then kept by the browser. */
const CLANG = "https://cdn.jsdelivr.net/npm/@yowasp/clang@22.0.0-git20695-13/gen/bundle.js";
let clang = null;

async function loadClang() {
  const [{ commands, Exit }, header, pch] = await Promise.all([
    import(CLANG),
    fetch("/cpp/stdc++.h").then((file) => file.text()),
    fetch("/cpp/std.pch.gz").then((file) => {
      if (!file.ok) throw new Error("The C++ headers could not be loaded.");
      return new Response(file.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
    }),
  ]);
  const flags = await fetch("/cpp/flags.json").then((file) => file.json());
  const quiet = { stdout: null, stderr: null, fetchProgress: () => undefined };
  // Asking for the version downloads the compiler itself.
  await Promise.resolve(commands["clang++"](["--version"], {}, quiet)).catch(() => undefined);
  return { commands, Exit, header, pch: new Uint8Array(pch), flags };
}

class ProgramExit extends Error {}

/** The few system calls a console program needs: print, read arguments, exit. */
async function runWasm(module, args, onText) {
  let memory;
  const view = () => new DataView(memory.buffer);
  const encoded = args.map((arg) => new TextEncoder().encode(`${arg}\0`));
  const strings = (list) => (pointers, buffer) => {
    let at = buffer;
    list.forEach((bytes, index) => {
      view().setUint32(pointers + index * 4, at, true);
      new Uint8Array(memory.buffer).set(bytes, at);
      at += bytes.length;
    });
    return 0;
  };
  const sizes = (list) => (count, size) => {
    view().setUint32(count, list.length, true);
    view().setUint32(size, list.reduce((sum, bytes) => sum + bytes.length, 0), true);
    return 0;
  };
  const known = {
    args_get: strings(encoded),
    args_sizes_get: sizes(encoded),
    environ_get: strings([]),
    environ_sizes_get: sizes([]),
    clock_time_get: (_id, _precision, at) => {
      view().setBigUint64(at, BigInt(Date.now()) * 1000000n, true);
      return 0;
    },
    random_get: (at, length) => {
      crypto.getRandomValues(new Uint8Array(memory.buffer, at, length));
      return 0;
    },
    fd_read: (_fd, _vectors, _count, read) => {
      view().setUint32(read, 0, true);
      return 0;
    },
    fd_write: (fd, vectors, count, written) => {
      let total = 0;
      for (let i = 0; i < count; i++) {
        const start = view().getUint32(vectors + i * 8, true);
        const length = view().getUint32(vectors + i * 8 + 4, true);
        if (fd === 1) onText(new Uint8Array(memory.buffer.slice(start, start + length)));
        total += length;
      }
      view().setUint32(written, total, true);
      return 0;
    },
    fd_fdstat_get: (fd, at) => {
      if (fd > 2) return 8;
      new Uint8Array(memory.buffer, at, 24).fill(0);
      view().setUint8(at, 2);
      return 0;
    },
    proc_exit: () => {
      throw new ProgramExit();
    },
  };
  const imports = {};
  for (const { module: from, name } of WebAssembly.Module.imports(module)) {
    (imports[from] ??= {})[name] = known[name] ?? (() => 8);
  }
  const { exports } = await WebAssembly.instantiate(module, imports);
  memory = exports.memory;
  try {
    exports._start();
  } catch (error) {
    if (!(error instanceof ProgramExit)) throw error;
  }
}

const CRASHES = [
  [/divide by zero/, "Divided by zero."],
  [/unreachable/, "Stopped: an index outside the container, an empty container, or a missing return."],
  [/out of bounds/, "Read or wrote outside memory. Check for a null pointer or a bad index."],
  [/call stack|recursion/i, "Too many nested calls. Check that the recursion stops."],
];

async function runCpp(program, spec) {
  if (!clang) {
    self.postMessage({ type: "status", status: "loading" });
    clang = await loadClang();
  }
  self.postMessage({ type: "status", status: "compiling" });
  let messages = "";
  const decoder = new TextDecoder();
  const files = {
    "main.cpp": program,
    "std.pch": clang.pch,
    bits: { "stdc++.h": clang.header },
  };
  let built;
  try {
    built = await clang.commands["clang++"](
      [...clang.flags, "-include-pch", "std.pch", "main.cpp", "-o", "main.wasm"],
      files,
      {
        stdout: null,
        stderr: (bytes) => {
          if (bytes) messages += decoder.decode(bytes, { stream: true });
        },
        fetchProgress: () => undefined,
      },
    );
  } catch (error) {
    if (!(error instanceof clang.Exit)) throw error;
    throw compileError(messages.replaceAll("solution.cpp:", "Line ").trim());
  }
  const compiled = await WebAssembly.compile(built["main.wasm"]);
  self.postMessage({ type: "status", status: "running" });
  const results = [];
  for (const [index, test] of spec.tests.entries()) {
    const chunks = [];
    let size = 0;
    const text = async () => new Blob(chunks).text();
    try {
      await runWasm(compiled, ["main", String(index)], (bytes) => {
        // Keep the first part, and always the last write, which holds the answer.
        if (size < 200000 || bytes[0] === 31) chunks.push(bytes);
        size += bytes.length;
      });
      results.push(
        readRun(await text(), test, spec) ?? {
          passed: false,
          error: "The program ended before returning a value.",
          output: clip(await text()),
        },
      );
    } catch (error) {
      const reason = String(error?.message ?? error);
      const known = CRASHES.find(([pattern]) => pattern.test(reason));
      results.push({ passed: false, error: known ? known[1] : reason, output: clip(await text()) });
    }
  }
  return results;
}

const CELL = (value) => (typeof value === "number" ? Number(value.toFixed(6)) : value);

/** With `tables`, returns what is in the database. Otherwise runs and grades the query. */
async function runSql(code, spec, tables) {
  if (!sqlite) {
    self.postMessage({ type: "status", status: "loading" });
    importScripts("/sql/sql-wasm.js");
    sqlite = await self.initSqlJs({ locateFile: (file) => `/sql/${file}` });
  }
  self.postMessage({ type: "status", status: "running" });
  const db = new sqlite.Database();
  try {
    db.run(spec.setup);
    if (tables) {
      const names = db.exec("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY rowid");
      return (names[0]?.values ?? []).map(([name]) => {
        const [found] = db.exec(`SELECT * FROM "${name}"`);
        return { name, columns: found?.columns ?? [], rows: found?.values ?? [] };
      });
    }
    const found = db.exec(code).at(-1);
    // SQLite returns nothing at all for an empty result.
    const columns = found?.columns ?? [];
    const rows = (found?.values ?? []).map((row) => row.map(CELL));
    const shape = (list) => {
      const lines = list.map((row) => JSON.stringify(row.map(CELL)));
      return JSON.stringify(spec.ordered ? lines : lines.sort());
    };
    let problem = null;
    if (!found) problem = "Your query returned no rows.";
    else if (columns.length !== spec.columns.length) {
      problem = `Return ${spec.columns.length} column${spec.columns.length === 1 ? "" : "s"}: ${spec.columns.join(", ")}.`;
    } else if (rows.length !== spec.rows.length) {
      problem = `You returned ${rows.length} rows. The answer has ${spec.rows.length}.`;
    } else if (shape(rows) !== shape(spec.rows)) {
      problem = spec.ordered
        ? "The rows differ, or are in a different order."
        : "The number of rows is right, but some values differ.";
    }
    return { passed: !problem, problem, columns, rows: rows.slice(0, 100), total: rows.length };
  } finally {
    db.close();
  }
}

self.onmessage = async ({ data }) => {
  try {
    if (data.language === "sql") {
      const results = await runSql(data.code, data.spec, data.tables);
      self.postMessage({ type: "result", results });
      return;
    }
    if (data.language === "javascript") self.postMessage({ type: "status", status: "running" });
    const run = { python: runPython, java: runJava, cpp: runCpp, javascript: runJavaScript };
    self.postMessage({ type: "result", results: await run[data.language](data.code, data.spec) });
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    self.postMessage({ type: "error", message });
  }
};
