"use client";

import { ArrowRight, Check, Mic, Sparkles, Square, Volume2, VolumeX } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { Roundel } from "@/components/brand";
import { Badge, ErrorNote, PageState, Section } from "@/components/ui";
import { Waves } from "@/components/waves";
import { api } from "@/lib/api";
import { clock, plural, shortDate } from "@/lib/format";
import type { Coach, CoachFeedback, CoachSession, CoachTopic, CoachTurn, ProjectList } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const TOPICS: { key: CoachTopic; name: string; note: string; area: string }[] = [
  { key: "mixed", name: "Full interview", note: "HR, technical and project questions", area: "interview" },
  { key: "hr", name: "HR round", note: "Teamwork, conflict, why us", area: "profile" },
  { key: "technical", name: "Technical", note: "Core CS, explained out loud", area: "core_cs" },
  { key: "project", name: "Your project", note: "What you built, and why that way", area: "projects" },
  { key: "design", name: "Design", note: "Small systems, big trade-offs", area: "dsa" },
];
const TOPIC_NAME = Object.fromEntries(TOPICS.map((topic) => [topic.key, topic.name]));
const RATING_NAMES = { content: "Content", structure: "Structure", clarity: "Clarity" } as const;
const MAX_ANSWER = 6000;

// Speech recognition

type Recognition = {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: (event: { resultIndex: number; results: ArrayLike<ArrayLike<{ transcript: string }> & { isFinal: boolean }> }) => void;
  onend: () => void;
  onerror: (event: { error: string }) => void;
  start: () => void;
  abort: () => void;
  stop: () => void;
};

function recogniser(): (new () => Recognition) | null {
  if (typeof window === "undefined") return null;
  const source = window as unknown as Record<string, (new () => Recognition) | undefined>;
  return source.SpeechRecognition ?? source.webkitSpeechRecognition ?? null;
}

const join = (before: string, more: string) => [before.trim(), more.trim()].filter(Boolean).join(" ");

/** Turns speech into text in the answer box, and counts how long you spoke. */
function useDictation(onText: (text: string) => void) {
  const [listening, setListening] = useState(false);
  const [live, setLive] = useState("");
  const [seconds, setSeconds] = useState(0);
  const [note, setNote] = useState<string | null>(null);
  const [voice, setVoice] = useState<MediaStream | null>(null);
  const current = useRef<Recognition | null>(null);
  const wanted = useRef(false);
  const write = useRef(onText);
  write.current = onText;

  useEffect(() => {
    if (!listening) return;
    const timer = setInterval(() => setSeconds((value) => value + 1), 1000);
    return () => clearInterval(timer);
  }, [listening]);
  useEffect(() => () => voice?.getTracks().forEach((track) => track.stop()), [voice]);
  useEffect(
    () => () => {
      wanted.current = false;
      current.current?.abort();
    },
    [],
  );

  function stop() {
    wanted.current = false;
    current.current?.stop();
    setListening(false);
    setVoice(null);
  }

  async function start() {
    const Engine = recogniser();
    if (!Engine) return;
    setNote(null);
    window.speechSynthesis?.cancel();
    const engine = new Engine();
    engine.lang = "en-IN";
    engine.continuous = true;
    engine.interimResults = true;
    engine.onresult = (event) => {
      let unfinished = "";
      for (let index = event.resultIndex; index < event.results.length; index += 1) {
        const result = event.results[index];
        if (result.isFinal) write.current(result[0].transcript);
        else unfinished += result[0].transcript;
      }
      setLive(unfinished);
    };
    engine.onerror = ({ error }) => {
      // A pause is normal in an answer. `onend` starts listening again.
      if (error === "no-speech" || error === "aborted") return;
      setNote(
        error === "not-allowed"
          ? "The microphone is blocked. Allow it in your browser, or type your answer."
          : "Speech to text stopped working. You can type your answer.",
      );
      stop();
    };
    engine.onend = () => {
      setLive("");
      if (!wanted.current) return;
      try {
        engine.start();
      } catch {
        stop();
      }
    };
    current.current = engine;
    wanted.current = true;
    try {
      engine.start();
    } catch {
      wanted.current = false;
      setNote("Speech to text could not start. You can type your answer.");
      return;
    }
    setListening(true);
    // Phones let only one thing use the microphone, so the moving bars are for computers.
    if (window.matchMedia("(pointer: fine)").matches) {
      const stream = await navigator.mediaDevices?.getUserMedia({ audio: true }).catch(() => null);
      if (stream && wanted.current) setVoice(stream);
      else stream?.getTracks().forEach((track) => track.stop());
    }
  }

  return { listening, live, seconds, note, voice, start, stop };
}

/** Reads the question aloud with a voice that is on this device. */
function speak(text: string) {
  const engine = window.speechSynthesis;
  if (!engine) return;
  engine.cancel();
  const speech = new SpeechSynthesisUtterance(text);
  const voices = engine.getVoices().filter((item) => item.localService && item.lang.startsWith("en"));
  speech.voice = voices.find((item) => item.lang === "en-IN") ?? voices[0] ?? null;
  engine.speak(speech);
}

// Feedback

function Feedback({ feedback }: { feedback: CoachFeedback }) {
  return (
    <div className="space-y-4">
      {feedback.ratings ? (
        <dl className="grid grid-cols-3 gap-3">
          {(Object.keys(RATING_NAMES) as (keyof typeof RATING_NAMES)[]).map((key) => (
            <div key={key}>
              <dt className="text-sm text-muted">{RATING_NAMES[key]}</dt>
              <dd className="font-display text-2xl font-black tabular-nums">
                {feedback.ratings![key]}
                <span className="text-base text-muted">/5</span>
              </dd>
              <span className="mt-1 flex gap-0.5" aria-hidden="true">
                {[1, 2, 3, 4, 5].map((step) => (
                  <span
                    key={step}
                    className={`h-1.5 flex-1 rounded-full ${step <= feedback.ratings![key] ? "bg-tone" : "bg-sunken"}`}
                  />
                ))}
              </span>
            </div>
          ))}
        </dl>
      ) : null}
      {feedback.notice ? <p className="text-sm text-warn">{feedback.notice}</p> : null}
      {feedback.strengths.length ? (
        <div>
          <h4 className="font-sans text-sm font-medium tracking-normal text-muted">What worked</h4>
          <ul className="mt-1 space-y-1.5">
            {feedback.strengths.map((line) => (
              <li key={line} className="flex gap-2">
                <Check className="mt-1 h-4 w-4 shrink-0 text-good" aria-hidden="true" />
                {line}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      {feedback.improve.length ? (
        <div>
          <h4 className="font-sans text-sm font-medium tracking-normal text-muted">Change this next time</h4>
          <ul className="mt-1 space-y-1.5">
            {feedback.improve.map((line) => (
              <li key={line} className="flex gap-2">
                <ArrowRight className="mt-1 h-4 w-4 shrink-0 text-warn" aria-hidden="true" />
                {line}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      {feedback.better ? (
        <div className="rounded-lg bg-sunken px-4 py-3">
          <h4 className="font-sans text-sm font-medium tracking-normal text-muted">A stronger way to say it</h4>
          <p className="mt-1">{feedback.better}</p>
        </div>
      ) : null}
      <p className="text-xs text-muted">
        {feedback.source === "ai"
          ? "Written by AI. It can be wrong, so check facts it gives you."
          : "From a checklist: length, pace, structure and numbers. It cannot judge whether you are right."}
      </p>
    </div>
  );
}

// Taking part

function Answer({
  session,
  index,
  aloud,
  onAnswered,
}: {
  session: CoachSession;
  index: number;
  aloud: boolean;
  onAnswered: (next: CoachSession) => void;
}) {
  const turn = session.turns[index];
  const [text, setText] = useState("");
  const { busy, error, run } = useAction();
  const mic = useDictation((more) => setText((before) => join(before, more).slice(0, MAX_ANSWER)));
  const canDictate = recogniser() !== null;

  useEffect(() => {
    if (aloud) speak(turn.question);
    return () => window.speechSynthesis?.cancel();
  }, [aloud, turn.question]);

  function send() {
    const answer = join(text, mic.live);
    mic.stop();
    void run(async () => {
      onAnswered(
        await api<CoachSession>("/me/coach/answer", {
          method: "POST",
          body: { turn: index, answer, seconds: Math.min(mic.seconds, 1800), spoken: mic.seconds > 0 },
        }),
      );
    });
  }

  return (
    <>
      <div className="mt-6 flex flex-wrap items-center gap-3">
        {canDictate ? (
          <button
            type="button"
            className={`btn ${mic.listening ? "btn-secondary" : "btn-primary"}`}
            disabled={busy}
            onClick={() => (mic.listening ? mic.stop() : void mic.start())}
          >
            {mic.listening ? <Square /> : <Mic />}
            {mic.listening ? "Stop" : text ? "Keep talking" : "Answer out loud"}
          </button>
        ) : null}
        {mic.seconds ? (
          <span role="timer" className="font-mono text-2xl tabular-nums">
            {clock(mic.seconds)}
          </span>
        ) : null}
        <span className="text-sm text-muted">
          {mic.listening ? "Listening. One to two minutes is about right." : null}
        </span>
      </div>
      {mic.voice ? <Waves stream={mic.voice} /> : null}
      <label className="mt-4 block">
        <span className="mb-1.5 block text-sm font-medium">
          {canDictate ? "What you said, or type it" : "Your answer"}
        </span>
        <textarea
          className="input min-h-40 leading-relaxed"
          maxLength={MAX_ANSWER}
          value={mic.listening ? join(text, mic.live) : text}
          readOnly={mic.listening || busy}
          onChange={(event) => setText(event.target.value)}
        />
      </label>
      {mic.note ? <p className="mt-2 text-sm text-muted">{mic.note}</p> : null}
      <div className="mt-4 space-y-3">
        <ErrorNote message={error} />
        <button
          type="button"
          className="btn btn-primary"
          disabled={busy || !join(text, mic.live)}
          onClick={send}
        >
          {busy ? (session.use_ai ? "The interviewer is thinking…" : "Reading…") : "Give this answer"}
        </button>
      </div>
      {canDictate ? (
        <p className="mt-4 text-xs text-muted">
          Speech to text is done by your browser. Chrome and Edge send the audio to their own
          servers for this. We only receive the text.
        </p>
      ) : null}
    </>
  );
}

function Room({
  session,
  onChange,
  onClosed,
}: {
  session: CoachSession;
  onChange: (next: CoachSession) => void;
  onClosed: () => void;
}) {
  // The turn on screen. It stays on an answered one until its feedback has been read.
  const [index, setIndex] = useState(session.turns.length - 1);
  const [aloud, setAloud] = useState(false);
  const { busy, error, run } = useAction();
  const heading = useRef<HTMLHeadingElement>(null);
  const turn: CoachTurn = session.turns[index];
  const finished = session.status === "completed";
  const answered = session.turns.filter((item) => item.answer).length;
  const last = index === session.turns.length - 1;
  const next = session.turns[index + 1];

  useEffect(() => heading.current?.focus(), [index]);

  function end() {
    const question = answered
      ? "End the interview here? Your answers so far are kept."
      : "Leave this interview? Nothing has been answered yet.";
    if (!window.confirm(question)) return;
    void run(async () => {
      // The question on screen is dropped when it has no answer, so go straight to the result.
      if (answered) await api("/me/coach/finish", { method: "POST" });
      else await api("/me/coach", { method: "DELETE" });
      onClosed();
    });
  }

  const mainNumber = session.turns.slice(0, index + 1).filter((item) => item.kind === "main").length;
  return (
    <div className="mx-auto max-w-3xl">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm text-muted">
          {TOPIC_NAME[session.topic]} · Question {mainNumber} of {session.questions}
        </p>
        <span className="flex gap-1">
          <button
            type="button"
            className="btn btn-quiet"
            aria-pressed={aloud}
            onClick={() => setAloud(!aloud)}
          >
            {aloud ? <Volume2 /> : <VolumeX />}
            {aloud ? "Reading aloud" : "Read aloud"}
          </button>
          {finished ? null : (
            <button type="button" className="btn btn-quiet" disabled={busy} onClick={end}>
              End
            </button>
          )}
        </span>
      </div>
      <div className="mb-4 flex gap-1" aria-hidden="true">
        {Array.from({ length: session.questions }, (_, step) => (
          <span key={step} className={`h-1.5 flex-1 rounded-full ${step < mainNumber ? "bg-tone" : "bg-sunken"}`} />
        ))}
      </div>
      <section key={index} className="night page-in p-5 sm:p-8">
        {turn.kind === "follow_up" ? <Badge tone="warn">Follow-up</Badge> : null}
        <h2 ref={heading} tabIndex={-1} className="mt-2 text-2xl outline-none sm:text-3xl">
          {turn.question}
        </h2>
        {turn.feedback ? (
          <p className="mt-4 whitespace-pre-line text-muted">{turn.answer}</p>
        ) : (
          <Answer session={session} index={index} aloud={aloud} onAnswered={onChange} />
        )}
      </section>
      <ErrorNote message={error} />
      {turn.feedback ? (
        <section className="card page-in mt-4 p-5 sm:p-6" aria-live="polite">
          <h3 className="mb-4 text-xl">How that landed</h3>
          <Feedback feedback={turn.feedback} />
          <button
            type="button"
            className="btn btn-primary mt-5"
            onClick={() => (last ? onClosed() : setIndex(index + 1))}
          >
            {last ? "See how you did" : next?.kind === "follow_up" ? "Hear the follow-up" : "Next question"}
            <ArrowRight />
          </button>
        </section>
      ) : null}
    </div>
  );
}

// Before and after

function Result({ session }: { session: CoachSession }) {
  const turns = session.turns.filter((turn) => turn.feedback);
  return (
    <Section
      title="Your last interview"
      note={`${TOPIC_NAME[session.topic]}, ${session.completed_at ? shortDate(session.completed_at.slice(0, 10)) : ""}`}
      action={
        session.score === null ? null : (
          <p className="font-display text-3xl font-black tabular-nums">
            {session.score.toFixed(1)}
            <span className="text-lg text-muted">/5</span>
          </p>
        )
      }
    >
      <ul className="card divide-y divide-line">
        {turns.map((turn, index) => (
          <li key={index} data-area="interview">
            <details>
              <summary className="row-link flex cursor-pointer items-center gap-3 px-4 py-3">
                <span className={`flex-1 font-medium ${turn.kind === "follow_up" ? "pl-4" : ""}`}>{turn.question}</span>
                {turn.feedback!.score === null ? null : (
                  <span className="font-mono text-sm tabular-nums">{turn.feedback!.score.toFixed(1)}</span>
                )}
              </summary>
              <div className="space-y-4 border-t border-line px-4 py-4">
                <p className="whitespace-pre-line text-muted">{turn.answer}</p>
                <Feedback feedback={turn.feedback!} />
              </div>
            </details>
          </li>
        ))}
      </ul>
    </Section>
  );
}

function Lobby({
  coach,
  projectId,
  onStarted,
}: {
  coach: Coach;
  projectId: string | null;
  onStarted: (session: CoachSession) => void;
}) {
  const projects = useData<ProjectList>("/me/projects");
  const [topic, setTopic] = useState<CoachTopic>(projectId ? "project" : "mixed");
  const [project, setProject] = useState(projectId ?? "");
  const { busy, error, run } = useAction();
  const items = projects.data?.items ?? [];
  const picked = topic === "project" ? items.find((item) => item.id === project) ?? items[0] : undefined;
  const ai = coach.ai_available && coach.ai_left > 0;

  function start(use_ai: boolean) {
    void run(async () => {
      onStarted(
        await api<CoachSession>("/me/coach", {
          method: "POST",
          body: { topic, project_id: picked?.id ?? null, use_ai },
        }),
      );
    });
  }

  return (
    <div className="space-y-10">
      <section className="card p-5 sm:p-7">
        <h2 className="text-2xl">Sit a mock interview</h2>
        <p className="mt-1 text-muted">
          Up to five questions, each with follow-ups. Answer out loud or by typing. About 15 minutes.
        </p>
        <div role="group" aria-label="Kind of interview" className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {TOPICS.map((item) => (
            <button
              key={item.key}
              type="button"
              data-area={item.area}
              aria-pressed={topic === item.key}
              onClick={() => setTopic(item.key)}
              className={`lift flex items-center gap-3 rounded-xl border p-3 text-left lg:flex-col lg:items-start ${
                topic === item.key ? "border-tone bg-tone/10 ring-1 ring-tone" : "border-line"
              }`}
            >
              <Roundel area={item.area} />
              <span>
                <span className="block font-medium">{item.name}</span>
                <span className="block text-sm text-muted">{item.note}</span>
              </span>
            </button>
          ))}
        </div>
        {topic === "project" ? (
          <label className="mt-5 block max-w-sm text-sm">
            <span className="mb-1.5 block font-medium">Which project?</span>
            {items.length ? (
              <select className="input" value={picked?.id ?? ""} onChange={(event) => setProject(event.target.value)}>
                {items.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.name}
                  </option>
                ))}
              </select>
            ) : (
              <span className="text-muted">
                No projects saved yet, so the questions will be general.
              </span>
            )}
          </label>
        ) : null}
        <div className="mt-6 border-t border-line pt-5">
          <div className="flex flex-wrap gap-2">
            {ai ? (
              <button type="button" className="btn btn-primary" disabled={busy} onClick={() => start(true)}>
                <Sparkles /> Start with the AI interviewer
              </button>
            ) : null}
            <button
              type="button"
              className={`btn ${ai ? "btn-secondary" : "btn-primary"}`}
              disabled={busy}
              onClick={() => start(false)}
            >
              {ai ? "Start without AI" : "Start the interview"}
            </button>
          </div>
          <p className="mt-3 max-w-2xl text-sm text-muted">
            {ai
              ? `The AI interviewer reads each answer, asks about what you said and gives a score that counts on your map. Your answers${picked ? " and this project's details" : ""} are sent to Anthropic, the company behind the AI, for that. ${plural(coach.ai_left, "AI answer")} left today. Without AI, nothing is sent and there is no score.`
              : coach.ai_available
                ? "Today's AI answers are used up. This one uses our checklist: length, pace, structure and numbers, with no score."
                : "Feedback comes from our checklist: length, pace, structure and numbers. The AI interviewer, which also gives a score, is not set up on this site yet."}
          </p>
          <ErrorNote message={error} />
        </div>
      </section>
      {coach.latest ? <Result key={coach.latest.id} session={coach.latest} /> : null}
      {coach.history.length > 1 ? (
        <Section title="Earlier interviews">
          <ul className="card divide-y divide-line">
            {coach.history.slice(1).map((item) => (
              <li key={item.id} className="flex items-center justify-between gap-4 px-4 py-3">
                <span>{TOPIC_NAME[item.topic]}</span>
                <span className="flex items-center gap-4 text-sm text-muted">
                  {shortDate(item.completed_at.slice(0, 10))}
                  <span className="w-12 text-right font-mono tabular-nums text-ink">
                    {item.score === null ? "–" : item.score.toFixed(1)}
                  </span>
                </span>
              </li>
            ))}
          </ul>
        </Section>
      ) : null}
    </div>
  );
}

export function MockInterview({ projectId = null }: { projectId?: string | null }) {
  const { data, error, reload } = useData<Coach>("/me/coach", { fresh: true });
  const [session, setSession] = useState<CoachSession | null>(null);
  if (!data) return <PageState error={error} onRetry={reload} />;
  const open = session ?? data.active;
  return (
    <div data-area="interview">
      {open ? (
        <Room
          key={open.id}
          session={open}
          onChange={setSession}
          onClosed={() => void reload().then(() => setSession(null))}
        />
      ) : (
        <Lobby coach={data} projectId={projectId} onStarted={setSession} />
      )}
    </div>
  );
}
