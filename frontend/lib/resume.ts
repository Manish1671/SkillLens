/** Resume checks that run entirely in the browser. Nothing here sends the text anywhere. */

export type CheckStatus = "good" | "warn" | "bad";
export type ResumeCheck = {
  key: string;
  title: string;
  status: CheckStatus;
  detail: string;
  examples?: string[];
};
export type ResumeReport = {
  checks: ResumeCheck[];
  bullets: string[];
  words: number;
  keywords: { found: string[]; missing: string[] };
};

const VERBS = new Set(
  `achieved added analysed analyzed architected assembled automated benchmarked boosted built
  centralised centralized collaborated completed conceptualized configured consolidated containerised
  containerized contributed converted coordinated created cut debugged decreased delivered deployed
  designed detected developed devised diagnosed directed documented drove eliminated enabled engineered
  enhanced ensured established evaluated executed expanded extracted fixed founded generated guided
  handled headed hosted identified implemented improved increased initiated integrated introduced
  investigated launched led leveraged maintained managed mentored migrated modelled modeled modernised
  modernized monitored negotiated optimised optimized orchestrated organised organized owned parsed
  participated performed pioneered planned prepared presented prioritised prioritized processed produced
  profiled programmed proposed prototyped provided published ran ranked raised rebuilt redesigned reduced
  refactored released removed replaced researched resolved restructured reviewed revamped rewrote saved
  scaled scheduled scraped secured served shipped simplified simulated solved spearheaded
  standardised standardized streamlined strengthened structured supervised taught tested trained
  transformed tuned unified upgraded used validated visualised visualized volunteered won wrote`.split(/\s+/),
);

const WEAK: [RegExp, string][] = [
  [/\bresponsible for\b/i, "responsible for"],
  [/\bworked on\b/i, "worked on"],
  [/\bhelped (?:to|with|in)?\b/i, "helped"],
  [/\bassisted (?:in|with)\b/i, "assisted with"],
  [/\binvolved in\b/i, "involved in"],
  [/\bfamiliar with\b/i, "familiar with"],
  [/\bbasic knowledge\b/i, "basic knowledge"],
  [/\bhard[- ]?working\b/i, "hardworking"],
  [/\bteam player\b/i, "team player"],
  [/\bquick learner\b/i, "quick learner"],
  [/\bpassionate\b/i, "passionate"],
  [/\bvarious\b/i, "various"],
];

const SECTIONS: [string, RegExp][] = [
  ["Education", /^\W*(education|academic|qualification)/im],
  ["Skills", /^\W*((technical |core |key )?skills|technologies|tech stack|languages (and|&))/im],
  ["Projects", /^\W*((academic|personal|key|selected|relevant) )?projects?\b/im],
  ["Experience", /^\W*((work|professional|industry|relevant) )?(experience|internships?|employment)/im],
];

/** Terms worth matching, with the other ways people write them. */
const TERMS: Record<string, RegExp> = Object.fromEntries(
  (
    [
      ["Java", "java(?!script)"],
      ["Python"],
      ["C++", "c\\+\\+"],
      ["C#", "c#"],
      ["JavaScript", "javascript|\\bjs\\b"],
      ["TypeScript"],
      ["Go", "golang|\\bgo(?=\\s*(?:,|\\||/|\\)|$))"],
      ["Kotlin"],
      ["SQL", "sql"],
      ["PostgreSQL", "postgres(?:ql)?"],
      ["MySQL"],
      ["MongoDB", "mongo(?:db)?"],
      ["Redis"],
      ["React", "react(?:\\.?js)?(?! native)"],
      ["Next.js", "next\\.?js"],
      ["Node.js", "node\\.?js|node"],
      ["Express", "express(?:\\.?js)?"],
      ["Angular"],
      ["Vue", "vue(?:\\.?js)?"],
      ["Spring Boot", "spring(?: ?boot)?"],
      ["Django"],
      ["Flask"],
      ["FastAPI"],
      ["REST API", "rest(?:ful)?(?: apis?)?|\\bapis?\\b"],
      ["GraphQL"],
      ["Microservices", "micro-?services?"],
      ["Docker"],
      ["Kubernetes", "kubernetes|k8s"],
      ["AWS", "aws|amazon web services"],
      ["Azure"],
      ["GCP", "gcp|google cloud"],
      ["CI/CD", "ci ?/ ?cd|github actions|jenkins"],
      ["Git", "git(?:hub|lab)?"],
      ["Linux", "linux|unix"],
      ["Kafka"],
      ["Testing", "unit test(?:s|ing)?|testing|junit|pytest|jest"],
      ["Data structures", "data structures?|dsa"],
      ["Algorithms", "algorithms?|dsa"],
      ["OOP", "oops?|object[- ]oriented"],
      ["DBMS", "dbms|databases?"],
      ["Operating systems", "operating systems?"],
      ["Computer networks", "computer networks?|networking"],
      ["System design", "system design|distributed systems?|scalab(?:le|ility)"],
      ["Machine learning", "machine learning|\\bml\\b"],
      ["Deep learning", "deep learning|neural networks?"],
      ["TensorFlow"],
      ["PyTorch"],
      ["Pandas"],
      ["Excel"],
      ["Power BI", "power ?bi"],
      ["Tableau"],
      ["HTML", "html5?"],
      ["CSS", "css3?|tailwind|bootstrap"],
      ["Android"],
      ["Agile", "agile|scrum"],
      ["Communication", "communicat\\w+|presented"],
      ["Problem solving", "problem[- ]solving"],
    ] as [string, string?][]
  ).map(([name, pattern]) => [
    name,
    new RegExp(`(?<![a-z0-9])(?:${pattern ?? name.replace(/[.+*?^${}()|[\]\\]/g, "\\$&")})(?![a-z0-9+#])`, "im"),
  ]),
);

const BY_TARGET: Record<string, string[]> = {
  "product-sde": ["Data structures", "Algorithms", "OOP", "DBMS", "Operating systems", "SQL", "Git", "REST API", "System design", "Testing"],
  "service-sde": ["Java", "Python", "SQL", "OOP", "DBMS", "Data structures", "HTML", "Git", "Communication", "Problem solving"],
  "startup-fullstack": ["JavaScript", "TypeScript", "React", "Node.js", "REST API", "PostgreSQL", "Docker", "AWS", "Git", "Testing"],
};

const BULLET = /^\s*(?:[•●▪◦‣∙·○■□➢➤\-–—*]|\uf0b7|\u25aa)\s*/;
const EMAIL = /[\w.+-]+@[\w-]+\.[\w.-]+/;
const PHONE = /(?:\+?\d{1,3}[\s-]?)?(?:\d[\s-]?){10}/;

/** Bullets as written. A wrapped line is joined to the bullet above it. */
export function findBullets(text: string): string[] {
  const bullets: string[] = [];
  let open = false;
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line) {
      open = false;
    } else if (BULLET.test(line)) {
      bullets.push(line.replace(BULLET, "").trim());
      open = true;
    } else if (open && /^[a-z0-9(%]/.test(line)) {
      bullets[bullets.length - 1] += ` ${line}`;
    } else {
      open = false;
    }
  }
  return bullets.filter((bullet) => bullet.split(/\s+/).length >= 4);
}

const startsWithVerb = (bullet: string) =>
  VERBS.has(bullet.split(/\s+/)[0].toLowerCase().replace(/[^a-z]/g, ""));
// Years, versions such as "Python 3" and dates do not count as results.
const hasNumber = (bullet: string) =>
  /\d/.test(bullet.replace(/\b(?:19|20)\d{2}\b/g, "").replace(/\b[A-Za-z]+ ?\d(?:\.\d+)*\b(?!\s*(?:%|x|k))/g, ""));

const rate = (share: number, good: number, warn: number): CheckStatus =>
  share >= good ? "good" : share >= warn ? "warn" : "bad";

export function termsIn(text: string): string[] {
  return Object.keys(TERMS).filter((name) => TERMS[name].test(text));
}

export function checkResume(
  text: string,
  options: { target?: string; job?: string; pages?: number } = {},
): ResumeReport {
  const words = text.split(/\s+/).filter(Boolean).length;
  const bullets = findBullets(text);
  const checks: ResumeCheck[] = [];
  const add = (key: string, title: string, status: CheckStatus, detail: string, examples?: string[]) =>
    checks.push({ key, title, status, detail, examples: examples?.length ? examples.slice(0, 3) : undefined });

  const contacts: [string, boolean][] = [
    ["email", EMAIL.test(text)],
    ["phone number", PHONE.test(text)],
    ["LinkedIn", /linkedin/i.test(text)],
    ["GitHub", /github/i.test(text)],
  ];
  const lost = contacts.filter(([, present]) => !present).map(([name]) => name);
  add(
    "contact",
    "Contact details",
    lost.includes("email") || lost.includes("phone number") ? "bad" : lost.length ? "warn" : "good",
    lost.length ? `Missing: ${lost.join(", ")}.` : "Email, phone, LinkedIn and GitHub are all there.",
  );

  const absent = SECTIONS.filter(([, pattern]) => !pattern.test(text)).map(([name]) => name);
  const vital = absent.filter((name) => name !== "Experience");
  add(
    "sections",
    "Sections",
    vital.length ? "bad" : absent.length ? "warn" : "good",
    vital.length
      ? `No heading found for ${vital.join(", ")}. Screening software looks for these exact words.`
      : absent.length
        ? "No experience section. That is fine for freshers; add internships if you have any."
        : "Education, skills, projects and experience all have clear headings.",
  );

  const long = options.pages ? options.pages > 1 : words > 700;
  add(
    "length",
    "Length",
    long ? "warn" : words < 180 ? "bad" : "good",
    long
      ? `${options.pages ? `${options.pages} pages` : `${words} words`}. Freshers should fit on one page.`
      : words < 180
        ? `Only ${words} words. Describe what you built and what came of it.`
        : `${words} words. About right for one page.`,
  );

  if (bullets.length < 4) {
    add("bullets", "Bullet points", "bad", `Found ${bullets.length}. Use 2 to 4 bullets for each project and job.`);
  } else {
    const plain = bullets.filter((bullet) => !startsWithVerb(bullet));
    add(
      "verbs",
      "Bullets start with a verb",
      rate(1 - plain.length / bullets.length, 0.75, 0.5),
      `${bullets.length - plain.length} of ${bullets.length} do. Start with what you did: built, reduced, designed.`,
      plain,
    );
    const flat = bullets.filter((bullet) => !hasNumber(bullet));
    add(
      "numbers",
      "Results with numbers",
      rate(1 - flat.length / bullets.length, 0.5, 0.25),
      `${bullets.length - flat.length} of ${bullets.length} bullets have a number. Aim for half: users, speed, accuracy, size.`,
      flat,
    );
    const heavy = bullets.filter((bullet) => bullet.split(/\s+/).length > 32);
    add(
      "bullet-length",
      "Bullets are easy to scan",
      heavy.length ? "warn" : "good",
      heavy.length ? `${heavy.length} run past two lines. Split them or cut words.` : "None runs past two lines.",
      heavy.map((bullet) => `${bullet.split(/\s+/).slice(0, 14).join(" ")}…`),
    );
  }

  const weak = WEAK.filter(([pattern]) => pattern.test(text)).map(([, label]) => label);
  add(
    "weak",
    "Strong wording",
    weak.length > 2 ? "bad" : weak.length ? "warn" : "good",
    weak.length ? "These phrases say little. Name what you did instead." : "No filler phrases found.",
    weak,
  );
  const personal = text.match(/\b(I|me|my|I'm|I've)\b/g)?.length ?? 0;
  add(
    "person",
    "No “I” or “my”",
    personal > 1 ? "warn" : "good",
    personal > 1 ? `Used ${personal} times. Resumes leave these out.` : "Written the usual way, without I or my.",
  );

  const wanted = options.job?.trim()
    ? termsIn(options.job)
    : (BY_TARGET[options.target ?? ""] ?? BY_TARGET["product-sde"]);
  const present = new Set(termsIn(text));
  const found = wanted.filter((term) => present.has(term));
  const missing = wanted.filter((term) => !present.has(term));
  if (wanted.length) {
    add(
      "keywords",
      options.job?.trim() ? "Matches the job description" : "Keywords for your target",
      rate(found.length / wanted.length, 0.7, 0.4),
      `${found.length} of ${wanted.length} found. Add the missing ones only if you can answer questions on them.`,
    );
  }
  return { checks, bullets, words, keywords: { found, missing } };
}

/** The text of a PDF, line by line, plus its page count. */
export async function readPdf(file: File): Promise<{ text: string; pages: number }> {
  const pdf = await import("pdfjs-dist");
  pdf.GlobalWorkerOptions.workerSrc = "/pdf/pdf.worker.min.mjs";
  const task = pdf.getDocument({ data: new Uint8Array(await file.arrayBuffer()) });
  const document = await task.promise;
  const lines: string[] = [];
  for (let number = 1; number <= document.numPages; number += 1) {
    const content = await (await document.getPage(number)).getTextContent();
    let line = "";
    let height: number | null = null;
    for (const item of content.items) {
      if (!("str" in item)) continue;
      const y = item.transform[5] as number;
      // Some files never mark line ends, so a change of height counts as one too.
      if (height !== null && Math.abs(y - height) > 3 && item.str.trim()) {
        lines.push(line);
        line = "";
      }
      if (item.str.trim()) height = y;
      line += item.str;
    }
    lines.push(line, "");
  }
  const pages = document.numPages;
  await task.destroy();
  return { text: lines.map((line) => line.replace(/\s+/g, " ").trim()).join("\n"), pages };
}
