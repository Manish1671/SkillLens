import { nativeProgram, nativeStarter, signatureOf } from "@/lib/native";
import type { CodeSpec, SqlSpec } from "@/lib/types";

export type Language = "python" | "java" | "cpp" | "javascript";
export type TestResult = { passed: boolean; actual?: string; error?: string; output: string };
export type Table = { name: string; columns: string[]; rows: unknown[][] };
export type SqlResult = {
  passed: boolean;
  problem: string | null;
  columns: string[];
  rows: unknown[][];
  total: number;
};
export type RunStatus = "loading" | "compiling" | "running";

export const LANGUAGE_NAMES: Record<Language | "sql", string> = {
  python: "Python",
  java: "Java",
  cpp: "C++",
  javascript: "JavaScript",
  sql: "SQL",
};

/** Java and C++ are left out when a problem mixes types in one list. */
export function languagesFor(spec: CodeSpec): Language[] {
  return signatureOf(spec) ? ["python", "java", "cpp", "javascript"] : ["python", "javascript"];
}

const RUN_LIMIT_MS = 6000;
// C++ is the largest download, about 27 MB the first time.
const LOAD_LIMIT_MS: Record<Language | "sql", number> = {
  python: 60_000,
  java: 60_000,
  cpp: 240_000,
  javascript: 60_000,
  sql: 60_000,
};
const COMPILE_LIMIT_MS = 30_000;

const NODE_NOTES: Record<"list" | "tree", Record<"python" | "javascript", string>> = {
  list: {
    python: "# ListNode has .val and .next, and is already defined.\n",
    javascript: "// ListNode has .val and .next, and is already defined.\n",
  },
  tree: {
    python: "# TreeNode has .val, .left and .right, and is already defined.\n",
    javascript: "// TreeNode has .val, .left and .right, and is already defined.\n",
  },
};

export function starterCode(spec: CodeSpec, language: Language): string {
  if (language === "java" || language === "cpp") {
    const signature = signatureOf(spec);
    return signature ? nativeStarter(signature, language) : "";
  }
  const names = spec.params.map(([name]) => name).join(", ");
  const kinds = new Set([...spec.params.map(([, kind]) => kind), spec.returns]);
  const notes = (["list", "tree"] as const)
    .filter((kind) => kinds.has(kind))
    .map((kind) => NODE_NOTES[kind][language])
    .join("");
  return language === "python"
    ? `${notes}def ${spec.fn}(${names}):\n    pass\n`
    : `${notes}function ${spec.fn}(${names}) {\n  \n}\n`;
}

export function formatCall(spec: CodeSpec, args: unknown[]): string {
  return args.map((arg, index) => `${spec.params[index][0]} = ${JSON.stringify(arg)}`).join(", ");
}

/** Runs code in a worker that is thrown away if it takes too long. */
export class CodeRunner {
  private worker: Worker | null = null;
  private cancel: (() => void) | null = null;
  private warming: { language: Language; ready: Promise<unknown> } | null = null;

  /** Fetches a language while the learner is still reading the problem. */
  warm(language: Language): void {
    if (this.warming?.language === language) return;
    const starter = {
      python: "def ready():\n    return 1\n",
      javascript: "const ready = () => 1;",
      java: "class Solution { public int ready() { return 1; } }",
      cpp: "class Solution { public: int ready() { return 1; } };",
    }[language];
    const spec: CodeSpec = { fn: "ready", params: [], returns: "json", compare: "exact", tests: [[[], 1]] };
    const ready = this.start(language, starter, spec, () => undefined).catch(() => undefined);
    const job = { language, ready };
    this.warming = job;
    void ready.then(() => {
      if (this.warming === job) this.warming = null;
    });
  }

  async run(
    language: Language,
    code: string,
    spec: CodeSpec,
    onStatus: (status: RunStatus) => void,
  ): Promise<TestResult[]> {
    // Starting now would throw away a download that is under way.
    if (this.warming?.language === language) {
      onStatus("loading");
      await this.warming.ready;
    }
    return this.start(language, code, spec, onStatus);
  }

  private start(
    language: Language,
    code: string,
    spec: CodeSpec,
    onStatus: (status: RunStatus) => void,
  ): Promise<TestResult[]> {
    if (language === "java" || language === "cpp") {
      const signature = signatureOf(spec);
      if (!signature) return Promise.reject(new Error("This problem runs in Python or JavaScript."));
      code = nativeProgram(spec, signature, code, language);
    }
    return this.send({ language, code, spec }, onStatus);
  }

  query(code: string, spec: SqlSpec, onStatus: (status: RunStatus) => void): Promise<SqlResult> {
    return this.send({ language: "sql", code, spec }, onStatus);
  }

  tables(spec: SqlSpec): Promise<Table[]> {
    return this.send({ language: "sql", code: "", spec, tables: true }, () => undefined);
  }

  private send<T>(
    message: { language: Language | "sql"; code: string; spec: unknown; tables?: boolean },
    onStatus: (status: RunStatus) => void,
  ): Promise<T> {
    this.cancel?.();
    const worker = (this.worker ??= new Worker("/runner.js"));
    return new Promise((resolve, reject) => {
      let timer: ReturnType<typeof setTimeout>;
      const finish = (done: () => void) => {
        clearTimeout(timer);
        this.cancel = null;
        done();
      };
      const abort = (reason: string) => {
        this.dispose();
        finish(() => reject(new Error(reason)));
      };
      const limit = (status: RunStatus) => {
        clearTimeout(timer);
        const name = LANGUAGE_NAMES[message.language];
        const reason = {
          loading:
            message.language === "sql"
              ? "The database could not be loaded. Check your connection."
              : `${name} could not be downloaded. Check your connection, or switch to JavaScript.`,
          compiling: `${name} took too long. Look for a loop that never ends, then run it again.`,
          running: "Stopped after 6 seconds. Look for a loop that never ends.",
        }[status];
        const wait = {
          loading: LOAD_LIMIT_MS[message.language],
          compiling: COMPILE_LIMIT_MS,
          running: RUN_LIMIT_MS,
        }[status];
        timer = setTimeout(() => abort(reason), wait);
      };
      this.cancel = () => abort("Stopped.");
      worker.onmessage = ({ data }) => {
        if (data.type === "status") {
          onStatus(data.status);
          limit(data.status);
        } else if (data.type === "result") {
          finish(() => resolve(data.results));
        } else {
          finish(() => reject(new Error(data.message)));
        }
      };
      worker.onerror = () => abort("The code runner could not start.");
      limit("running");
      worker.postMessage(message);
    });
  }

  dispose() {
    this.worker?.terminate();
    this.worker = null;
  }
}

export function runLabel(status: RunStatus | null, language: Language | "sql"): string {
  if (status === "loading") {
    const size = language === "cpp" ? " (about 40 MB, first run only)" : " (first run only)";
    return `Downloading ${LANGUAGE_NAMES[language]}${size}…`;
  }
  if (status === "compiling") return "Compiling…";
  return status === "running" ? "Running…" : "Run tests";
}
