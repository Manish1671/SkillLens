import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { LinkAction } from "@/components/account-links";
import { BatchView, concern } from "@/components/batch";
import { DashboardView } from "@/components/dashboard";
import { InterviewView } from "@/components/interview";
import { MocksView } from "@/components/mocks";
import { PlanView } from "@/components/plan";
import { ProblemView } from "@/components/problem";
import { ProfilesView } from "@/components/profiles";
import { SheetView } from "@/components/sheet";
import { Rich } from "@/components/ui";

const router = { push: vi.fn(), replace: vi.fn(), query: "" };
vi.mock("next/navigation", () => ({
  useRouter: () => router,
  useSearchParams: () => new URLSearchParams(router.query),
  usePathname: () => "/dashboard",
}));

type Handler = (body: unknown) => unknown;
const calls: { key: string; body: unknown }[] = [];

function serve(routes: Record<string, Handler>) {
  calls.length = 0;
  vi.stubGlobal("fetch", async (url: string, init: RequestInit = {}) => {
    const key = `${init.method ?? "GET"} ${url.replace("/api", "")}`;
    const body = init.body ? JSON.parse(String(init.body)) : undefined;
    calls.push({ key, body });
    const handler = routes[key];
    if (!handler) return new Response(JSON.stringify({ detail: `No ${key}` }), { status: 404 });
    const value = handler(body);
    if (value instanceof Response) return value;
    return new Response(JSON.stringify(value), { status: 200 });
  });
}

const line = (key: string, name: string, score: number | null, states: string[]) => ({
  key,
  name,
  score,
  target: 0.6,
  weight: 0.5,
  points: 20,
  points_open: 10,
  proven: 12,
  is_critical: false,
  self_reported: false,
  estimated_count: 0,
  done: states.filter((state) => state === "done").length,
  total: states.length,
  stations: states.map((state, index) => ({
    key: `${key}-${index}`,
    name: `${name} ${index}`,
    state,
    score: state === "open" ? null : 0.6,
    estimated: false,
    href: `/skills/${key}-${index}`,
    solved: null,
    guide: null,
    results: 2,
  })),
});

const task = (id: string, done_at: string | null = null) => ({
  id,
  day: "2026-01-01",
  kind: "solve",
  area: "dsa",
  title: `Task ${id}`,
  detail: "Solve it",
  minutes: 20,
  href: "/practice/two-sum",
  done_at,
  auto_done: false,
});

const dashboard = {
  target: { slug: "product-sde", name: "Product SDE" },
  score: 32.4,
  potential: 40,
  state: "early",
  lines: [line("dsa", "DSA", 0.64, ["done", "started", "open"]), line("core_cs", "Core CS", null, ["open"])],
  gaps: [
    { key: "g", area: "core_cs", title: "Core CS is unmeasured", why: "It decides 25%", fix: "Take a test", href: "/mocks?focus=core_cs", severity: "high", points: 15, current: null, target: 0.6, unit: "%" },
  ],
  actions: [
    { kind: "dsa_problem", title: "Two Sum", why: "Below target", minutes: 15, dimension: "dsa", problem_slug: "two-sum" },
  ],
  history: [],
  activity: {},
  totals: { solved: 120, solved_here: 3, easy: 60, medium: 50, hard: 10, guide: 300, active_days_30: 9, streak: 4, longest_streak: 8 },
  ratings: [{ provider: "codeforces", rating: 1420, best: 1500, guide: 1400, points: [] }],
  week_count: 2,
  weekly_goal: 5,
  accounts: [
    { provider: "codeforces", handle: "x", url: "https://codeforces.com/profile/x", stats: { rating: 1420 }, is_live: true, synced_at: new Date().toISOString() },
  ],
  upcoming: [],
  application_counts: { wishlist: 0, applied: 0, test: 0, interview: 0, offer: 0, rejected: 0 },
  active_assessment: false,
  has_plan: false,
  days_left: null,
  today: [] as ReturnType<typeof task>[],
  reviews_due: 0,
};
const noContests = { "GET /contests": () => ({ items: [], unavailable: [] }) };

beforeEach(() => {
  router.push.mockReset();
  router.replace.mockReset();
  window.scrollTo = vi.fn();
});

describe("dashboard", () => {
  it("says where you are, what is missing and what to do", async () => {
    serve({ "GET /me/dashboard": () => dashboard, ...noContests });
    render(<DashboardView />);
    expect(
      await screen.findByRole("heading", { name: "You're at 32 of 100 for Product SDE" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Core CS is unmeasured/ })).toHaveAttribute("href", "/mocks?focus=core_cs");
    expect(screen.getByRole("link", { name: /Two Sum/ })).toHaveAttribute("href", "/practice/two-sum");
    expect(screen.getByText("1420")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "GitHub" })).toHaveAttribute("href", "/profiles#github");
  });

  it("never tells a new student they are at target", async () => {
    serve({
      "GET /me/dashboard": () => ({ ...dashboard, target: null, score: null, gaps: [], actions: [], accounts: [] }),
      "GET /target-profiles": () => ({ items: [] }),
      ...noContests,
    });
    render(<DashboardView />);
    expect(await screen.findByRole("link", { name: /Answer 20 questions/ })).toHaveAttribute("href", "/mocks");
    expect(screen.queryByText(/You are at target/)).toBeNull();
  });

  it("ticks a planned task, and unticks it if the save fails", async () => {
    let fail = false;
    serve({
      "GET /me/dashboard": () => ({ ...dashboard, has_plan: true, today: [task("t1")] }),
      "PUT /me/plan/tasks/t1": () =>
        fail ? new Response("{}", { status: 500 }) : task("t1", "2026-01-01T10:00:00Z"),
      ...noContests,
    });
    render(<DashboardView />);
    const box = await screen.findByRole("checkbox", { name: "Task t1" });
    fireEvent.click(box);
    await waitFor(() => expect(calls.some((call) => call.key.startsWith("PUT"))).toBe(true));
    expect(screen.getByRole("checkbox", { name: "Task t1" })).toBeChecked();
    fail = true;
    fireEvent.click(screen.getByRole("checkbox", { name: "Task t1" }));
    await waitFor(() => expect(screen.getByRole("checkbox", { name: "Task t1" })).toBeChecked());
  });

  it("refreshes a site that has not been read for a day", async () => {
    const [account] = dashboard.accounts;
    serve({
      "GET /me/dashboard": () => ({ ...dashboard, accounts: [{ ...account, synced_at: "2020-01-01T00:00:00Z" }] }),
      "POST /me/accounts/codeforces/refresh": () => account,
      ...noContests,
    });
    render(<DashboardView />);
    await waitFor(() =>
      expect(calls.filter((call) => call.key === "GET /me/dashboard").length).toBeGreaterThan(1),
    );
    expect(calls.filter((call) => call.key.startsWith("POST"))).toHaveLength(1);
  });

  it("sends a signed-out visitor to sign in", async () => {
    serve({ "GET /me/dashboard": () => new Response("{}", { status: 401 }) });
    render(<DashboardView />);
    await waitFor(() => expect(router.replace).toHaveBeenCalledWith(expect.stringContaining("/login?next=")));
  });
});

const question = (slug: string, extra = {}) => ({
  slug,
  kind: "quiz",
  title: slug,
  difficulty: "easy",
  code_spec: null,
  code: null,
  language: null,
  passed: 0,
  total: 0,
  prompt_md: `Question ${slug}`,
  options: [
    { id: "a", label: "Yes" },
    { id: "b", label: "No" },
  ],
  dimension: "dsa",
  skill_slug: "arrays",
  skill_name: "Arrays",
  selected: null,
  seconds: 5,
  correct: null,
  explanation: null,
  ...extra,
});

describe("assessment", () => {
  it("saves each answer, allows a skip, and ends on the review", async () => {
    const done = {
      id: "1",
      status: "completed",
      title: "Assessment",
      ends_at: null as string | null,
      focus: null,
      completed_at: "2026-01-01T00:00:00Z",
      questions: [question("q1", { selected: "b", correct: "a", explanation: "Because." }), question("q2")],
      sections: [],
      verdict: null,
      company: null,
      skills: [{ skill_slug: "arrays", skill_name: "Arrays", dimension: "dsa", correct: 0, asked: 1 }],
    };
    serve({
      "GET /me/assessment": () => ({
        active: { ...done, status: "active", questions: [question("q1"), question("q2")], skills: [], sections: [], verdict: null, company: null },
        latest: null,
      }),
      "PUT /me/assessment/answer": () => new Response(null, { status: 204 }),
      "POST /me/assessment/finish": () => done,
    });
    render(<MocksView />);
    fireEvent.click(await screen.findByLabelText(/No/));
    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(screen.getByText("Question q2")).toBeInTheDocument();
    const finish = await screen.findByRole("button", { name: "Finish with 1 skipped" });
    await waitFor(() => expect(finish).toBeEnabled());
    fireEvent.click(finish);
    expect(await screen.findByText("0 of 1 correct")).toBeInTheDocument();
    expect(screen.getByText("Because.")).toBeInTheDocument();
    expect(calls.find((call) => call.key.startsWith("PUT"))?.body).toMatchObject({ slug: "q1", option: "b" });
  });

  it("takes an answer back when saving fails", async () => {
    serve({
      "GET /me/assessment": () => ({
        active: { id: "9", status: "active", title: "Assessment", ends_at: null, focus: null, completed_at: null, questions: [question("q9")], skills: [], sections: [], verdict: null, company: null },
        latest: null,
      }),
    });
    render(<MocksView />);
    fireEvent.click(await screen.findByLabelText(/Yes/));
    expect(await screen.findByRole("alert")).toBeInTheDocument();
    await waitFor(() => expect(screen.getByLabelText(/Yes/)).not.toBeChecked());
  });
});

describe("timed mock", () => {
  it("hands in what was answered when time runs out", async () => {
    const active = {
      id: "m",
      status: "active",
      title: "Aptitude sprint",
      ends_at: new Date(Date.now() + 1200).toISOString(),
      focus: null,
      completed_at: null,
      questions: [question("m1", { selected: "a" }), question("m2")],
      skills: [],
      sections: [],
      verdict: null,
      company: null,
    };
    serve({
      "GET /me/assessment": () => ({ active, latest: null }),
      "POST /me/assessment/finish": () => ({ ...active, status: "completed" }),
    });
    render(<MocksView />);
    expect(await screen.findByRole("timer")).toBeInTheDocument();
    await waitFor(
      () => expect(calls.filter((call) => call.key === "POST /me/assessment/finish")).toHaveLength(1),
      { timeout: 4000 },
    );
  });
});

describe("sheet", () => {
  it("marks a problem solved and puts it back if that fails", async () => {
    const row = {
      slug: "two-sum",
      title: "Two Sum",
      difficulty: "easy",
      skill_slug: "arrays",
      skill_name: "Arrays",
      practice_slug: "pair-sum-lookup",
      url: "https://leetcode.com/problems/two-sum/",
      status: "todo",
      note: "",
    };
    serve({ "GET /me/sheet": () => ({ items: [row] }) });
    render(<SheetView />);
    fireEvent.click(await screen.findByRole("button", { name: "Mark Two Sum solved" }));
    expect(screen.getByLabelText("Status of Two Sum")).toHaveValue("solved");
    await waitFor(() => expect(screen.getByLabelText("Status of Two Sum")).toHaveValue("todo"));
  });
});

describe("study plan", () => {
  it("builds from a date, time and days", async () => {
    const empty = { settings: null, days_left: null, phases: [], tasks: [], load: null, done_last_week: 0, planned_last_week: 0 };
    serve({
      "GET /me/plan": () => empty,
      "PUT /me/plan": (body) => ({ ...empty, settings: body, days_left: 30, tasks: [task("a")] }),
    });
    render(<PlanView />);
    fireEvent.click(await screen.findByRole("button", { name: "Sun" }));
    fireEvent.click(screen.getByRole("button", { name: "Mon" }));
    fireEvent.click(screen.getByRole("button", { name: "Build my plan" }));
    expect(await screen.findByRole("heading", { name: "30 days to go" })).toBeInTheDocument();
    expect(calls.find((call) => call.key === "PUT /me/plan")?.body).toMatchObject({
      minutes_per_day: 90,
      study_days: [1, 2, 3, 4, 5, 6],
    });
  });
});

describe("coding profiles", () => {
  it("offers typed numbers only after a site fails", async () => {
    serve({
      "GET /me/dashboard": () => ({ ...dashboard, accounts: [] }),
      "GET /skills": () => [],
      "PUT /me/accounts/leetcode": () =>
        new Response(JSON.stringify({ detail: "LeetCode did not respond." }), { status: 502 }),
    });
    render(<ProfilesView />);
    const [handle] = await screen.findAllByLabelText(/Username or profile link/);
    expect(screen.queryByText("Enter the numbers yourself instead")).toBeNull();
    fireEvent.change(handle, { target: { value: "asha" } });
    fireEvent.click(screen.getAllByRole("button", { name: "Connect" })[0]);
    fireEvent.click(await screen.findByText("Enter the numbers yourself instead"));
    expect(screen.getByLabelText("Solved")).toBeInTheDocument();
  });
});

describe("coming back to an assessment", () => {
  it("shows the answers saved since the first visit", async () => {
    let selected: string | null = null;
    serve({
      "GET /me/assessment": () => ({
        active: { id: "5", status: "active", title: "Assessment", ends_at: null, focus: null, completed_at: null, questions: [question("q5", { selected })], skills: [], sections: [], verdict: null, company: null },
        latest: null,
      }),
    });
    const first = render(<MocksView />);
    expect(await screen.findByLabelText(/Yes/)).not.toBeChecked();
    first.unmount();
    selected = "a";
    render(<MocksView />);
    expect(await screen.findByLabelText(/Yes/)).toBeChecked();
  });
});

describe("quiz problem", () => {
  it("submits the choice and explains the answer", async () => {
    const attempt = { id: "att", status: "in_progress", is_correct: null, hints_used_count: 0 };
    let submitted = false;
    serve({
      "GET /problems/joins": () => ({
        id: "p1",
        slug: "joins",
        title: "Left joins",
        difficulty: "easy",
        estimated_minutes: 2,
        activity_kind: "quiz",
        topic: { slug: "sql", name: "SQL", sort_order: 1 },
        skills: [],
        learner_state: null,
        prompt_md: "Does `LEFT JOIN` keep unmatched rows?",
        hint_count: 0,
        options: question("x").options,
        code_spec: null,
      }),
      "POST /attempts": () => attempt,
      "GET /attempts/att": () => ({
        attempt,
        events: [],
        available_hints: [],
        review: submitted
          ? { selected_option: "a", correct_option: "a", explanation: "It fills them with NULL.", solution_md: null }
          : null,
      }),
      "POST /attempts/att/submit": () => {
        submitted = true;
        return { ...attempt, status: "submitted", is_correct: true, assessment: null };
      },
    });
    render(<ProblemView slug="joins" />);
    fireEvent.click(await screen.findByLabelText(/Yes/));
    fireEvent.click(screen.getByRole("button", { name: "Check answer" }));
    expect(await screen.findByText("It fills them with NULL.")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Correct" })).toBeInTheDocument();
  });
});

describe("interview", () => {
  it("saves a rating and stays on the same question", async () => {
    const item = (slug: string) => ({
      slug,
      category: "hr",
      question: `Ask ${slug}`,
      looking_for: "x",
      tips: [],
      answer_text: "",
      rating: null,
      practice_count: 0,
      coach_score: null,
    });
    serve({
      "GET /me/interview": () => ({ categories: [{ key: "hr", name: "HR" }], questions: [item("one"), item("two")] }),
      "PUT /me/interview/one": () => ({ ...item("one"), rating: 4, practice_count: 1 }),
    });
    router.query = "topic=hr";
    render(<InterviewView />);
    router.query = "";
    fireEvent.click(await screen.findByRole("button", { name: "Good" }));
    await waitFor(() => expect(screen.getByRole("button", { name: "Good" })).toHaveAttribute("aria-pressed", "true"));
    expect(screen.getByRole("heading", { name: "Ask one" })).toBeInTheDocument();
  });
});

const session = (turns: object[], extra: object = {}) => ({
  id: "s1",
  topic: "hr",
  status: "active",
  use_ai: false,
  turns,
  question: 1,
  questions: 5,
  score: null,
  completed_at: null,
  ...extra,
});
const turn = (question: string, extra: object = {}) => ({
  kind: "main",
  category: "hr",
  question,
  looking_for: "",
  answer: "",
  seconds: 0,
  feedback: null,
  ...extra,
});
const feedback = { source: "rules", strengths: ["Good length."], improve: ["Add one number."], better: "", ratings: null, score: null, notice: null };

describe("mock interview", () => {
  const lobby = { ai_available: true, ai_left: 5, active: null, latest: null, history: [] };

  it("sends nothing to the AI unless that button is chosen", async () => {
    serve({
      "GET /me/coach": () => lobby,
      "GET /me/projects": () => ({ items: [], check_options: [] }),
      "POST /me/coach": () => session([turn("Tell me about yourself")]),
    });
    render(<InterviewView />);
    expect(await screen.findByText(/sent to Anthropic/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Start without AI" }));
    expect(await screen.findByRole("heading", { name: "Tell me about yourself" })).toBeInTheDocument();
    expect(calls.find((call) => call.key === "POST /me/coach")?.body).toMatchObject({ use_ai: false, topic: "mixed" });
  });

  it("shows feedback before moving to the follow-up", async () => {
    serve({
      "GET /me/coach": () => ({ ...lobby, active: session([turn("Why us?")]) }),
      "POST /me/coach/answer": () =>
        session([
          turn("Why us?", { answer: "Because", feedback }),
          turn("What was the result?", { kind: "follow_up" }),
        ]),
    });
    render(<InterviewView />);
    const send = await screen.findByRole("button", { name: "Give this answer" });
    expect(send).toBeDisabled();
    fireEvent.change(screen.getByRole("textbox"), { target: { value: "Because" } });
    fireEvent.click(send);
    expect(await screen.findByText("Add one number.")).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "What was the result?" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Hear the follow-up" }));
    expect(screen.getByRole("heading", { name: "What was the result?" })).toBeInTheDocument();
    expect(screen.getByRole("textbox")).toHaveValue("");
    expect(calls.find((call) => call.key.endsWith("/answer"))?.body).toEqual({ turn: 0, answer: "Because", seconds: 0, spoken: false });
  });
});

describe("ending a mock interview early", () => {
  it("shows the result when the last question was never answered", async () => {
    const answered = turn("Why us?", { answer: "Because", feedback });
    const done = session([answered], { status: "completed", completed_at: "2026-01-01T00:00:00Z" });
    let ended = false;
    serve({
      "GET /me/coach": () => ({
        ai_available: false,
        ai_left: 0,
        active: ended ? null : session([answered, turn("What was the result?", { kind: "follow_up" })]),
        latest: ended ? done : null,
        history: [],
      }),
      "GET /me/projects": () => ({ items: [], check_options: [] }),
      "POST /me/coach/finish": () => {
        ended = true;
        return done;
      },
    });
    vi.stubGlobal("confirm", () => true);
    render(<InterviewView />);
    fireEvent.click(await screen.findByRole("button", { name: "End" }));
    expect(await screen.findByRole("heading", { name: "Your last interview" })).toBeInTheDocument();
    expect(screen.getByText("Add one number.")).toBeInTheDocument();
  });
});

describe("batches", () => {
  it("says who will see what before joining", async () => {
    const list = { owned: [], joined: [] };
    serve({
      "GET /me/cohorts": () => list,
      "POST /me/cohorts/preview": () => ({ name: "CSE 2027", college: "ABC", owner_name: "R. Iyer" }),
      "POST /me/cohorts/join": () => ({
        owned: [],
        joined: [{ id: "c", name: "CSE 2027", college: "ABC", owner_name: "R. Iyer", roll_number: "7", joined_at: "2026-01-01" }],
      }),
    });
    // jsdom has no modal dialogs.
    HTMLDialogElement.prototype.showModal ??= function (this: HTMLDialogElement) {
      this.open = true;
    };
    render(<BatchView />);
    fireEvent.click(await screen.findByRole("button", { name: "Join with a code" }));
    fireEvent.change(screen.getByLabelText(/Batch code/), { target: { value: "ABCD2345" } });
    fireEvent.click(screen.getByRole("button", { name: "Find it" }));
    expect(await screen.findByText("R. Iyer")).toBeInTheDocument();
    expect(calls.some((call) => call.key.endsWith("/join"))).toBe(false);
    fireEvent.click(screen.getByRole("button", { name: "Join and share this" }));
    expect(await screen.findByRole("button", { name: "Leave" })).toBeInTheDocument();
  });

  it("points out who needs help", () => {
    const now = Date.parse("2026-03-20T00:00:00Z");
    const row = { id: "1", name: "A", roll_number: "", score: 70, proven: 50, areas: {}, as_of: "2026-03-19", last_practice: "2026-03-19", tests: 1 };
    expect(concern(row, now)).toBeNull();
    expect(concern({ ...row, score: null }, now)).toBe("Not started");
    expect(concern({ ...row, last_practice: "2026-03-01" }, now)).toBe("Gone quiet");
    expect(concern({ ...row, score: 20 }, now)).toBe("Low score");
  });
});

describe("links from emails", () => {
  it("takes the secret out of the address and only acts on a click", async () => {
    window.history.replaceState(null, "", "/verify#secret-token-123");
    serve({ "POST /auth/verify": () => ({ message: "ok" }) });
    render(<LinkAction kind="verify" />);
    const confirm = await screen.findByRole("button", { name: "Confirm email" });
    expect(window.location.hash).toBe("");
    expect(calls).toHaveLength(0);
    fireEvent.click(confirm);
    expect(await screen.findByText("Your email is confirmed")).toBeInTheDocument();
    expect(calls[0].body).toEqual({ token: "secret-token-123" });
  });
});

describe("Rich", () => {
  it("renders code and emphasis, and never raw HTML", () => {
    const { container } = render(<Rich text={"Use `a * b * c` **now**, 2 * 3 * 4\n\n<img src=x>"} />);
    expect(container.querySelector("code")).toHaveTextContent("a * b * c");
    expect(container.querySelector("strong")).toHaveTextContent("now");
    expect(container.querySelector("em")).toBeNull();
    expect(container.querySelector("img")).toBeNull();
  });
});
