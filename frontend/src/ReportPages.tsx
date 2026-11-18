/** Browser-measured, page-limited presentation. Original AI/data objects stay intact. */
import {useLayoutEffect,useMemo,useRef,useState,type ReactNode} from 'react';
import {format} from './presentation';
import type {EngagementReport} from './Report';
import {TeamReportPages} from './TeamReportPages';
import {OrganizationReportPages} from './OrganizationReportPages';

type Section=EngagementReport['sections'][number];
type Block={id:string;node:ReactNode};
type Core={variants:Block[]};
export type ReportLayout={ready:boolean;fits:boolean;pages:number;limit:number;omitted:number};
const GAP=8;
function sentences(text:string):string[]{
 if(typeof Intl.Segmenter==='function')return Array.from(new Intl.Segmenter('en',{granularity:'sentence'}).segment(text),s=>s.segment.trim()).filter(Boolean);
 return text.match(/[^.!?]+(?:[.!?](?=\s|$)|$)/g)?.map(s=>s.trim()).filter(Boolean)??[text];
}
function sourceLine(s:Section){return s.citations.length?<p className="report-page-sources">Sources: {s.citations.map(c=>`${c.title}, p. ${c.page}`).join('; ')}</p>:null;}
function scoreRows(report:EngagementReport,limit:number){
 const rows=report.figures.descriptive?.questions??[];
 if(limit>=rows.length)return rows;
 const ranked=[...rows].sort((a,b)=>Math.abs(b.gap)-Math.abs(a.gap));
 const ids=new Set(ranked.slice(0,limit).map(q=>q.question));
 return rows.filter(q=>ids.has(q.question));
}
function Scores({report,limit}:{report:EngagementReport;limit:number}){
 const rows=scoreRows(report,limit);
 return <table className="report-page-table"><caption>{limit>=13?'Question scores':'Selected largest benchmark gaps'} · full values in complete evidence</caption><thead><tr><th>Item</th><th>Score</th><th>Benchmark</th><th>Gap</th></tr></thead><tbody>{rows.map(q=><tr key={q.question}><th>{q.question}</th><td>{format(q.mean)}</td><td>{format(q.benchmark_mean)}</td><td>{q.gap>0?'+':''}{format(q.gap)}</td></tr>)}</tbody></table>;
}
function Progress({report}:{report:EngagementReport}){
 const rows=report.figures.descriptive?.recorded_progress??[];
 return <div className="report-page-progress">{rows.map(t=><div key={t.team_name}><span>{t.team_name}</span>{t.total>0?<progress value={t.done} max={t.total} aria-label={`${t.team_name}: recorded findings addressed`}/>:<span>Not applicable</span>}<span>{t.done}/{t.total}</span></div>)}<p>Recorded findings addressed; not measured engagement improvement.</p></div>;
}
function compactExhibit(report:EngagementReport,s:Section,rich:boolean):ReactNode{
 const d=report.figures.descriptive;
 if(s.category==='descriptive'&&d)return <><p>Engagement (Q01–Q12): <strong>{format(d.overall)}</strong> / 5 · benchmark {format(d.benchmark_overall)}. Q00 satisfaction is separate.</p>{report.scope.organization_wide?<><h4 className="report-page-subheading">Team progress · findings addressed</h4><Progress report={report}/><p>Key question-level changes: {[...d.question_progress].filter(q=>q.score_change!==null).sort((a,b)=>Math.abs(b.score_change!)-Math.abs(a.score_change!)).slice(0,2).map(q=>{const team=[...q.team_changes].sort((a,b)=>Math.abs(b.change)-Math.abs(a.change))[0];return `${q.question}: ${q.score_change!>0?'+':''}${format(q.score_change)}${team?`; ${team.team_name}: ${team.change>0?'+':''}${format(team.change)}`:''}`;}).join(' · ')||'No earlier survey comparison available.'}</p></>:<><Scores report={report} limit={rich?6:3}/>{rich&&<Progress report={report}/>}</>}</>;
 if(s.category==='relationships'||s.category==='details'){
  const data=report.figures[s.category];
  if(!data)return null;
  if(!Array.isArray(data))return <p>{Object.entries(data.detection_counts).map(([k,v])=>`${k}: ${v}`).join(' · ')}. Question-level coverage; no organization-wide significance claim.</p>;
  const labels=new Set(s.evidence.map(e=>e.label));const selected=data.filter(r=>labels.has(r.label));
  return <ul>{selected.slice(0,rich?3:1).map(r=><li key={r.label}>{r.label}{s.category==='details'&&report.audience==='myself'&&r.edges?.length?' · '+r.edges.slice(0,rich?3:1).map(e=>`${e.a}/${e.b}: r ${format(e.team_r,2)} (benchmark ${format(e.benchmark_r,2)})`).join('; '):''}</li>)}{selected.length>(rich?3:1)&&<li>Additional supported relationships remain in complete evidence.</li>}</ul>;
 }
 if(s.category==='questions'){
  const ids=new Set(s.evidence.map(e=>e.id));const qs=(report.figures.questions??[]).filter(q=>ids.has(q.evidence_id)).flatMap(q=>q.suggested_questions);
  return qs.length?<ol>{qs.slice(0,rich?2:1).map((q,i)=><li key={i}>{q}</li>)}</ol>:null;
 }
 if(s.category==='feedback'){
  const rows=report.figures.feedback?.recent_activity??[];
  return rows.length?<ul>{rows.slice(0,rich?2:1).map((r,i)=><li key={i}>{new Date(r.date).toLocaleDateString()} · {r.team_name} · {r.questions.join('/')||'Engagement'} · {r.kind==='completion'?(r.addressed?'Marked addressed':'Reopened'):r.kind==='note'?'Note recorded':'Feedback updated'}</li>)}</ul>:null;
 }
 return null;
}
function blocks(report:EngagementReport):{core:Core[];extras:Block[]}{
 const core:Core[]=[],groups:Block[][]=[];
 for(const [index,s] of report.sections.entries()){
  const sentenceList=s.paragraphs.flatMap(sentences);const first=sentenceList[0];
  const choices=[{text:sentenceList.slice(0,2).join(' '),rich:true},{text:first,rich:false},{text:undefined,rich:false}];
  core.push({variants:choices.map((choice,v)=>({id:`core-${index}-${v}`,node:<section className="report-page-block"><h3>{s.heading}</h3>{choice.text&&<p>{choice.text}</p>}{compactExhibit(report,s,choice.rich)}{!choice.text&&first&&<p className="report-page-note">AI narrative remains in the complete draft.</p>}{sourceLine(s)}</section>}))});
  const extras:Block[]=[];
  if(s.category==='descriptive'&&report.figures.descriptive){
   extras.push({id:'all-scores',node:<section className="report-page-block"><h3>All question scores</h3><Scores report={report} limit={13}/></section>});
   extras.push({id:'history',node:<section className="report-page-block"><h3>Historical engagement · descriptive</h3><p>{report.figures.descriptive.history.map(h=>`${h.year}: ${format(h.overall)}`).join(' · ')}</p></section>});
   if(report.scope.organization_wide)for(const q of report.figures.descriptive.question_progress){
    const changes=[...q.team_changes].sort((a,b)=>Math.abs(b.change)-Math.abs(a.change)).slice(0,3);
    extras.push({id:`change-${q.question}`,node:<section className="report-page-block"><h3>{q.question} · question-level progress</h3><p>Recorded addressed: {q.recorded_addressed}/{q.recorded_total}. {q.score_change===null?'No earlier survey.':`Descriptive organization change: ${q.score_change>0?'+':''}${format(q.score_change)}.`}</p><p>{changes.map(t=>`${t.team_name}: ${t.change>0?'+':''}${format(t.change)}`).join(' · ')}</p></section>});
   }
  }
  for(const [i,text] of [...sentenceList.slice(2),...s.bullets].entries())extras.push({id:`text-${index}-${i}`,node:<section className="report-page-block"><h3>{s.heading} · additional context</h3><p>{text}</p></section>});
  if(s.category==='details'){
   const data=report.figures.details;
   if(Array.isArray(data))for(const [i,r] of data.filter(r=>s.evidence.some(e=>e.label===r.label)).entries())extras.push({id:`detail-${i}`,node:<section className="report-page-block"><h3>{r.label}</h3><ul>{Object.entries(r.questions).map(([q,w])=><li key={q}>{q} · {w}</li>)}</ul>{report.audience==='myself'&&r.edges&&<p>{r.edges.map(e=>`${e.a}/${e.b}: team r ${format(e.team_r,2)}; benchmark ${format(e.benchmark_r,2)}`).join(' · ')}</p>}{sourceLine(s)}</section>});
  }
  if(s.category==='questions')for(const q of (report.figures.questions??[]).filter(q=>s.evidence.some(e=>e.id===q.evidence_id)))for(const [i,text] of q.suggested_questions.entries())extras.push({id:`question-${q.evidence_id}-${i}`,node:<section className="report-page-block"><h3>{q.label} · saved suggestion</h3><p>{text}</p></section>});
  groups.push(extras);
 }
 // Offer each selected category extra room before filling one category's appendix.
 const extras:Block[]=[];for(let i=0;i<Math.max(0,...groups.map(g=>g.length));i++)for(const group of groups)if(group[i])extras.push(group[i]);
 return {core,extras};
}
function pack(items:Block[],heights:Map<string,number>,capacity:number){
 const pages:Block[][]=[[]];let used=0;
 for(const block of items){const height=heights.get(block.id)??Infinity;if(height>capacity)return null;
  if(used+(pages.at(-1)!.length?GAP:0)+height>capacity){pages.push([]);used=0;}
  const page=pages.at(-1)!;used+=(page.length?GAP:0)+height;page.push(block);
 }
 return pages;
}
function LegacyReportPages({report,limit,onLayout}:{report:EngagementReport;limit:number;onLayout:(state:ReportLayout)=>void}){
 const content=useMemo(()=>blocks(report),[report]);
 const measure=useRef<HTMLDivElement>(null);const [layout,setLayout]=useState<{pages:Block[][];omitted:number}|null>(null);const [fits,setFits]=useState(true);
 useLayoutEffect(()=>{
  let live=true;setLayout(null);onLayout({ready:false,fits:false,pages:0,limit,omitted:0});
  const calculate=()=>{
   if(!live||!measure.current)return;
   const el=measure.current;const capacity=el.querySelector<HTMLElement>('.report-page-body')!.clientHeight;
   // Print hides the off-screen measurer. A late font event must never replace
   // a valid page plan with an empty plan while the browser creates the PDF.
   if(capacity<=0||window.matchMedia('print').matches)return;
   const heights=new Map(Array.from(el.querySelectorAll<HTMLElement>('[data-block-id]')).map(b=>[b.dataset.blockId!,b.getBoundingClientRect().height]));
   let chosen=content.core.map(c=>c.variants[0]);let pages=pack(chosen,heights,capacity);
   for(let version=1;(!pages||pages.length>limit)&&version<3;version++){chosen=content.core.map(c=>c.variants[version]);pages=pack(chosen,heights,capacity);}
   if(!pages||pages.length>limit){setFits(false);setLayout(null);onLayout({ready:true,fits:false,pages:0,limit,omitted:content.extras.length});return;}
   let omitted=0;
   for(const block of content.extras){const next=pack([...chosen,block],heights,capacity);if(next&&next.length<=limit){chosen.push(block);pages=next;}else omitted++;}
   setFits(true);setLayout({pages,omitted});onLayout({ready:true,fits:true,pages:pages.length,limit,omitted});
  };
  document.fonts.ready.then(calculate);document.fonts.addEventListener('loadingdone',calculate);
  return()=>{live=false;document.fonts.removeEventListener('loadingdone',calculate);};
 },[content,limit,onLayout]);
 const header=<header className="report-page-header"><div className="report-page-brand">IQ<sup>12</sup> · WORKPLACE INTELLIGENCE</div><h2>{report.title}</h2><p>{report.scope.year} survey · {report.audience_label}</p></header>;
 const footer=<span>Selected key findings. Complete AI draft and evidence remain available separately. Recorded status is not measured improvement; associations are not causes.</span>;
 return <>
  <div className="report-measure" ref={measure} aria-hidden="true"><div className="report-page">{header}<div className="report-page-body"/><div className="report-page-footer">{footer}<span>Page 10 of 10</span></div></div><div className="report-measure-blocks">{[...content.core.flatMap(c=>c.variants),...content.extras].map(block=><div key={block.id} data-block-id={block.id}>{block.node}</div>)}</div></div>
  {!fits&&<p role="alert" className="report-controls">The selected content cannot fit legibly within {limit} pages. Increase the page limit or select fewer categories. Nothing has been clipped; the complete draft remains available below.</p>}
  {!layout&&fits&&<p role="status" className="report-controls">Preparing page-limited layout…</p>}
  {layout&&<><p className="report-controls report-pagination-status" role="status">Print preview: {layout.pages.length} of {limit} maximum pages. Key findings from every selected category are included. Full evidence is available below.</p><div className="report-pages">{layout.pages.map((page,i)=><section className="report-page" key={i} aria-label={`Report page ${i+1} of ${layout.pages.length}`}>{header}<div className="report-page-body">{page.map(b=><div className="report-page-item" key={b.id}>{b.node}</div>)}</div><div className="report-page-footer">{footer}<span>Page {i+1} of {layout.pages.length}</span></div></section>)}</div></>}
 </>;
}

export function ReportPages(props:{report:EngagementReport;limit:number;onLayout:(state:ReportLayout)=>void}){
 return props.report.document?<TeamReportPages report={props.report} onLayout={props.onLayout}/>:props.report.scope.organization_wide?<OrganizationReportPages report={props.report} onLayout={props.onLayout}/>:<LegacyReportPages {...props}/>;
}
