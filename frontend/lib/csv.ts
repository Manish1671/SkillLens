/** Spreadsheets run cells that start with these, so a name like "=1+1" is made plain text. */
const RISKY = /^[=+\-@\t\r]/;

export function toCsv(rows: (string | number | null)[][]): string {
  return rows
    .map((row) =>
      row
        .map((cell) => {
          if (typeof cell === "number") return String(cell);
          const text = RISKY.test(cell ?? "") ? `'${cell}` : (cell ?? "");
          return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
        })
        .join(","),
    )
    .join("\r\n");
}

export function download(name: string, text: string): void {
  // The mark at the start makes Excel read names in any script correctly.
  const url = URL.createObjectURL(new Blob(["\uFEFF" + text], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
