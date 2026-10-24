import { ArrowUpRight, ArrowDownRight } from "lucide-react";
import { useEffect, useState } from "react";
import type { Citation, Finding, Question, ScoreSummary } from "./types";

export const format = (n: number, d = 2) =>
  Number.isFinite(n) ? n.toFixed(d) : "—";
export const percentage = (done: number, total: number) =>
  total ? Math.round((100 * done) / total) : 0;
export function Logo() {
  return (
    <div className="logo">
      <svg viewBox="0 0 46 46" aria-hidden="true">
        <g stroke="#76846f" strokeWidth="1">
          <path d="M23 5L38 14L38 31L23 41L8 31L8 14ZM8 14L38 31M38 14L8 31M23 5V41M8 14L23 23L38 14M8 31L23 23L38 31" />
        </g>
        {[
          [23, 5],
          [38, 14],
          [38, 31],
          [23, 41],
          [8, 31],
          [8, 14],
          [23, 23],
        ].map(([x, y], i) => (
          <circle
            key={i}
            cx={x}
            cy={y}
            r={i === 6 ? 6 : 4}
            fill={
              [
                "#c6d5b5",
                "#d5bc8f",
                "#93b4ae",
                "#bdadc5",
                "#e0b6a0",
                "#a9bacc",
                "#687360",
              ][i]
            }
            stroke="#52654c"
            strokeWidth=".6"
          />
        ))}
      </svg>
      <span>
        IQ<sup>12</sup>
        <small>WORKPLACE INTELLIGENCE</small>
      </span>
    </div>
  );
}
export function Gauge({ value, size = 100 }: { value: number; size?: number }) {
  return (
    <svg
      width={size}
      height={size * 0.67}
      viewBox="0 0 120 80"
      aria-label={`${format(value)} out of 5`}
      role="img"
    >
      <path
        d="M12 62 A48 48 0 0 1 108 62"
        fill="none"
        stroke="#e5e9de"
        strokeWidth="8"
        strokeLinecap="round"
      />
      <path
        d="M12 62 A48 48 0 0 1 108 62"
        fill="none"
        stroke={value >= 4 ? "#657d59" : value >= 3 ? "#b89a5c" : "#ad7567"}
        strokeWidth="8"
        strokeLinecap="round"
        pathLength="100"
        strokeDasharray={`${(value / 5) * 100} 100`}
      />
      <text x="60" y="57" textAnchor="middle" className="gauge-value">
        {format(value)}
      </text>
      <text x="60" y="75" textAnchor="middle" className="chart-small">
        OUT OF 5
      </text>
    </svg>
  );
}
export function Gap({ value }: { value: number }) {
  return (
    <span className={`gap ${value >= 0 ? "positive" : "negative"}`}>
      {value >= 0 ? <ArrowUpRight size={15} /> : <ArrowDownRight size={15} />}{" "}
      {value > 0 ? "+" : ""}
      {format(value)}
    </span>
  );
}
export function Trend({
  data,
  question,
}: {
  data: ScoreSummary;
  question?: string;
}) {
  const x = (i: number) => 40 + i * 80,
    y = (v: number) => 105 - (v - 1) * 21;
  const points = data.history
    .map((h, i) => `${x(i)},${y(question ? h.questions[question] : h.overall)}`)
    .join(" ");
  const reference = question
    ? data.history
        .map((h, i) => `${x(i)},${y(h.benchmark[question])}`)
        .join(" ")
    : null;
  return (
    <svg
      className="trend"
      viewBox="0 0 400 140"
      role="img"
      aria-label={
        question
          ? `${question} scores and benchmark from 2022 to 2026`
          : "Overall engagement from 2022 to 2026"
      }
    >
      {[1, 2, 3, 4, 5].map((v) => (
        <g key={v}>
          <line
            x1="35"
            x2="370"
            y1={y(v)}
            y2={y(v)}
            stroke="#e0e4da"
            strokeDasharray="3 5"
          />
          <text x="20" y={y(v) + 3} className="chart-small">
            {v}
          </text>
        </g>
      ))}
      {reference && (
        <polyline
          points={reference}
          fill="none"
          stroke="#b7bbaa"
          strokeDasharray="5 5"
          strokeWidth="1.5"
        />
      )}
      <polyline points={points} fill="none" stroke="#657957" strokeWidth="2" />
      {data.history.map((h, i) => (
        <g key={h.year}>
          <circle
            cx={x(i)}
            cy={y(question ? h.questions[question] : h.overall)}
            r={h.year === data.year ? 5 : 3.5}
            fill={h.year === data.year ? "#687360" : "#fdfcf8"}
            stroke="#687360"
            strokeWidth="2"
          >
            <title>
              {h.year}: {format(question ? h.questions[question] : h.overall)}
            </title>
          </circle>
          <text x={x(i)} y="130" textAnchor="middle" className="chart-small">
            {h.year}
          </text>
        </g>
      ))}
    </svg>
  );
}
export function Sources({ citations }: { citations: Citation[] }) {
  return (
    <div className="sources">
      {citations.map((c, i) => (
        <a
          key={c.id}
          href={`/api/sources/${c.source_id}#page=${c.page}`}
          target="_blank"
          rel="noreferrer"
          title={c.excerpt}
        >
          <span>
            [{i + 1}] {c.title} · p. {c.page}
          </span>
          <ArrowUpRight size={12} />
        </a>
      ))}
    </div>
  );
}
export const typeDescriptions: Record<string, string> = {
  "Score Difference":
    "An individual question scores above or below the healthcare benchmark and meets the analytical criteria.",
  "Connected Weakness":
    "Below-benchmark engagement areas that are strongly related and may be worth exploring together.",
  "Connected Strength":
    "Above-benchmark engagement areas that are strongly related and worth understanding and sustaining.",
  "Unique Relationship":
    "A relationship differs from the healthcare benchmark. The difference alone does not make it good or bad.",
};
export function TypeBadge({ type }: { type: string }) {
  return (
    <span className={`type-badge ${type.toLowerCase().replaceAll(" ", "-")}`}>
      {type}
    </span>
  );
}
export function Network({
  finding,
  questions,
}: {
  finding: Finding;
  questions: Question[];
}) {
  const [mobile, setMobile] = useState(window.innerWidth <= 600);
  useEffect(() => {
    const resize = () => setMobile(window.innerWidth <= 600);
    window.addEventListener("resize", resize);
    return () => window.removeEventListener("resize", resize);
  }, []);
  const qs = finding.questions;
  const positions = mobile
    ? qs.length === 2
      ? [
          [200, 65],
          [200, 305],
        ]
      : [
          [200, 65],
          [85, 290],
          [315, 290],
        ]
    : qs.length === 2
      ? [
          [240, 135],
          [660, 135],
        ]
      : [
          [450, 68],
          [225, 258],
          [675, 258],
        ];
  const position = (q: string) => positions[qs.indexOf(q)];
  return (
    <svg
      className={`network ${mobile ? "mobile-network" : ""}`}
      viewBox={
        mobile ? "0 0 400 420" : `0 0 900 ${qs.length === 2 ? 290 : 370}`
      }
      role="img"
      aria-label={`${finding.type}: ${qs.join(", ")}`}
    >
      {finding.edges.map((e) => {
        const a = position(e.a),
          b = position(e.b),
          mx = (a[0] + b[0]) / 2,
          my = (a[1] + b[1]) / 2;
        const strong = Math.abs(e.team_r) > 0.7;
        return (
          <g key={e.a + e.b}>
            <line
              x1={a[0]}
              y1={a[1]}
              x2={b[0]}
              y2={b[1]}
              stroke={strong ? "#9aa98c" : "#c5b389"}
              strokeWidth="2"
            />
            <rect
              x={mx - 81}
              y={my - 24}
              width="162"
              height="60"
              rx="8"
              fill="#fdfcf8"
            />
            <text x={mx} y={my - 8} textAnchor="middle" className="edge-label">
              {strong
                ? "Strong"
                : Math.abs(e.team_r) >= 0.4
                  ? "Moderate"
                  : "Weak"}{" "}
              relationship
            </text>
            <text x={mx} y={my + 9} textAnchor="middle" className="edge-value">
              r = {format(e.team_r, 3)}
            </text>
            <text
              x={mx}
              y={my + 27}
              textAnchor="middle"
              className="chart-small"
            >
              Benchmark {format(e.benchmark_r, 3)}
            </text>
          </g>
        );
      })}
      {qs.map((q, i) => {
        const [x, y] = positions[i],
          meta = questions.find((m) => m.id === q)!;
        const score = finding.scores[q];
        return (
          <g key={q}>
            <circle
              cx={x}
              cy={y}
              r="39"
              fill="#f1f4eb"
              stroke="#809172"
              strokeWidth="1.5"
            />
            <circle cx={x} cy={y} r="33" fill="none" stroke="#dce3d3" />
            <text x={x} y={y + 6} textAnchor="middle" className="node-id">
              {q}
            </text>
            <text x={x} y={y + 62} textAnchor="middle" className="node-label">
              {meta.short}
            </text>
            <text x={x} y={y + 82} textAnchor="middle" className="chart-small">
              Score {format(score.team_mean)} · {score.gap > 0 ? "+" : ""}
              {format(score.gap)} vs. benchmark
            </text>
            <title>{meta.text}</title>
          </g>
        );
      })}
    </svg>
  );
}
