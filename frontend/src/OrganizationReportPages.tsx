import {useEffect} from 'react';
import type {EngagementReport} from './Report';
import type {ReportLayout} from './ReportPages';
import {format} from './presentation';

const titles:Record<string,string>={descriptive:'Organization results',relationships:'Relationship overview',
 details:'Question-level relationship coverage',questions:'Suggested questions',feedback:'Recent action log'};

export function OrganizationReportPages({report,onLayout}:{report:EngagementReport;onLayout:(state:ReportLayout)=>void}){
 useEffect(()=>onLayout({ready:true,fits:true,pages:report.target_pages,limit:report.target_pages,omitted:0}),[report,onLayout]);
 const d=report.figures.descriptive;
 const audience={myself:'Team manager',senior_leadership:'Senior leadership',employees:'Our team'}[report.audience]??'Team manager';
 return <div className="team-report-sheet organization-analyst-report">
  <div className="team-report-running">IQ¹² · Organization engagement report<span>Willowmere Health · {report.scope.year}</span></div>
  <div className="team-report-kicker">Willowmere Health · IQ¹² Team Insights</div>
  <h2>Organization Engagement Report · {report.scope.year}</h2>
  <p className="team-report-meta">Respondents: {d?.respondents?.toLocaleString()??'—'} · Benchmark: {report.scope.year} healthcare teams · Prepared for: {audience}</p>
  {report.sections.filter(s=>s.data_available!==false).map((section,index)=><section key={section.category} className="team-report-section">
   <h3>{index+1}   {titles[section.category]??section.heading}</h3>
   {section.paragraphs.map((text,i)=><p key={i}>{text}</p>)}
   {section.bullets.length>0&&<ul>{section.bullets.map((text,i)=><li key={i}>{text}</li>)}</ul>}
   {section.category==='descriptive'&&d&&<>
    <table className="team-report-table"><thead><tr><th>Measure</th><th>Organization</th><th>Healthcare benchmark</th></tr></thead><tbody><tr><td>Engagement (Q01–Q12)</td><td>{format(d.overall)}</td><td>{format(d.benchmark_overall)}</td></tr></tbody></table>
    <div className="team-report-table-scroll"><table className="team-report-table"><thead><tr><th>Question</th><th>Score</th><th>Benchmark</th><th>Gap</th></tr></thead><tbody>{d.questions.map(q=><tr key={q.question}><td>{q.question} {q.wording}</td><td>{format(q.mean)}</td><td>{format(q.benchmark_mean)}</td><td>{q.gap>=0?'+':''}{format(q.gap)}</td></tr>)}</tbody></table></div>
    <h4>Historical engagement</h4><p>{d.history.map(wave=>`${wave.year}: ${format(wave.overall)}`).join(' · ')}</p>
    <h4>Team progress · findings addressed</h4>{d.recorded_progress.map(t=><div className="report-page-progress" key={t.team_name}><div><span>{t.team_name}</span><progress value={t.done} max={t.total||1} aria-label={`${t.team_name}: recorded findings addressed`}/><span>{t.done}/{t.total}</span></div></div>)}
    <h4>Question-level progress across teams</h4><div className="team-report-table-scroll"><table className="team-report-table"><thead><tr><th>Question</th><th>Change from prior year</th><th>Teams with score changes</th><th>Recorded issues addressed</th></tr></thead><tbody>{d.question_progress.map(row=><tr key={row.question}><td>{row.question}</td><td>{row.score_change===null?'—':`${row.score_change>=0?'+':''}${format(row.score_change)}`}</td><td>{row.team_changes.map(t=>`${t.team_name} ${t.change>=0?'+':''}${format(t.change)}`).join('; ')||'—'}</td><td>{row.recorded_addressed}/{row.recorded_total}</td></tr>)}</tbody></table></div>
   </>}
   {section.category==='relationships'&&report.figures.relationships&&!Array.isArray(report.figures.relationships)&&<p>{Object.entries(report.figures.relationships.detection_counts).map(([name,count])=>`${name}: ${count}`).join(' · ')}</p>}
   {section.category==='details'&&report.figures.details&&!Array.isArray(report.figures.details)&&<div className="team-report-table-scroll"><table className="team-report-table"><thead><tr><th>Question</th><th>Teams with displayed relationships</th></tr></thead><tbody>{report.figures.details.question_coverage.map(row=><tr key={row.question}><td>{row.question}</td><td>{row.teams.filter(t=>t.displayed_relationships>0).map(t=>t.team_name).join(', ')||'None'}</td></tr>)}</tbody></table></div>}
   {section.category==='questions'&&report.figures.questions?.length&&<ol>{report.figures.questions.filter(q=>section.evidence.some(e=>e.id===q.evidence_id)).slice(0,3).flatMap(q=>q.suggested_questions.slice(0,1)).map((text,i)=><li key={i}>{text}</li>)}</ol>}
   {section.category==='feedback'&&report.figures.feedback?.recent_activity.length&&<ol>{report.figures.feedback.recent_activity.slice(0,10).map((row,i)=><li key={i}>{row.team_name} · {row.questions.join(', ')||'Engagement area'} · {new Date(row.date).toLocaleDateString()} · {row.kind==='completion'?(row.addressed?'Marked addressed':'Reopened'):'Note or feedback recorded'}</li>)}</ol>}
  </section>)}
  <p className="team-report-closing">Organization-level summary. Recorded addressed status does not measure engagement improvement.</p>
  <footer className="team-report-running">Confidential · organization-level results only</footer>
 </div>;
}
