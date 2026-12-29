"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { isoDay, parseDay, shortDate } from "@/lib/format";

const AXIS = { fontSize: 12, fill: "rgb(var(--muted))" };
const GRID = "rgb(var(--line))";
const time = (day: string) => parseDay(day).getTime();
const dayLabel = (value: number) => shortDate(isoDay(new Date(value)));

function Tip({ active, payload, unit }: { active?: boolean; payload?: readonly { value?: unknown; payload?: { at: number } }[]; unit: string }) {
  const point = payload?.[0];
  if (!active || !point?.payload) return null;
  return (
    <div className="rounded-lg bg-board px-3 py-2 text-sm text-white shadow-lift">
      <span className="font-mono font-medium">{String(point.value)}</span> {unit}
      <span className="block text-xs text-board-text">
        {parseDay(isoDay(new Date(point.payload.at))).toLocaleDateString("en-IN", {
          day: "numeric",
          month: "short",
          year: "numeric",
        })}
      </span>
    </div>
  );
}

/** A 0–100 score over time, always on the full scale so small changes look small. */
export function ScoreChart({
  points,
  area,
  height = 208,
}: {
  points: { day: string; score: number }[];
  area?: string;
  height?: number | string;
}) {
  const data = points.map((point) => ({ at: time(point.day), score: Math.round(point.score) }));
  if (data.length < 2) {
    return (
      <p className="flex min-h-40 items-center text-sm text-muted">
        Your score is saved once a day. Come back tomorrow to see the line start.
      </p>
    );
  }
  return (
    <div className="sweep" style={{ height }} data-area={area} role="img" aria-label={`Score went from ${data[0].score} to ${data.at(-1)!.score}`}>
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 10, right: 12, bottom: 0, left: -18 }}>
          <defs>
            <linearGradient id="score-fill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="rgb(var(--tone))" stopOpacity={0.16} />
              <stop offset="1" stopColor="rgb(var(--tone))" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid vertical={false} stroke={GRID} />
          <XAxis
            dataKey="at"
            type="number"
            domain={["dataMin", "dataMax"]}
            tickFormatter={dayLabel}
            tick={AXIS}
            tickLine={false}
            axisLine={false}
            minTickGap={40}
          />
          <YAxis domain={[0, 100]} ticks={[0, 50, 100]} tick={AXIS} tickLine={false} axisLine={false} />
          <Tooltip content={<Tip unit="points" />} cursor={{ stroke: "rgb(var(--muted))" }} />
          <Area
            dataKey="score"
            type="monotone"
            stroke="rgb(var(--tone))"
            strokeWidth={2.5}
            fill="url(#score-fill)"
            isAnimationActive={false}
            activeDot={{ r: 5, stroke: "rgb(var(--surface))", strokeWidth: 2 }}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

/** One site's contest rating. Sites use different scales, so they never share a chart. */
export function RatingChart({
  points,
  guide,
  height = 180,
  bare,
}: {
  points: [string, number][];
  guide?: number | null;
  height?: number;
  bare?: boolean;
}) {
  const data = points.map(([day, rating]) => ({ at: time(day), rating }));
  if (data.length < 2) return null;
  const values = data.map((point) => point.rating);
  const low = Math.floor((Math.min(...values) - 60) / 100) * 100;
  const high = Math.ceil((Math.max(...values, bare ? 0 : (guide ?? 0)) + 60) / 100) * 100;
  return (
    <div className="sweep" style={{ height }} role="img" aria-label={`Rating went from ${values[0]} to ${values.at(-1)}`}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart
          accessibilityLayer={!bare}
          data={data}
          margin={bare ? { top: 4, right: 6, bottom: 4, left: 6 } : { top: 12, right: 12, bottom: 0, left: -10 }}
        >
          {bare ? null : <CartesianGrid vertical={false} stroke={GRID} />}
          <XAxis
            hide={bare}
            dataKey="at"
            type="number"
            domain={["dataMin", "dataMax"]}
            tickFormatter={(value: number) =>
              new Date(value).toLocaleDateString("en-IN", { month: "short", year: "2-digit" })
            }
            tick={AXIS}
            tickLine={false}
            axisLine={false}
            minTickGap={48}
          />
          <YAxis hide={bare} domain={[Math.max(0, low), high]} tick={AXIS} tickLine={false} axisLine={false} />
          <Tooltip content={<Tip unit="rating" />} cursor={{ stroke: "rgb(var(--muted))" }} />
          {guide && !bare ? (
            <ReferenceLine
              y={guide}
              stroke="rgb(var(--muted))"
              strokeDasharray="4 4"
              label={{ value: `Aim for ${guide}`, position: "insideBottomRight", ...AXIS }}
            />
          ) : null}
          <Line
            dataKey="rating"
            type="linear"
            stroke="rgb(var(--ink))"
            strokeWidth={2}
            dot={false}
            isAnimationActive={false}
            activeDot={{ r: 4.5, stroke: "rgb(var(--surface))", strokeWidth: 2 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

/** Solved problems split by difficulty, on one bar. */
export function DifficultyBar({ easy, medium, hard }: { easy: number; medium: number; hard: number }) {
  const total = easy + medium + hard;
  if (!total) return null;
  const parts = [
    { label: "Easy", value: easy, tone: "bg-ink/30" },
    { label: "Medium", value: medium, tone: "bg-ink/60" },
    { label: "Hard", value: hard, tone: "bg-ink" },
  ];
  return (
    <div>
      <div className="sweep flex h-2.5 gap-0.5 overflow-hidden rounded-full" aria-hidden="true">
        {parts.map((part) =>
          part.value ? (
            <span key={part.label} className={part.tone} style={{ flexGrow: part.value }} />
          ) : null,
        )}
      </div>
      <ul className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-sm">
        {parts.map((part) => (
          <li key={part.label} className="flex items-center gap-1.5">
            <span className={`h-2.5 w-2.5 rounded-full ${part.tone}`} aria-hidden="true" />
            <span className="text-muted">{part.label}</span>
            <span className="font-mono tabular-nums">{part.value}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
