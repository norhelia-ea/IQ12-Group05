import {useEffect, useState, useId} from 'react';
import {api,params} from './api';
import {Sources} from './components';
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
  // A short string can still exceed five lines on narrow screens.
  const hasMore=!!note;
  return <div className="score-note-card"><strong>{group}</strong>
    {status?.loading && <p role="status">{status.waiting ? "Waiting for another AI request to finish…" : "Generating notes…"}</p>}
    {status?.error && <p role="alert" className="ai-error">{status.error}</p>}
    {note && <><div id={contentId} className={`score-note-text ${expanded?'expanded':'collapsed'}`}>{expanded ? <><p>{note.what_it_means}</p><p>{note.why_it_matters}</p>{note.potential_impact && <p>{note.potential_impact}</p>}<Sources citations={note.citations}/></> : <p className="score-note-preview">{text}</p>}</div>{hasMore && <button className="text-button" aria-expanded={expanded} aria-controls={contentId} onClick={()=>setExpanded(!expanded)}>{expanded?'Show less':'Show more'}</button>}</>}
    <button className="text-button" disabled={busy} onClick={()=>generate(!!note)}>{note?'Refresh notes':status?.error?'Retry notes':status?.loading?'Generating notes…':'Generate notes'}</button>
  </div>;
}

export function RelationshipHistory({team,year,finding,onSelect}:{team:string;year:number;finding:Finding;onSelect:(year:number,findingId:string)=>void}) {
  const [data,setData]=useState<any>(null),[error,setError]=useState('');
  useEffect(()=>{let live=true;setData(null);setError('');
    api('/relationship-history?'+params(team,year,finding.id)).then(d=>{if(live)setData(d)}).catch(e=>{if(live)setError(e.message)});
    return()=>{live=false};
  },[team,year,finding.id]);
  const present=(data?.history??[]).filter((h:any)=>h.present);
  return <div className="relationship-presence">
    {error && <span role="status">Detection history unavailable</span>}
    {!data&&!error&&<span role="status">Checking prior years…</span>}
    {data&&<span>Detection was present in {present.length ? present.map((h:any,index:number)=><span key={h.year}>{index>0?', ':''}<button type="button" className="year-link" aria-current={h.year===year?'page':undefined} onClick={()=>onSelect(h.year,h.finding_id)}>{h.year}</button></span>) : 'no available year'}</span>}
  </div>;
}

export function ContainedPairHistory({team,year,finding}:{team:string;year:number;finding:Finding}) {
  const [open,setOpen]=useState(false),[data,setData]=useState<any>(null),[error,setError]=useState('');
  const [snapshot,setSnapshot]=useState<any>(null),[loadingSnapshot,setLoadingSnapshot]=useState(false);
  useEffect(()=>{if(!open)return;let live=true;
    api('/notes/contained-pairs?'+params(team,year,finding.id)).then(d=>{if(live)setData(d)}).catch(e=>{if(live)setError(e.message)});
    return()=>{live=false};
  },[open,team,year,finding.id]);
  async function viewSnapshot(pair:any,id:string) {
    setLoadingSnapshot(true);setError('');setSnapshot(null);
    try {const value=await api<any>('/ai/snapshots/'+encodeURIComponent(id)+'?'+params(team,year,pair.id));setSnapshot({...value,pair:pair.questions.join(' / ')});}
    catch(e){setError((e as Error).message);}finally{setLoadingSnapshot(false);}
  }
  return <details className="legacy-feedback" onToggle={e=>{if(e.target===e.currentTarget)setOpen(e.currentTarget.open)}}>
    <summary>Preserved pair notes and history</summary>
    <p>These pairs are grouped into this trio. Their original notes, conversations and completion records remain read-only and do not complete this trio.</p>
    {!data&&!error&&open&&<p role="status">Loading preserved history…</p>}
    {error&&<p role="alert">{error}</p>}
    {data?.pairs.map((pair:any)=><article key={pair.id}>
      <h4>{pair.questions.join(' / ')}</h4>
      <p>Previous pair status: {pair.state?.addressed?'Addressed':pair.state?'Open':'No completion recorded'}. Not counted separately in current progress.</p>
      {pair.state?.feedback&&<p className="saved-note-full">{pair.state.feedback}</p>}
      {!pair.notes.length&&<p>No Saved Notes for this pair.</p>}
      {pair.notes.map((note:any)=><div className="saved-note-full" key={note.note_id}><small>{note.saved_at} · {note.saved_by}</small><p>{note.text}</p></div>)}
      {!!pair.events.length&&<details><summary>Pair activity history</summary>{pair.events.map((event:any,index:number)=><p key={index}>{event.created_at} · {event.kind}{event.addressed!=null?event.addressed?' · Addressed':' · Reopened':''}{event.feedback?' · '+event.feedback:''}</p>)}</details>}
      {!!pair.messages.length&&<details><summary>Pair conversation history</summary>{pair.messages.map((message:any)=><div key={message.id}><small>{message.created_at} · {message.role}</small><p className="saved-note-full">{message.content}</p><Sources citations={message.citations??[]}/></div>)}</details>}
      {pair.snapshots.map((saved:any)=><button className="text-button" key={saved.snapshot_id} disabled={loadingSnapshot} onClick={()=>viewSnapshot(pair,saved.snapshot_id)}>View pair AI snapshot · {saved.created_at}</button>)}
    </article>)}
    {loadingSnapshot&&<p role="status">Loading saved snapshot…</p>}
    {snapshot&&<section aria-label="Preserved pair AI snapshot"><h4>{snapshot.pair} · Saved AI snapshot</h4><small>{snapshot.created_at}</small><p>{snapshot.details.what_it_means}</p><p>{snapshot.details.why_it_matters}</p><p>{snapshot.details.potential_impact}</p><ul>{snapshot.details.questions.map((q:string,i:number)=><li key={i}>{q}</li>)}</ul><Sources citations={snapshot.details.citations??[]}/></section>}
  </details>;
}
