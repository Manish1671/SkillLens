"use client";

import { Mic, Square } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import { MockInterview } from "@/components/mock-interview";
import { Badge, ErrorNote, PageHeader, PageState, Segmented } from "@/components/ui";
import { Waves } from "@/components/waves";
import { api } from "@/lib/api";
import { clock } from "@/lib/format";
import type { InterviewData, InterviewQuestion } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const RATINGS = ["Froze", "Shaky", "Okay", "Good", "Ready"];
const ANSWER_SECONDS = 120;

/** Two minutes on the clock, with a recording to listen back to. The audio never leaves the tab. */
function SpeakTimer() {
  const [left, setLeft] = useState(ANSWER_SECONDS);
  const [running, setRunning] = useState(false);
  const [clip, setClip] = useState<string | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const recorder = useRef<MediaRecorder | null>(null);
  const [voice, setVoice] = useState<MediaStream | null>(null);

  useEffect(() => {
    if (!running) return;
    const timer = setInterval(() => setLeft((value) => Math.max(0, value - 1)), 1000);
    return () => clearInterval(timer);
  }, [running]);
  useEffect(() => {
    if (left === 0) stop();
  }, [left]);
  useEffect(() => () => stop(), []);
  useEffect(() => () => void (clip && URL.revokeObjectURL(clip)), [clip]);

  function stop() {
    setRunning(false);
    if (recorder.current?.state === "recording") recorder.current.stop();
    recorder.current = null;
    setVoice(null);
  }

  async function start(record: boolean) {
    setNote(null);
    if (record) {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const chunks: Blob[] = [];
        const current = new MediaRecorder(stream);
        current.ondataavailable = (event) => chunks.push(event.data);
        current.onstop = () => {
          stream.getTracks().forEach((track) => track.stop());
          setClip(URL.createObjectURL(new Blob(chunks, { type: current.mimeType })));
        };
        current.start();
        recorder.current = current;
        setVoice(stream);
        setClip(null);
      } catch {
        setNote("No microphone access, so this is just a timer.");
      }
    }
    setLeft(ANSWER_SECONDS);
    setRunning(true);
  }

  return (
    <div className="night p-5">
      <div className="flex flex-wrap items-center gap-x-4 gap-y-3">
        <span role="timer" className="font-mono text-5xl font-medium tabular-nums">
          {clock(left)}
        </span>
        <span className="min-w-0 flex-1 basis-40 text-sm text-muted">
          {left === 0
            ? "Time. Did you reach the point?"
            : running
              ? recorder.current
                ? "Recording. Answer as if they are in front of you."
                : "Answer as if they are in front of you."
              : "Answer out loud, standing up if you can."}
        </span>
        {running ? (
          <button type="button" className="btn btn-primary" onClick={stop}>
            <Square /> Stop
          </button>
        ) : (
          <span className="flex gap-2">
            <button type="button" className="btn btn-secondary" onClick={() => void start(false)}>
              Timer only
            </button>
            <button type="button" className="btn btn-primary" onClick={() => void start(true)}>
              <Mic /> Record
            </button>
          </span>
        )}
      </div>
      {voice ? <Waves stream={voice} /> : null}
      {note ? <p className="mt-2 text-sm text-muted">{note}</p> : null}
      {clip ? (
        <div className="mt-3">
          <audio controls src={clip} className="w-full" aria-label="Your answer" />
          <p className="mt-1 text-sm text-muted">
            Listen for filler words and a clear ending. It is gone when you leave the page.
          </p>
        </div>
      ) : null}
    </div>
  );
}

function Practice({
  question,
  onSaved,
}: {
  question: InterviewQuestion;
  onSaved: (question: InterviewQuestion) => void;
}) {
  const [answer, setAnswer] = useState(question.answer_text);
  const [saved, setSaved] = useState(false);
  const { busy, error, run } = useAction();

  function save(rating?: number) {
    void run(async () => {
      onSaved(
        await api<InterviewQuestion>(`/me/interview/${question.slug}`, {
          method: "PUT",
          body: { answer_text: answer, rating },
        }),
      );
      setSaved(true);
    });
  }

  return (
    <article className="card space-y-5 p-5 sm:p-6">
      <h2 className="text-2xl">{question.question}</h2>
      <SpeakTimer />
      <details>
        <summary className="cursor-pointer font-medium">
          What they are listening for
        </summary>
        <p className="mt-2">{question.looking_for}</p>
        <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-muted">
          {question.tips.map((tip) => (
            <li key={tip}>{tip}</li>
          ))}
        </ul>
      </details>
      <label className="block">
        <span className="mb-1.5 block font-medium">Your answer</span>
        <textarea
          className="input min-h-44 leading-relaxed"
          maxLength={8000}
          placeholder="Note the points you want to hit. Bullet points work better than a script."
          value={answer}
          onChange={(event) => {
            setAnswer(event.target.value);
            setSaved(false);
          }}
        />
      </label>
      <button
        type="button"
        className="btn btn-secondary"
        disabled={busy || answer === question.answer_text}
        onClick={() => save()}
      >
        {saved && answer === question.answer_text ? "Saved" : "Save notes"}
      </button>
      <div>
        <p className="mb-2 font-medium">How did it go out loud?</p>
        <div className="flex flex-wrap gap-2">
          {RATINGS.map((label, index) => (
            <button
              key={label}
              type="button"
              disabled={busy}
              aria-pressed={question.rating === index + 1}
              onClick={() => save(index + 1)}
              className={`btn ${question.rating === index + 1 ? "btn-primary" : "btn-secondary"}`}
            >
              {label}
            </button>
          ))}
        </div>
        <p className="mt-2 text-sm text-muted">
          {question.practice_count
            ? `Practised ${question.practice_count} ${question.practice_count === 1 ? "time" : "times"}. `
            : ""}
          {question.coach_score === null
            ? "Your own rating counts for up to 70% on your map. A mock interview can take it further."
            : `The AI interviewer gave this ${question.coach_score.toFixed(1)} of 5, and that is what counts on your map.`}
        </p>
      </div>
      <ErrorNote message={error} />
    </article>
  );
}

function QuestionBank() {
  const { data, error, reload, setData } = useData<InterviewData>("/me/interview");
  const [open, setOpen] = useState<string | null>(null);
  const topic = useSearchParams().get("topic");
  const first = useMemo(() => {
    const asked = data?.questions.filter((question) => question.category === topic) ?? [];
    const pool = asked.length ? asked : (data?.questions ?? []);
    return pool.find((question) => question.rating === null) ?? pool[0];
  }, [data, topic]);
  if (!data || !first) return <PageState error={error} onRetry={reload} />;
  const current = data.questions.find((question) => question.slug === open) ?? first;
  const rated = data.questions.filter((question) => question.rating !== null).length;

  return (
    <>
      <p className="mb-4 text-muted">
        Answer out loud, then rate yourself honestly. {rated} of {data.questions.length} practised.
      </p>
      <div className="grid items-start gap-6 lg:grid-cols-[19rem_1fr]">
        <label className="block lg:hidden">
          <span className="mb-1.5 block text-sm font-medium">Question</span>
          <select
            className="input"
            value={current.slug}
            onChange={(event) => setOpen(event.target.value)}
          >
            {data.categories.map((category) => (
              <optgroup key={category.key} label={category.name}>
                {data.questions
                  .filter((question) => question.category === category.key)
                  .map((question) => (
                    <option key={question.slug} value={question.slug}>
                      {question.question}
                    </option>
                  ))}
              </optgroup>
            ))}
          </select>
        </label>
        <nav aria-label="Questions" className="hidden space-y-5 lg:block">
          {data.categories.map((category) => (
            <div key={category.key}>
              <h2 className="mb-1 px-3 font-sans text-sm font-medium tracking-normal text-muted">{category.name}</h2>
              <ul>
                {data.questions
                  .filter((question) => question.category === category.key)
                  .map((question) => (
                    <li key={question.slug}>
                      <button
                        type="button"
                        aria-current={question.slug === current.slug ? "true" : undefined}
                        onClick={() => setOpen(question.slug)}
                        className={`flex w-full items-start justify-between gap-2 rounded-lg px-3 py-2 text-left text-sm ${
                          question.slug === current.slug
                            ? "bg-board text-white"
                            : "hover:bg-sunken"
                        }`}
                      >
                        {question.question}
                        {question.rating ? (
                          <Badge tone={question.rating >= 4 ? "good" : "warn"}>
                            {RATINGS[question.rating - 1]}
                          </Badge>
                        ) : null}
                      </button>
                    </li>
                  ))}
              </ul>
            </div>
          ))}
        </nav>
        <Practice
          key={current.slug}
          question={current}
          onSaved={(saved) => {
            // Stay on this question: rating it would otherwise move "first" along.
            setOpen(saved.slug);
            setData({
              ...data,
              questions: data.questions.map((item) => (item.slug === saved.slug ? saved : item)),
            });
          }}
        />
      </div>
    </>
  );
}

type Mode = "mock" | "questions";

export function InterviewView() {
  const params = useSearchParams();
  const [mode, setMode] = useState<Mode>(params.has("topic") ? "questions" : "mock");
  return (
    <>
      <PageHeader
        title="Interview"
        area="interview"
        action={
          <Segmented
            label="Practice type"
            value={mode}
            options={[
              { value: "mock", label: "Mock interview" },
              { value: "questions", label: "Question bank" },
            ]}
            onChange={setMode}
          />
        }
      >
        Sit a mock interview that asks follow-ups, or practise one question at a time.
      </PageHeader>
      {mode === "mock" ? <MockInterview projectId={params.get("project")} /> : <QuestionBank />}
    </>
  );
}
