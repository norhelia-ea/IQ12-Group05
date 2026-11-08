import { ArrowUpRight, ArrowDownRight } from "lucide-react";
import { useEffect, useState, useRef, useLayoutEffect } from "react";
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
  const element=useRef<SVGSVGElement>(null);
  const [size,setSize]=useState({width:400,scale:1});
  useLayoutEffect(()=>{
    const update=()=>{
      const width=element.current?.getBoundingClientRect().width || 400;
      const scale=Math.max(1,parseFloat(getComputedStyle(document.documentElement).fontSize)/16);
      setSize(old=>Math.abs(old.width-width)<.25&&old.scale===scale?old:{width,scale});
    };
    update();const observer=new ResizeObserver(update);
    if(element.current)observer.observe(element.current);
    observer.observe(document.documentElement);
    return()=>observer.disconnect();
  },[]);
  const {width,scale:s}=size,compact=width<300*s;
  const dateRows=width<180*s?5:compact?2:1;
  const x=(i:number)=>35*s+i*(width-55*s)/4;
  const y=(v:number)=>(105-(v-1)*21)*s;
  const points=data.history.map((h,i)=>`${x(i)},${y(question?h.questions[question]:h.overall)}`).join(' ');
  const reference=question?data.history.map((h,i)=>`${x(i)},${y(h.benchmark[question])}`).join(' '):null;
  return <svg ref={element} className="trend" viewBox={`0 0 ${width} ${(dateRows===1?160:145+(dateRows-1)*25+20)*s}`} role="img"
    aria-label={question?`${question} scores and benchmark from 2022 to 2026`:'Overall engagement from 2022 to 2026'}>
    {[1,2,3,4,5].map(v=><g key={v}>
      <line x1={30*s} x2={width-15*s} y1={y(v)} y2={y(v)} stroke="#e0e4da" strokeDasharray="3 5"/>
      <text x={15*s} y={y(v)+4*s} textAnchor="middle" className="chart-small">{v}</text>
    </g>)}
    {reference&&<polyline points={reference} fill="none" stroke="#707b64" strokeDasharray="5 5" strokeWidth="1.5"/>}
    <polyline points={points} fill="none" stroke="#657957" strokeWidth="2"/>
    {data.history.map((h,i)=><g key={h.year}>
      <circle cx={x(i)} cy={y(question?h.questions[question]:h.overall)} r={(h.year===data.year?5:3.5)*s} fill={scoreColor(question?h.questions[question]:h.overall)} stroke={scoreColor(question?h.questions[question]:h.overall)} strokeWidth="2">
        <title>{h.year}: {format(question?h.questions[question]:h.overall)}</title>
      </circle>
      <text x={x(i)} y={(145+(i%dateRows)*25)*s} textAnchor="middle" className="chart-small">{h.year}</text>
    </g>)}
  </svg>;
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
  const svg=useRef<SVGSVGElement>(null);
  const [layout,setLayout]=useState({width:900,fontScale:1});
  useLayoutEffect(()=>{
    const read=()=>{
      const width=svg.current?.getBoundingClientRect().width || 900;
      const fontScale=Math.max(1,parseFloat(getComputedStyle(document.documentElement).fontSize)/16);
      setLayout(previous=>Math.abs(previous.width-width)<.25 && previous.fontScale===fontScale ? previous : {width,fontScale});
    };
    read();
    const observer=new ResizeObserver(read);
    if(svg.current)observer.observe(svg.current);
    observer.observe(document.documentElement);
    return()=>observer.disconnect();
  },[]);
  const {width,fontScale:s}=layout;
  const compact=width<740*s;
  const qs=finding.questions;
  const captionHeight=140*Math.pow(s,1.5);
  const nodeY=compact ? captionHeight+40*s : 160*s;
  const bottomY=compact ? nodeY+160*s : 365*s;
  const labelWidth=compact ? Math.min(120*s,(width-16)/2) : 240*s;
  const left=compact ? labelWidth/2+4 : width*.2;
  const right=width-left;
  const positions=qs.length===2
    ? compact ? [[width/2,nodeY],[width/2,bottomY]] : [[left,110*s],[right,110*s]]
    : [[width/2,nodeY],[left,bottomY],[right,bottomY]];
  const graphHeight=compact ? bottomY+40*s+captionHeight+16*s : qs.length===2 ? 280*s : 540*s;
  const edgeHeight=110*Math.pow(s,1.5);
  const height=graphHeight+(compact ? finding.edges.length*edgeHeight : 0);
  const point=(q:string)=>positions[qs.indexOf(q)];
  return (
    <svg ref={svg} className={`network ${compact?'mobile-network':''}`} viewBox={`0 0 ${width} ${height}`}
      role="img" aria-label={`${finding.type}: ${qs.join(', ')}`}>
      <desc>{finding.edges.map(e=>`${e.a} and ${e.b}: team correlation ${format(e.team_r,2)}, benchmark ${format(e.benchmark_r,2)}.`).join(' ')}</desc>
      {finding.edges.map((edge,index)=>{
        const a=point(edge.a),b=point(edge.b);
        const x=compact ? 4 : (a[0]+b[0])/2-90*s;
        const y=compact ? graphHeight+index*edgeHeight : (a[1]+b[1])/2-45*s;
        const relationship=relationshipStyle(edge.team_r);
        return <g key={edge.a+edge.b}>
          <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke="#65735b" strokeWidth="2"/>
          <foreignObject x={x} y={y} width={compact?width-8:180*s} height={compact?edgeHeight:90*s}>
            <div className="relationship-evidence">
              {compact && <strong>{edge.a} / {edge.b}</strong>}
              <span className="edge-label" style={{color:relationship.color}}>{relationship.label} relationship</span>
              <span className="edge-value">r = {format(edge.team_r,2)}</span>
              <span className="relationship-benchmark">Benchmark {format(edge.benchmark_r,2)}</span>
            </div>
          </foreignObject>
        </g>;
      })}
      {qs.map((q,i)=>{
        const [x,y]=positions[i],meta=questions.find(m=>m.id===q)!,score=finding.scores[q];
        const top=compact && i===0;
        const w=top?width-16:labelWidth;
        return <g key={q}>
          <circle className="relationship-node" cx={x} cy={y} r={(compact?27:34)*s} fill={hierarchyPalette(meta.hierarchy).fill} stroke="#65735b" strokeWidth="2"/>
          <circle cx={x} cy={y} r={(compact?23:29)*s} fill="none" stroke={hierarchyPalette(meta.hierarchy).stroke}/>
          <text x={x} y={y+7*s} textAnchor="middle" className="node-id">{q}</text>
          <foreignObject x={x-w/2} y={top?8*s:(compact?y+40*s:qs.length===3&&i===0?8*s:y+44*s)} width={w} height={compact?captionHeight:110*s}>
            <div className="relationship-node-caption">
              <span className="node-label">{meta.short}</span>
              <span style={{color:scoreColor(score.team_mean)}}>Score {format(score.team_mean)}</span>
              <span>{score.gap>0?'+':''}{format(score.gap)} vs. benchmark</span>
            </div>
          </foreignObject>
          <title>{meta.text}</title>
        </g>;
      })}
    </svg>
  );
}
