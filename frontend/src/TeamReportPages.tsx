import {Fragment,useEffect} from 'react';
import type {EngagementReport} from './Report';
import type {ReportLayout} from './ReportPages';

type Item={title:string;paragraph:string;questions?:string[]};
type Detail={group:string;item:string;wording:string;score:string;benchmark:string;gap:string;change:string;status:string};
export type TeamSection={kind:string;title:string;number?:number;paragraphs?:string[];columns?:string[];rows?:(string[]|Detail)[];items?:Item[];questions?:string[];steps?:string[]};
export type TeamDocument={scope:{team_name:string;year:number};audience:string;pages:number;respondents:number;sections:TeamSection[];closing:string;charts:{gap:string;trend:string}};

function ReportTable({section}:{section:TeamSection}){
 const rows=section.rows??[];let last='';
 return <div className="team-report-table-scroll"><table className={`team-report-table team-report-${section.kind}`}><thead><tr>{section.columns?.map((c,i)=><th key={i}>{c}</th>)}</tr></thead><tbody>{rows.map((r,i)=>{
  if(Array.isArray(r))return <tr key={i}>{r.map((v,j)=><td key={j} className={v==='Above'?'status-above':v==='Below'?'status-below':''}>{v}</td>)}</tr>;
  const group=r.group!==last?r.group:null;last=r.group;
  return <Fragment key={i}>{group&&<tr className="report-group-row"><th colSpan={6}>{group}</th></tr>}<tr><th>{r.item}<small>{r.wording}</small></th><td>{r.score}</td><td>{r.benchmark}</td><td>{r.gap}</td><td>{r.change}</td><td className={r.status==='Above'?'status-above':r.status==='Below'?'status-below':''}>{r.status}</td></tr></Fragment>;
 })}</tbody></table></div>;
}

export function TeamReportPages({report,onLayout}:{report:EngagementReport;onLayout:(state:ReportLayout)=>void}){
 const doc=report.document!;
 useEffect(()=>onLayout({ready:true,fits:true,pages:doc.pages,limit:doc.pages,omitted:0}),[doc,onLayout]);
 const audience={myself:'Team manager',senior_leadership:'Senior leadership',employees:'Our team'}[doc.audience]??'Team manager';
 return <div className="team-report-sheet"><div className="team-report-running">IQ¹² · Team engagement report <span>Willowmere Health · {doc.scope.team_name} · {doc.scope.year}</span></div>
  <div className="team-report-kicker">Willowmere Health · IQ¹² Team Insights</div>
  <h2>{doc.scope.team_name} Team Engagement Report · {doc.scope.year}</h2>
  <p className="team-report-meta">Respondents: {doc.respondents} · Benchmark: {doc.scope.year} healthcare teams · Prepared for: {audience}</p>
  {doc.sections.map((section,index)=><section key={index} className="team-report-section"><h3>{section.number?`${section.number}   `:''}{section.title}</h3>
   {section.paragraphs?.map((p,i)=><p key={i}>{p}</p>)}
   {['table','actions','followup','detail','appendix_table'].includes(section.kind)&&<ReportTable section={section}/>}
   {section.kind==='gap_chart'&&<img src={doc.charts.gap} alt="Question score gaps compared with the healthcare benchmark"/>}
   {section.kind==='trend'&&<img className="trend-chart" src={doc.charts.trend} alt="Team and healthcare benchmark engagement trend by year"/>}
   {section.items?.map((item,i)=><div className="team-report-subsection" key={i}><h4>{section.kind==='findings'&&section.number?`${section.number}.${i+1} `:''}{item.title}</h4><p>{item.paragraph}</p></div>)}
   {section.steps&&<ol>{section.steps.map((s,i)=><li key={i}>{s}</li>)}</ol>}
   {section.questions&&<ol>{section.questions.map((q,i)=><li key={i}>{q}</li>)}</ol>}
  </section>)}
  <p className="team-report-closing">{doc.closing}</p>
  <footer className="team-report-running">Confidential · team-level results only</footer>
 </div>;
}
