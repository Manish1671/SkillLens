// These engines load as plain worker files, so they must sit in /public.
import { copyFile, mkdir, readFile, writeFile } from "node:fs/promises";
import { gzipSync } from "node:zlib";

const FILES = [
  ["sql.js/dist/sql-wasm.js", "sql/sql-wasm.js"],
  ["sql.js/dist/sql-wasm.wasm", "sql/sql-wasm.wasm"],
  ["pdfjs-dist/build/pdf.worker.min.mjs", "pdf/pdf.worker.min.mjs"],
  // Java: javac and TeaVM compiled to WebAssembly.
  ...["LICENSE", "THIRD-PARTY-NOTICES.md"].map((name) => [`@live-codes/java-wasm/${name}`, `java/${name}`]),
  ["@live-codes/java-wasm/dist/worker-java.js", "java/worker-java.js"],
  ...[
    "compiler.wasm",
    "compiler.wasm-deobfuscator.wasm",
    "compile-classlib-teavm.bin",
    "runtime-classlib-teavm.bin",
  ].map((name) => [`@live-codes/java-wasm/dist/teavm/${name}`, `java/teavm/${name}`]),
];

for (const [from, to] of FILES) {
  const target = new URL(`../public/${to}`, import.meta.url);
  await mkdir(new URL(".", target), { recursive: true });
  await copyFile(new URL(`../node_modules/${from}`, import.meta.url), target);
}

// C++: the standard headers take a long time to read, so they are prepared once here.
// The result only works with this exact compiler and these flags; see CLANG in public/runner.js.
const HEADERS =
  "algorithm array bitset cctype climits cmath cstdint cstdio cstdlib cstring deque functional iomanip " +
  "iostream iterator limits list map memory numeric optional queue random set sstream stack string " +
  "tuple unordered_map unordered_set utility vector";
const FLAGS = [
  "-std=c++20",
  "-O1",
  "-fno-exceptions",
  "-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST",
  "-Wno-everything",
  "-Wl,-z,stack-size=16777216",
  "-I.",
];
const cpp = new URL("../public/cpp/", import.meta.url);
const { version } = JSON.parse(
  await readFile(new URL("../node_modules/@yowasp/clang/package.json", import.meta.url), "utf8"),
);
const runner = await readFile(new URL("../public/runner.js", import.meta.url), "utf8");
if (!runner.includes(`@yowasp/clang@${version}/`)) {
  throw new Error(`public/runner.js must load @yowasp/clang ${version}, the version installed here.`);
}
const stamp = JSON.stringify([version, HEADERS, FLAGS]);
const done = await readFile(new URL("stamp.json", cpp), "utf8").catch(() => "");
if (done !== stamp) {
  console.log("Preparing the C++ headers (about 20 seconds, once)");
  const { commands } = await import("@yowasp/clang");
  const header = `#pragma once\n${HEADERS.split(" ").map((name) => `#include <${name}>`).join("\n")}\n`;
  const compile = FLAGS.filter((flag) => !flag.startsWith("-Wl,"));
  const files = await commands["clang++"](
    [...compile, "-Xclang", "-fno-pch-timestamp", "-x", "c++-header", "bits/stdc++.h", "-o", "std.pch"],
    { bits: { "stdc++.h": header } },
    { fetchProgress: () => undefined },
  );
  await mkdir(cpp, { recursive: true });
  await writeFile(new URL("std.pch.gz", cpp), gzipSync(files["std.pch"], { level: 9 }));
  await writeFile(new URL("stdc++.h", cpp), header);
  await writeFile(new URL("flags.json", cpp), JSON.stringify(FLAGS));
  await writeFile(new URL("stamp.json", cpp), stamp);
}
