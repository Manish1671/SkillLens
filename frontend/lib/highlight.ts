export type Token = { text: string; kind?: "comment" | "string" | "keyword" | "number" | "call" };

const WORDS = {
  python:
    "and as assert break class continue def del elif else except finally for from if import in is lambda nonlocal not or pass raise return try while with yield None True False self",
  sql: "select from where group by having order limit offset join left right inner outer full cross on as and or not in is null like between exists union all distinct case when then else end insert into values update set delete create table index primary key foreign references begin commit rollback with over partition desc asc rows preceding current row check unique default constraint isolation level transaction",
};
// Groups in order: comment, string, number, word.
const RULES = {
  python: /(#[^\n]*)|([frb]?"""[\s\S]*?"""|[frb]?"(?:\\.|[^"\\\n])*"|[frb]?'(?:\\.|[^'\\\n])*')|(\b\d[\d_.]*\b)|([A-Za-z_]\w*)/g,
  sql: /(--[^\n]*)|('(?:''|[^'])*')|(\b\d[\d.]*\b)|([A-Za-z_]\w*)/g,
};
const SETS = { python: new Set(WORDS.python.split(" ")), sql: new Set(WORDS.sql.split(" ")) };

/** Split code into coloured parts. Only the two languages lessons use; anything else stays plain. */
export function highlight(code: string, language: string): Token[] {
  if (language !== "python" && language !== "sql") return [{ text: code }];
  const tokens: Token[] = [];
  let at = 0;
  for (const match of code.matchAll(RULES[language])) {
    const [text, comment, string, number, word] = match;
    const end = match.index + text.length;
    let kind: Token["kind"];
    if (comment) kind = "comment";
    else if (string) kind = "string";
    else if (number) kind = "number";
    else if (SETS[language].has(language === "sql" ? word.toLowerCase() : word)) kind = "keyword";
    else if (code[end] === "(") kind = "call";
    if (!kind) continue;
    if (match.index > at) tokens.push({ text: code.slice(at, match.index) });
    tokens.push({ text, kind });
    at = end;
  }
  if (at < code.length) tokens.push({ text: code.slice(at) });
  return tokens;
}
