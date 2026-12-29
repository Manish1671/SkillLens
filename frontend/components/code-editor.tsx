"use client";

import { cpp } from "@codemirror/lang-cpp";
import { java } from "@codemirror/lang-java";
import { javascript } from "@codemirror/lang-javascript";
import { python } from "@codemirror/lang-python";
import { sql, SQLite } from "@codemirror/lang-sql";
import CodeMirror, { EditorView } from "@uiw/react-codemirror";
import { useSyncExternalStore } from "react";

import type { Language } from "@/lib/runner";

function watchTheme(onChange: () => void) {
  const observer = new MutationObserver(onChange);
  observer.observe(document.documentElement, { attributeFilter: ["data-theme"] });
  return () => observer.disconnect();
}

const EXTENSIONS = {
  python: python(),
  java: java(),
  cpp: cpp(),
  javascript: javascript(),
  sql: [sql({ dialect: SQLite }), EditorView.lineWrapping],
};
const LABEL = EditorView.contentAttributes.of({
  "aria-label": "Your code. Press Escape, then Tab, to leave the editor.",
});

export default function CodeEditor({
  language,
  value,
  onChange,
}: {
  language: Language | "sql";
  value: string;
  onChange: (value: string) => void;
}) {
  const theme = useSyncExternalStore(
    watchTheme,
    () => (document.documentElement.dataset.theme === "dark" ? "dark" : "light"),
    () => "light" as const,
  );
  return (
    <CodeMirror
      value={value}
      onChange={onChange}
      theme={theme}
      extensions={[EXTENSIONS[language], LABEL]}
      minHeight={language === "sql" ? "12rem" : "var(--editor-min, 22rem)"}
      maxHeight="max(38rem, var(--editor-min, 0rem))"
      basicSetup={{ tabSize: language === "javascript" || language === "sql" ? 2 : 4, foldGutter: false }}
      className="text-[15px] sm:text-sm"
    />
  );
}
