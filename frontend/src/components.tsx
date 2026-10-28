import { ArrowUpRight, ArrowDownRight } from "lucide-react";
import { useEffect, useState } from "react";
import type { Citation, Finding, Question, ScoreSummary } from "./types";

import {
  format,
  scoreColor,
  hierarchyPalette,
  relationshipStyle,
} from "./presentation";
export { format } from "./presentation";
export const percentage = (done: number, total: number) =>
  total ? Math.round((1000 * done) / total) / 10 : 0;
export function Logo() {
  return (
    <div className="logo">
      <svg
        viewBox="0 0 64 64"
        role="img"
        aria-label="IQ12 globe with twelve connected hierarchy nodes"
      >
        {Array.from({ length: 12 }, (_, i) => {
          const angle = (i * Math.PI) / 6 - Math.PI / 2;
          const x = 32 + 26 * Math.cos(angle),
            y = 32 + 26 * Math.sin(angle);
          const category =
            i < 2
              ? "Basic Needs"
              : i < 6
                ? "Individual Contribution"
                : i < 10
                  ? "Teamwork"
                  : "Growth";
          return (
            <g key={i}>
              <line
                x1="32"
                y1="32"
                x2={x}
                y2={y}
                stroke="#20251f"
                strokeWidth="1.8"
              />
              <circle
                className="logo-node"
                cx={x}
                cy={y}
                r="3.5"
                fill={hierarchyPalette(category).stroke}
                stroke="#20251f"
                strokeWidth="1.2"
              />
            </g>
          );
        })}
        <circle
          className="logo-globe"
          cx="32"
          cy="32"
          r="15"
          fill="#b5dce8"
          stroke="#20251f"
          strokeWidth="2"
        />
        <ellipse
          cx="32"
          cy="32"
          rx="7"
          ry="15"
          fill="none"
          stroke="#20251f"
          strokeWidth=".8"
        />
        <ellipse
          cx="32"
          cy="32"
          rx="15"
          ry="6"
          fill="none"
          stroke="#20251f"
          strokeWidth=".8"
        />
        <path d="M17 32H47M32 17V47" stroke="#20251f" strokeWidth=".8" />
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
        stroke={scoreColor(value)}
        strokeWidth="8"
        strokeLinecap="round"
        pathLength="100"
        strokeDasharray={`${(value / 5) * 100} 100`}
      />
      <text
        x="60"
        y="57"
        textAnchor="middle"
        className="gauge-value"
        style={{ fill: scoreColor(value) }}
      >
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
            fill={scoreColor(question ? h.questions[question] : h.overall)}
            stroke={scoreColor(question ? h.questions[question] : h.overall)}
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
        const relationship = relationshipStyle(e.team_r);
        return (
          <g key={e.a + e.b}>
            <line
              x1={a[0]}
              y1={a[1]}
              x2={b[0]}
              y2={b[1]}
              stroke="#a6ad9c"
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
            <text
              x={mx}
              y={my - 8}
              textAnchor="middle"
              className="edge-label"
              style={{ fill: relationship.color }}
            >
              {relationship.label} relationship
            </text>
            <text x={mx} y={my + 9} textAnchor="middle" className="edge-value">
              r = {format(e.team_r)}
            </text>
            <text
              x={mx}
              y={my + 27}
              textAnchor="middle"
              className="chart-small"
            >
              Benchmark {format(e.benchmark_r)}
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
              fill={hierarchyPalette(meta.hierarchy).fill}
              stroke={hierarchyPalette(meta.hierarchy).stroke}
              strokeWidth="1.5"
            />
            <circle cx={x} cy={y} r="33" fill="none" stroke="#dce3d3" />
            <text x={x} y={y + 6} textAnchor="middle" className="node-id">
              {q}
            </text>
            <text x={x} y={y + 62} textAnchor="middle" className="node-label">
              {meta.short}
            </text>
            <text
              x={x}
              y={y + 82}
              textAnchor="middle"
              className="chart-small"
              style={{ fill: scoreColor(score.team_mean) }}
            >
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
