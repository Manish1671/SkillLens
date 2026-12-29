export type User = {
  id: string;
  email: string;
  display_name: string;
  created_at: string;
  email_verified: boolean;
};
/** What this server is set up to do. */
export type SiteOptions = { email: boolean; ai: boolean };
export type Difficulty = "easy" | "medium" | "hard";
export type AreaKey = "dsa" | "core_cs" | "aptitude" | "projects" | "interview" | "profile";
export type Topic = { slug: string; name: string; sort_order: number };
export type SkillLink = { slug: string; name: string; is_primary: boolean };
export type Option = { id: string; label: string };
export type CheckOption = { key: string; label: string };

export type CodeSpec = {
  fn: string;
  params: [string, "json" | "list" | "tree"][];
  returns: "json" | "list" | "tree";
  compare: "exact" | "sets";
  tests: [unknown[], unknown][];
};

/** Exercises graded by comparing the rows a query returns. */
export type SqlSpec = {
  language: "sql";
  setup: string;
  columns: string[];
  rows: unknown[][];
  ordered: boolean;
};

export type LearnerState = { attempted: boolean; solved: boolean; in_progress: boolean };

export type ProblemItem = {
  id: string;
  slug: string;
  title: string;
  difficulty: Difficulty;
  estimated_minutes: number;
  activity_kind: "coding" | "quiz";
  topic: Topic;
  skills: SkillLink[];
  learner_state: LearnerState | null;
};

export type Problem = ProblemItem & {
  prompt_md: string;
  hint_count: number;
  options: Option[] | null;
  code_spec: CodeSpec | SqlSpec | null;
};

export type ProblemList = { items: ProblemItem[]; next_cursor: string | null; has_more: boolean };

export type Attempt = {
  id: string;
  status: "in_progress" | "submitted" | "abandoned";
  is_correct: boolean | null;
  hints_used_count: number;
};

export type AttemptDetail = {
  attempt: Attempt;
  events: { event_type: string; payload: { hint_id?: string }; hint_body_md: string | null }[];
  available_hints: { id: string; ordinal: number }[];
  review: {
    selected_option: string | null;
    correct_option: string | null;
    explanation: string | null;
    solution_md: string | null;
  } | null;
};

export type MasteryDelta = {
  skill_slug: string;
  skill_name: string;
  previous_score: string | null;
  new_score: string | null;
  status: "assessed" | "insufficient";
};

export type SubmitResult = Attempt & {
  assessment: {
    mastery_deltas: MasteryDelta[];
    recommendation: {
      recommendation: { problem: { slug: string; title: string } } | null;
    } | null;
  } | null;
};

export type Skill = {
  slug: string;
  name: string;
  description: string;
  topic_slug: string | null;
  sort_order: number;
};

export type SkillDetail = Skill & {
  prerequisites: Skill[];
  dependents: Skill[];
  linked_problems: Omit<ProblemItem, "id" | "topic" | "skills" | "learner_state">[];
};

export type Mastery = {
  skill_slug: string;
  skill_name: string;
  score: string | null;
  confidence: string;
  status: "assessed" | "insufficient";
  evidence_count: number;
  last_attempt_at: string | null;
};

export type MasteryDetail = Mastery & {
  evidence_timeline: {
    id: string;
    polarity: "positive" | "negative" | "neutral";
    summary_text: string;
    created_at: string;
  }[];
  snapshots: { score: string; computed_at: string }[];
};

export type Target = { slug: string; name: string; description: string };

export type ProviderKey =
  | "github"
  | "leetcode"
  | "codeforces"
  | "codechef"
  | "hackerrank"
  | "geeksforgeeks";

export type Repo = {
  name: string;
  url: string;
  description: string;
  language: string | null;
  stars: number;
  homepage: string;
};

export type AccountStats = {
  rating?: number | null;
  max_rating?: number | null;
  rank?: string | null;
  solved?: number;
  easy?: number;
  medium?: number;
  hard?: number;
  contests?: number;
  top_percent?: number | null;
  streak?: number;
  repos?: number;
  stars?: number;
  followers?: number;
  active_repos_90d?: number;
  languages?: string[];
  language_counts?: Record<string, number>;
  top_repos?: Repo[];
  topics?: Record<string, number>;
  activity?: Record<string, number>;
  rating_history?: [string, number][];
  recent?: { title: string; slug?: string; url?: string; day?: string }[];
  badges?: { name: string; stars: number; solved?: number }[] | string[];
  coding_score?: number;
  institute_rank?: number | null;
  /** The site was unreachable, so these numbers were typed in. */
  manual?: boolean;
};

export type Account = {
  provider: ProviderKey;
  handle: string;
  url: string;
  stats: AccountStats;
  is_live: boolean;
  synced_at: string | null;
};

export type StopState = "done" | "started" | "open";

export type Station = {
  key: string;
  name: string;
  state: StopState;
  score: number | null;
  estimated: boolean;
  href: string;
  solved: number | null;
  guide: number | null;
  results: number;
};

export type AreaLine = {
  key: AreaKey;
  name: string;
  score: number | null;
  target: number | null;
  weight: number;
  points: number;
  points_open: number;
  /** The part of `points` backed by answers marked here, tests or AI-scored interviews. */
  proven: number;
  is_critical: boolean;
  self_reported: boolean;
  estimated_count: number;
  done: number;
  total: number;
  stations: Station[];
};

export type Gap = {
  key: string;
  area: string;
  title: string;
  why: string;
  fix: string;
  href: string;
  severity: "high" | "medium" | "low";
  points: number;
  current: number | null;
  target: number | null;
  unit: string;
};

export type Totals = {
  solved: number;
  solved_here: number;
  easy: number;
  medium: number;
  hard: number;
  guide: number;
  active_days_30: number;
  streak: number;
  longest_streak: number;
};

export type RatingLine = {
  provider: ProviderKey;
  rating: number;
  best: number | null;
  guide: number | null;
  points: [string, number][];
};

export type PlanTask = {
  id: string;
  day: string;
  kind: string;
  /** "all" for a mock test, which covers several areas. */
  area: AreaKey | "all";
  title: string;
  detail: string;
  minutes: number;
  href: string;
  done_at: string | null;
  auto_done: boolean;
};

export type Action = {
  kind: string;
  title: string;
  why: string;
  minutes: number;
  dimension: AreaKey;
  problem_slug: string | null;
};

export type ApplicationStatus = "wishlist" | "applied" | "test" | "interview" | "offer" | "rejected";

export type ApplicationFields = {
  company: string;
  role: string;
  status: ApplicationStatus;
  next_step: string;
  next_date: string | null;
  link: string;
  package: string;
  notes: string;
  rounds: Round[];
};

export type RoundResult = "waiting" | "cleared" | "rejected";
export type Round = {
  id: string;
  name: string;
  result: RoundResult;
  day: string | null;
  /** The learner's score when the round was added. Set by the server. */
  score?: number | null;
};

export type Application = ApplicationFields & { id: string; updated_at: string };

export type Picture = {
  target: { slug: string; name: string } | null;
  score: number | null;
  proven: number;
  potential: number;
  lines: AreaLine[];
  gaps: Gap[];
  totals: Totals;
  ratings: RatingLine[];
};

export type Dashboard = Picture & {
  state: string;
  actions: Action[];
  history: { day: string; score: number; proven: number | null }[];
  activity: Record<string, Record<string, number>>;
  week_count: number;
  weekly_goal: number;
  accounts: Account[];
  upcoming: Application[];
  application_counts: Record<ApplicationStatus, number>;
  active_assessment: boolean;
  has_plan: boolean;
  days_left: number | null;
  today: PlanTask[];
  reviews_due: number;
};

export type Analysis = Picture & {
  strengths: { title: string; detail: string }[];
  connected: boolean;
};

export type PlanSettings = { target_date: string; minutes_per_day: number; study_days: number[] };

export type Plan = {
  settings: PlanSettings | null;
  days_left: number | null;
  phases: { key: string; name: string; goal: string; start: string; end: string }[];
  tasks: PlanTask[];
  load: { needed_hours: number; available_hours: number } | null;
  done_last_week: number;
  planned_last_week: number;
};

export type SheetStatus = "todo" | "solved" | "revise";
export type SheetRow = {
  slug: string;
  title: string;
  difficulty: Difficulty;
  skill_slug: string;
  skill_name: string;
  practice_slug: string;
  url: string;
  status: SheetStatus;
  note: string;
};

export type Review = {
  id: string;
  kind: string;
  title: string;
  skill_name: string;
  difficulty: Difficulty;
  href: string;
  due_on: string;
  interval_days: number;
  lapses: number;
};
export type ReviewList = { due: Review[]; later: Review[] };

export type Mock = {
  key: string;
  name: string;
  minutes: number;
  summary: string;
  company: string | null;
  sections: { kind: "quiz" | "coding"; dimension: AreaKey; count: number; cutoff: number }[];
};
export type Verdict = "likely" | "close" | "not_yet";
export type MockResult = {
  id: string;
  kind: string;
  title: string;
  completed_at: string;
  correct: number;
  asked: number;
  answered: number;
  seconds: number;
  verdict: Verdict | null;
  areas: Partial<Record<AreaKey, [number, number]>>;
};
export type MockList = { mocks: Mock[]; history: MockResult[] };

export type Company = {
  slug: string;
  name: string;
  kind: string;
  summary: string;
  fit: number;
  measured: number;
  total: number;
  rounds: { name: string; detail: string }[];
  skills: {
    key: string;
    area: AreaKey;
    name: string;
    weight: number;
    score: number | null;
    estimated: boolean;
    href: string;
  }[];
  tips: string[];
  tracked: boolean;
};

export type Lesson = {
  skill_slug: string;
  idea: string;
  when: string[];
  code: string;
  language: string;
  cost: string;
  pitfalls: string[];
  asked: string[];
  parts: { title: string; text: string; code: string | null }[];
  example: { ask: string; steps: string[]; answer: string };
  check: { question: string; answer: string }[];
  minutes: number;
  link: { label: string; url: string } | null;
};

export type Contest = { site: string; name: string; url: string; starts_at: string; minutes: number };

export type ProfileFields = {
  headline: string;
  college: string;
  degree: string;
  graduation_year: number | null;
  linkedin_url: string;
  resume_url: string;
  resume_checks: string[];
  weekly_goal: number;
};

export type Notifications = { weekly_email: boolean; reminder_email: boolean };
export type Profile = ProfileFields & Notifications & { resume_check_options: CheckOption[] };

export type WeeklyReport = {
  start: string;
  end: string;
  score: number | null;
  proven: number;
  change: number | null;
  active_days: number;
  solved: number;
  planned: number;
  done: number;
  interviews: number;
  tests: { title: string; percent: number; verdict: "likely" | "close" | "not_yet" | null }[];
  focus: Gap[];
  reviews_due: number;
};

export type CoachTopic = "mixed" | "hr" | "project" | "technical" | "design";
export type CoachFeedback = {
  source: "ai" | "rules";
  strengths: string[];
  improve: string[];
  better: string;
  ratings: Record<"content" | "structure" | "clarity", number> | null;
  score: number | null;
  notice: string | null;
};
export type CoachTurn = {
  kind: "main" | "follow_up";
  category: string;
  question: string;
  looking_for: string;
  answer: string;
  seconds: number;
  feedback: CoachFeedback | null;
};
export type CoachSession = {
  id: string;
  topic: CoachTopic;
  status: "active" | "completed";
  use_ai: boolean;
  turns: CoachTurn[];
  question: number;
  questions: number;
  score: number | null;
  completed_at: string | null;
};
export type Coach = {
  ai_available: boolean;
  ai_left: number;
  active: CoachSession | null;
  latest: CoachSession | null;
  history: { id: string; topic: CoachTopic; score: number | null; completed_at: string }[];
};

export type OwnedCohort = {
  id: string;
  name: string;
  college: string;
  join_code: string;
  members: number;
};
export type CohortPreview = { name: string; college: string; owner_name: string };
export type JoinedCohort = CohortPreview & { id: string; roll_number: string; joined_at: string };
export type CohortList = { owned: OwnedCohort[]; joined: JoinedCohort[] };
export type CohortMember = {
  id: string;
  name: string;
  roll_number: string;
  score: number | null;
  proven: number | null;
  areas: Partial<Record<AreaKey, number | null>>;
  as_of: string | null;
  last_practice: string | null;
  tests: number;
};
export type CohortReport = OwnedCohort & { rows: CohortMember[] };

export type ProjectFields = {
  name: string;
  summary: string;
  tech: string[];
  repo_url: string;
  live_url: string;
  checks: string[];
};

export type Project = ProjectFields & { id: string; score: number };
export type ProjectList = { items: Project[]; check_options: CheckOption[] };

export type InterviewQuestion = {
  slug: string;
  category: string;
  question: string;
  looking_for: string;
  tips: string[];
  answer_text: string;
  rating: number | null;
  practice_count: number;
  coach_score: number | null;
};

export type InterviewData = {
  categories: { key: string; name: string }[];
  questions: InterviewQuestion[];
};

export type AssessmentQuestion = {
  slug: string;
  kind: "quiz" | "coding";
  title: string;
  difficulty: Difficulty;
  code_spec: CodeSpec | SqlSpec | null;
  code: string | null;
  language: "python" | "java" | "cpp" | "javascript" | "sql" | null;
  passed: number;
  total: number;
  prompt_md: string;
  options: Option[];
  dimension: AreaKey;
  skill_slug: string;
  skill_name: string;
  selected: string | null;
  seconds: number;
  correct: string | null;
  explanation: string | null;
};

export type Assessment = {
  id: string;
  status: "active" | "completed" | "abandoned";
  kind: string;
  title: string;
  focus: AreaKey | null;
  created_at: string;
  ends_at: string | null;
  completed_at: string | null;
  questions: AssessmentQuestion[];
  skills: {
    skill_slug: string;
    skill_name: string;
    dimension: AreaKey;
    correct: number;
    asked: number;
  }[];
  sections: { kind: "quiz" | "coding"; dimension: AreaKey; marks: number; total: number; cutoff: number }[];
  verdict: Verdict | null;
  company: string | null;
};

export type AssessmentState = { active: Assessment | null; latest: Assessment | null };
