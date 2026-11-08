import {useEffect, useState, useId} from 'react';
import {api,params} from './api';
import {Sources} from './components';
import {format} from './presentation';
import type {Details,Finding} from './types';

export function CalculationHelp({label,text}:{label:string;text:string}) {
  const [open,setOpen]=useState(false);
  return <span className="calculation-help"><button type="button" aria-label={label} aria-expanded={open} title={text} onClick={()=>setOpen(!open)}>ⓘ</button><span className={open?'help-content open':'help-content'} role="tooltip">{text}</span></span>;
}

export function ScoreNotesCard({group,note,status,busy,generate}:{group:string;note?:Details;status?:{loading:boolean;error:string;waiting?:boolean};busy:boolean;generate:(refresh:boolean)=>void}) {
  const [expanded,setExpanded]=useState(false);
  const contentId=useId();
  useEffect(()=>setExpanded(false),[note]);
  const text=note ? [note.what_it_means,note.why_it_matters,note.potential_impact].filter(Boolean).join(' ') : '';
  const truncated=text.length>160;
  const preview=truncated ? text.slice(0,160).replace(/\s+\S*$/,'')+'…' : text;
  const hasMore=truncated || !!note?.citations.length;
  return <div className="score-note-card"><strong>{group}</strong>
    {status?.loading && <p role="status">{status.waiting ? "Waiting for another AI request to finish…" : "Generating notes…"}</p>}
    {status?.error && <p role="alert" className="ai-error">{status.error}</p>}
    {note && <><div id={contentId} className="score-note-text">{expanded ? <><p>{note.what_it_means}</p><p>{note.why_it_matters}</p>{note.potential_impact && <p>{note.potential_impact}</p>}<Sources citations={note.citations}/></> : <p className="score-note-preview">{preview}</p>}</div>{hasMore && <button className="text-button" aria-expanded={expanded} aria-controls={contentId} onClick={()=>setExpanded(!expanded)}>{expanded?'Show less':'Show more'}</button>}</>}
    <button className="text-button" disabled={busy} onClick={()=>generate(!!note)}>{note?'Refresh notes':status?.error?'Retry notes':status?.loading?'Generating notes…':'Generate notes'}</button>
  </div>;
}

export function RelationshipHistory({team,year,finding}:{team:string;year:number;finding:Finding}) {
  const [data,setData]=useState<any>(null),[error,setError]=useState('');
  useEffect(()=>{let live=true;setData(null);setError('');
    api('/relationship-history?'+params(team,year,finding.id)).then(d=>{if(live)setData(d)}).catch(e=>{if(live)setError(e.message)});
    return()=>{live=false};
  },[team,year,finding.id]);
  return <details className="relationship-history"><summary>Relationship history · 2022–2026</summary>
    <p>Descriptive correlations for the same questions in each annual team and healthcare benchmark sample. Differences over time do not prove a cause or carry completion into another year.</p>
    {error && <p role="alert">{error}</p>}{!data&&!error&&<p role="status">Loading history…</p>}
    {data&&<div className="table-scroll"><table><thead><tr><th>Year</th>{finding.edges.map(e=><th key={e.a+e.b}>{e.a} / {e.b}<br/>Team / benchmark r</th>)}</tr></thead><tbody>{data.history.map((h:any)=><tr key={h.year}><th>{h.year}{h.year===year?' (selected)':''}</th>{h.edges.map((e:any)=><td key={e.a+e.b}>{format(e.team_r, 2)} / {format(e.benchmark_r, 2)}</td>)}</tr>)}</tbody></table></div>}
  </details>;
}
