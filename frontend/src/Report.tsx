import {useEffect,useId,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import {Download,FileText,LoaderCircle,Printer,X} from 'lucide-react';
import {api,params,APIError} from './api';
import {Sources} from './components';
import {ReportPages,type ReportLayout} from './ReportPages';
import {format,technicalFormat} from './presentation';
import type {Citation} from './types';
import type {TeamDocument} from './TeamReportPages';

const categories=[
 ['descriptive','Descriptive Survey Results'],
 ['relationships','Detection Relationships'],
 ['details','Detected Relationship Details'],
 ['questions',"Detection Relationships’ Key Suggested Questions"],
 ['feedback',"Detected Relationships’ Key Notes/Feedback"],
] as const;
const REPORT_WAIT_MS=120_000;
const REPORT_TRANSIENT_ATTEMPTS=3;
type Category=typeof categories[number][0];
type Audience='myself'|'senior_leadership'|'employees';
type QuestionScore={question:string;wording:string;mean:number;benchmark_mean:number;gap:number;change_from_previous:number|null};
type Section={data_available?:boolean;category:Category;heading:string;paragraphs:string[];bullets:string[];evidence:{id:string;label:string}[];citations:Citation[]};
type Descriptive={overall:number;benchmark_overall:number;respondents:number;questions:QuestionScore[];
 history:{year:number;overall:number}[];
 recorded_progress:{team_name:string;done:number;total:number;questions:Record<string,{done:number;total:number}>}[];
 question_progress:{question:string;score_change:number|null;recorded_addressed:number;recorded_total:number;team_changes:{team_name:string;change:number}[]}[]};
type Relationship={label:string;type:string;questions:Record<string,string>;edges?:{a:string;b:string;team_r:number;benchmark_r:number}[];score_tests?:Record<string,{p_value:number;t_statistic:number;df:number;team_n:number;benchmark_n:number}>;statistical_evidence?:Record<string,string|number>};
type OrganizationRelationships={detection_counts:Record<string,number>;question_coverage:{question:string;teams:{team_name:string;displayed_relationships:number;by_type:Record<string,number>}[]}[]};
type Action={team_name:string;questions:string[];kind:string;addressed:boolean|null;text:string;date:string;current_displayed_relationship:boolean};
export type EngagementReport={title:string;scope:{team_id:string;team_name:string;year:number;organization_wide:boolean};audience_label:string;audience:Audience;target_pages:number;generated_at:string;cached:boolean;
 report_id?:string;document?:TeamDocument;
 sections:Section[];selected_content:Category[];limitations:string[];availability:Record<string,{available:boolean}>;
 figures:{descriptive?:Descriptive;relationships?:Relationship[]|OrganizationRelationships;details?:Relationship[]|OrganizationRelationships;
 questions?:{evidence_id:string;label:string;suggested_questions:string[];saved_at:string}[];
 feedback?:{recent_activity:Action[];activity_count:number;older_entries_not_shown:number}}};

function signed(n:number|null){return n===null?'No earlier survey':`${n>0?'+':''}${format(n)}`;}
function teamChanges(changes:{team_name:string;change:number}[]){
 const increased=changes.filter(t=>t.change>0).sort((a,b)=>b.change-a.change);
 const decreased=changes.filter(t=>t.change<0).sort((a,b)=>a.change-b.change);
 const list=(items:typeof changes)=>items.slice(0,3).map(t=>`${t.team_name} (${signed(t.change)})`).join(', ')+(items.length>3?`; ${items.length-3} others`:'');
 return <>{increased.length>0&&<span>Higher: {list(increased)}. </span>}{decreased.length>0&&<span>Lower: {list(decreased)}. </span>}{!increased.length&&!decreased.length&&'No available change.'}</>;
}
function SurveyFigures({data,organization}:{data:Descriptive;organization:boolean}){
 return <div className="report-exhibits">
  <div className="report-score-comparison"><h4>Overall engagement · Q01–Q12</h4>
   <div><span>Selected results: <strong>{format(data.overall)} / 5</strong></span><meter min={1} max={5} value={data.overall} aria-label="Overall engagement score"/></div>
   <div><span>Healthcare benchmark: <strong>{format(data.benchmark_overall)} / 5</strong></span><meter min={1} max={5} value={data.benchmark_overall} aria-label="Overall healthcare benchmark"/></div>
   <p>Q00 satisfaction is separate. {data.respondents.toLocaleString()} responses.</p>
  </div>
  <div className="table-scroll"><table className="report-table"><caption>Question scores and descriptive changes</caption><thead><tr><th>Question</th><th>Selected results</th><th>Healthcare benchmark</th><th>Gap</th><th>Change from prior year</th></tr></thead><tbody>{data.questions.map(q=><tr key={q.question}><th>{q.question}<span className="report-question-wording">{q.wording}</span></th><td>{format(q.mean)}</td><td>{format(q.benchmark_mean)}</td><td>{signed(q.gap)}</td><td>{signed(q.change_from_previous)}</td></tr>)}</tbody></table></div>
  <p className="report-caption">Largest gaps indicate descriptive priorities, not causal impact. Rounding can hide small differences; calculations use full precision.</p>
  <div className="report-history"><h4>Historical engagement scores</h4>{data.history.map(h=><div key={h.year}><span>{h.year}</span><meter min={1} max={5} value={h.overall} aria-label={`Engagement score ${h.year}`}/><strong>{format(h.overall)}</strong></div>)}</div>
  <h4>{organization?'Team progress':'Recorded progress'} · findings addressed</h4>
  <p>Manager-recorded status, not measured improvement or proof of resolution.</p>
  <div className="report-progress-list">{data.recorded_progress.map(t=><div className="report-progress-row" key={t.team_name}><strong>{t.team_name}</strong>{t.total>0?<progress max={t.total} value={t.done} aria-label={`${t.team_name}: recorded findings addressed`} aria-valuetext={`${t.done} of ${t.total} findings addressed`}/>:<span>No tracked findings</span>}<span>{t.done} / {t.total}</span></div>)}</div>
  {organization&&<><div className="table-scroll"><table className="report-table"><caption>Question-level progress across teams</caption><thead><tr><th>Question</th><th>Organization score change</th><th>Teams contributing to descriptive change</th><th>Recorded issues addressed</th></tr></thead><tbody>{data.question_progress.map(q=><tr key={q.question}><th>{q.question}</th><td>{signed(q.score_change)}</td><td>{teamChanges(q.team_changes)}</td><td>{q.recorded_addressed} / {q.recorded_total}</td></tr>)}</tbody></table></div><p className="report-caption">Up to three largest team increases and decreases per question are shown. Question totals overlap when a relationship includes several questions; do not sum them as distinct issues. Survey changes do not prove manager actions caused improvement.</p></>}
 </div>;
}
function RelationshipFigures({data,detailed,technical,selectedLabels}:{data:Relationship[]|OrganizationRelationships;detailed:boolean;technical:boolean;selectedLabels:Set<string>}){
 const total=Array.isArray(data)?data.length:0;
 if(Array.isArray(data))data=data.filter(item=>selectedLabels.has(item.label));
 if(!Array.isArray(data))return <div className="report-exhibits"><h4>Organization relationship coverage</h4>{!detailed&&<ul>{Object.entries(data.detection_counts).map(([type,count])=><li key={type}>{type}: {count} displayed findings across teams</li>)}</ul>}{detailed&&<div className="table-scroll"><table className="report-table"><thead><tr><th>Question</th><th>Teams with displayed relationships</th></tr></thead><tbody>{data.question_coverage.map(q=><tr key={q.question}><th>{q.question}</th><td>{q.teams.filter(t=>t.displayed_relationships>0).map(t=>`${t.team_name} (${t.displayed_relationships})`).join('; ')||'None'}</td></tr>)}</tbody></table></div>}<p>Counts are question-level coverage, not independent organization-wide significance tests or networks.</p></div>;
 if(!detailed)return <div className="report-exhibits"><p>{data.length} key relationships selected from {total} displayed relationships. The full inventory remains in Engagement Progress.</p><ul>{data.map(item=><li key={item.label}>{item.label}</li>)}</ul></div>;
 return <div className="report-exhibits">{data.map((item,index)=><div className="report-relationship" key={item.label+index}><h4>{item.label}</h4><ul>{Object.entries(item.questions).map(([q,wording])=><li key={q}>{q} · {wording}</li>)}</ul>{detailed&&technical&&item.edges&&<div className="table-scroll"><table className="report-table"><thead><tr><th>Questions</th><th>Team r</th><th>Benchmark r</th></tr></thead><tbody>{item.edges.map(e=><tr key={e.a+e.b}><td>{e.a} / {e.b}</td><td>{format(e.team_r,2)}</td><td>{format(e.benchmark_r,2)}</td></tr>)}</tbody></table>{item.score_tests&&<table className="report-table"><caption>Welch evidence · two-sided comparisons</caption><thead><tr><th>Question</th><th>p-value</th><th>t</th><th>df</th><th>Team / benchmark n</th></tr></thead><tbody>{Object.entries(item.score_tests).map(([q,test])=><tr key={q}><th>{q}</th><td>{technicalFormat(test.p_value)}</td><td>{technicalFormat(test.t_statistic)}</td><td>{technicalFormat(test.df)}</td><td>{test.team_n} / {test.benchmark_n}</td></tr>)}</tbody></table>}{item.statistical_evidence&&<dl className="report-inference">{Object.entries(item.statistical_evidence).map(([key,value])=><div key={key}><dt>{{p_value:'Qualification p-value',raw_fisher_p_value:'Raw Fisher p-value',bh_adjusted_p_value:'BH-adjusted p-value',bh_family_size:'BH family size',qualification_method:'Qualification method'}[key]??key.replaceAll('_',' ')}</dt><dd>{typeof value==='number'?technicalFormat(value):value}</dd></div>)}</dl>}</div>}</div>)}</div>;
}
function FullReportDocument({report}:{report:EngagementReport}){
 const printed=new Set<Category>();
 return <div className="report-full-content">
  <header className="report-cover"><div className="report-wordmark">IQ<sup>12</sup><span>WORKPLACE INTELLIGENCE</span></div><h2>{report.title}</h2><p>{report.scope.year} survey · {report.audience_label} · Target: {report.target_pages} {report.target_pages===1?'page':'pages'}</p><p>Generated {new Date(report.generated_at).toLocaleString()}{report.cached?' · Cached result':''}</p></header>
  {report.sections.map((section,index)=>{
   const showExhibit=!printed.has(section.category);printed.add(section.category);
   const relationships=report.figures[section.category==='details'?'details':'relationships'];
   const selectedIds=new Set(report.sections.filter(s=>s.category==='questions').flatMap(s=>s.evidence.map(e=>e.id)));
   return <section className="report-section" key={index}><h3>{section.heading}</h3>{section.data_available===false&&<p className="report-caption">Verified data availability</p>}{section.paragraphs.map((p,i)=><p key={i}>{p}</p>)}{section.bullets.length>0&&<ul>{section.bullets.map((b,i)=><li key={i}>{b}</li>)}</ul>}
    {showExhibit&&section.category==='descriptive'&&report.figures.descriptive&&<SurveyFigures data={report.figures.descriptive} organization={report.scope.organization_wide}/>}
    {showExhibit&&(section.category==='relationships'||section.category==='details')&&relationships&&<RelationshipFigures data={relationships} detailed={section.category==='details'} technical={report.audience==='myself'} selectedLabels={new Set(report.sections.filter(s=>s.category===section.category).flatMap(s=>s.evidence.map(e=>e.label)))}/>}
    {showExhibit&&section.category==='questions'&&report.figures.questions?.filter(q=>selectedIds.has(q.evidence_id)).map(q=><div className="report-question-set" key={q.evidence_id}><h4>{q.label}</h4><ol>{q.suggested_questions.map((text,i)=><li key={i}>{text}</li>)}</ol><small>Previously generated suggestions · {new Date(q.saved_at).toLocaleDateString()}</small></div>)}
    {showExhibit&&section.category==='feedback'&&<div><h4>Recent action log · newest first</h4>{!report.figures.feedback?.recent_activity.length&&<p>No recorded actions are available for this scope.</p>}<ol className="report-action-log">{report.figures.feedback?.recent_activity.slice(0,report.target_pages*3).map((a,i)=><li key={i}><strong>{a.team_name} · {a.questions.join(' / ')||'Engagement area'}</strong><time dateTime={a.date}>{new Date(a.date).toLocaleString()}</time><p>{a.kind==='completion'?(a.addressed?'Manager marked the finding addressed.':'Manager reopened the finding.'):a.kind==='note'?'Manager saved a note.':'Manager updated feedback.'}{!a.current_displayed_relationship?' Historical or question-level activity; not reassigned to a displayed relationship.':''}</p>{a.text&&<p>Manager-recorded observation: {a.text.length>300?a.text.slice(0,300).replace(/\s+\S*$/,'')+'… (excerpt)':a.text}</p>}</li>)}</ol>{report.figures.feedback&&((report.figures.feedback.older_entries_not_shown??0)+Math.max(0,report.figures.feedback.recent_activity.length-report.target_pages*3))>0&&<p>{(report.figures.feedback.older_entries_not_shown??0)+Math.max(0,report.figures.feedback.recent_activity.length-report.target_pages*3)} older entries are not included in this recent log.</p>}</div>}
    <Sources citations={section.citations}/>
   </section>;
  })}
  <footer className="report-limitations"><h3>Interpretation and scope</h3><ul>{report.limitations.map(text=><li key={text}>{text}</li>)}</ul></footer>
 </div>;
}

const ignoreReportLayout=(_state:ReportLayout)=>{};
export function ReportDocument({report,pageLimit=report.target_pages,onLayout=ignoreReportLayout}:{report:EngagementReport;pageLimit?:number;onLayout?:(state:ReportLayout)=>void}){
 return <article className="engagement-report" aria-label="Generated engagement report">
  <ReportPages report={report} limit={pageLimit} onLayout={onLayout}/>
  {!report.document&&<details className="report-full-details report-controls"><summary>Full report evidence</summary><FullReportDocument report={report}/></details>}
 </article>;
}

export function ReportLauncher({team,teamName,year}:{team:string;teamName:string;year:number}){
 const [open,setOpen]=useState(false),[pages,setPages]=useState(2),[audience,setAudience]=useState<Audience>('myself');
 const [busy,setBusy]=useState(false),[wordBusy,setWordBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState(''),[waiting,setWaiting]=useState(false),[report,setReport]=useState<EngagementReport|null>(null);
 const [layout,setLayout]=useState<ReportLayout>({ready:false,fits:false,pages:0,limit:2,omitted:0});
 const dialog=useRef<HTMLDialogElement>(null),trigger=useRef<HTMLButtonElement>(null),request=useRef(0);
 const heading=useId();
 useEffect(()=>()=>{request.current++;},[]);
 useEffect(()=>{request.current++;setReport(null);setError('');setNotice('');setWaiting(false);},[team,year]);
 useEffect(()=>{if(open){dialog.current?.showModal();return()=>{dialog.current?.close();trigger.current?.focus();};}},[open]);
 function close(){request.current++;setOpen(false);setBusy(false);setWaiting(false);}
 async function generate(){
  if(!Number.isInteger(pages)||pages<1||pages>10){setError('Choose 1–10 pages.');return;}
  const id=++request.current;setBusy(true);setError('');setNotice('');setWaiting(false);
  const deadline=performance.now()+REPORT_WAIT_MS;
  let transientAttempts=0;
  try{
   while(request.current===id){
    try{
     const result=await api<EngagementReport>('/ai/report?'+params(team,year),{pages,audience,content:categories.map(([key])=>key),layout:'analyst'});
     if(request.current===id){if(result.scope.team_id!==team||result.scope.year!==year)throw new Error('The report scope did not match the selected filters.');setReport(result);setWaiting(false);}
     return;
    }catch(e){
     const retryable=e instanceof APIError&&(e.code==='ai_busy'||e.code==='ai_transient');
     if(!retryable)throw e;
     if(e.code==='ai_transient')transientAttempts++;
     const delay=e.retryAfter*1000;
     if(transientAttempts>=REPORT_TRANSIENT_ATTEMPTS||performance.now()+delay>=deadline){
      if(request.current===id)setNotice('The report could not finish after waiting for GWU. Please try Generate report again.');
      return;
     }
     if(request.current===id)setWaiting(true);
     await new Promise<void>(resolve=>setTimeout(resolve,delay));
    }
   }
  }catch(e){if(request.current===id)setError((e as Error).message);}
  finally{if(request.current===id){setBusy(false);setWaiting(false);}}
 }
 async function downloadWord(){
  if(!report?.report_id)return;
  setWordBusy(true);setError('');
  try{
   const response=await fetch('/api/ai/report/docx?'+params(team,year),{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({report_id:report.report_id})});
   if(!response.ok){const data=await response.json();throw new Error(data.detail??'The Word file could not be created.');}
   const blob=await response.blob();const url=URL.createObjectURL(blob);const anchor=document.createElement('a');
   anchor.href=url;anchor.download=team==='all'
    ?`Willowmere_Health_Organization_Engagement_Report_${year}.docx`
    :`${teamName.replace(/[^a-z0-9]+/gi,'_')}_Team_Engagement_Report_${year}.docx`;
   document.body.append(anchor);anchor.click();anchor.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }catch(e){setError((e as Error).message);}finally{setWordBusy(false);}
 }
 function print(){
  if(!layout.ready||!layout.fits)return;
  document.body.classList.add('printing-engagement-report');
  const cleanup=()=>document.body.classList.remove('printing-engagement-report');
  window.addEventListener('afterprint',cleanup,{once:true});
  try{window.print();}catch{cleanup();}
 }
 return <><button ref={trigger} type="button" className="secondary-button report-launch" onClick={()=>setOpen(true)}><FileText size={16}/>Report</button>{open&&createPortal(<dialog ref={dialog} className="modal-overlay native-modal report-dialog" aria-modal="true" aria-labelledby={heading} onCancel={e=>{e.preventDefault();close();}}>
  <section className="modal report-modal"><div className="modal-heading report-controls"><h2 id={heading}>AI-Generated Report</h2><button className="icon-button" aria-label="Close report" onClick={close}><X size={20}/></button></div>
   <div className="report-controls"><p className="report-scope"><strong>{teamName} · {year}</strong>{team==='all'?' · Organization-wide report':''}</p>
   <form className="report-options" onSubmit={e=>{e.preventDefault();generate();}}>
    <div className="report-option-row"><label>Number of Pages<input type="number" min={1} max={10} step={1} required value={Number.isNaN(pages)?'':pages} onChange={e=>{setPages(e.target.value===''?NaN:Number(e.target.value));setReport(null);}}/></label><label>Intended Audience<select value={audience} onChange={e=>{setAudience(e.target.value as Audience);setReport(null);}}><option value="myself">Myself</option><option value="senior_leadership">Senior Leadership</option><option value="employees">Employees I Manage</option></select></label></div>
    <p className="report-caption">The report follows a fixed professional structure and prioritizes supported findings for the requested length.</p>
    <div className="report-actions"><button type="submit" className="primary-button" disabled={busy}>{busy?<><LoaderCircle size={16} className="spin"/>Generating report…</>:'Generate report'}</button>{report&&<button type="button" className="secondary-button" onClick={print} disabled={busy||!layout.ready||!layout.fits}><Printer size={16}/>Print / Save PDF</button>}{report?.report_id&&<button type="button" className="secondary-button" onClick={downloadWord} disabled={busy||wordBusy}><Download size={16}/>{wordBusy?'Preparing Word…':'Download Word (.docx)'}</button>}</div>
   </form>{busy&&<p role="status">{waiting?'Waiting briefly for GWU to continue your report…':`Generating a report for ${teamName}, ${year}. This may take a moment.`}</p>}{notice&&<div className="report-notice" role="status">{notice}{report&&' Your previous report is still shown below.'}</div>}{error&&<div className="ai-error" role="alert">{error}{report&&' Your previous report is still shown below.'}</div>}</div>
   {report&&<ReportDocument report={report} pageLimit={Number.isInteger(pages)&&pages>=1&&pages<=10?pages:report.target_pages} onLayout={setLayout}/>}
  </section>
 </dialog>,document.body)}</>;
}
