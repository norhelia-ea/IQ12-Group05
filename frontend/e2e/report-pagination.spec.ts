/** Long-layout fixtures only; no real AI calls or modifications to stored records. */
import {test,expect,type Page} from '@playwright/test';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {a11yData,accessibilityFixture} from './accessibility-fixture';
const labels={descriptive:'Descriptive Survey Results',relationships:'Detection Relationships',details:'Detected Relationship Details',questions:'Key Suggested Questions',feedback:'Key Notes and Feedback'};
async function setup(page:Page,team:string){
 await accessibilityFixture(page);let calls=0;
 const scores=a11yData.scores[`${team}:2026`],teams=team==='all'?a11yData.bootstrap.teams:a11yData.bootstrap.teams.filter((t:any)=>t.team_id===team);
 const items=(team==='all'?[]:a11yData.analysis[`${team}:2026`].inventory).filter((i:any)=>i.displayed&&i.type!=='Score Difference');
 const relations=items.map((r:any)=>({label:r.type+' · '+r.questions.join(' / '),type:r.type,questions:Object.fromEntries(r.questions.map((q:string)=>[q,a11yData.bootstrap.questions.find((i:any)=>i.id===q).text])),edges:r.edges,score_tests:Object.fromEntries(r.questions.map((q:string)=>[q,{p_value:.001,t_statistic:3.1,df:60,team_n:220,benchmark_n:20069}]))}));
 const coverage={detection_counts:{'Connected Strength':2,'Connected Weakness':3,'Unique Relationship':20},question_coverage:a11yData.bootstrap.questions.map((q:any)=>({question:q.id,teams:teams.map((t:any)=>({...t,displayed_relationships:3,by_type:{}}))}))};
 const sentence='Offline pagination fixture: managers can explore the supplied engagement evidence without assuming that changing one area causes another outcome. ';
 let original:any;
 await page.route(/\/api\/ai\/report\?/,route=>{
  calls++;const input=route.request().postDataJSON();original={title:'Offline long report pagination fixture',scope:{team_id:team,team_name:team==='all'?'Willowmere Health — All Teams':'Nursing',year:2026,organization_wide:team==='all'},audience:'myself',audience_label:'Myself',target_pages:input.pages,generated_at:'2026-11-08T10:00:00-05:00',cached:false,selected_content:Object.keys(labels),availability:{},
   sections:Object.entries(labels).map(([category,heading])=>({category,heading,paragraphs:Array.from({length:4},(_,i)=>sentence.repeat(18)+`ORIGINAL-DRAFT-END-${category}-${i}`),bullets:Array.from({length:6},()=>sentence.repeat(3)),evidence:relations.map((r:any,i:number)=>({id:`item-${i}`,label:r.label})),citations:[]})),limitations:['Recorded status is not measured improvement.'],figures:{
    descriptive:{overall:scores.overall,benchmark_overall:3.5,respondents:scores.respondents,questions:Object.entries(scores.questions).map(([question,q]:[string,any])=>({question,wording:'Original survey wording',mean:q.mean,benchmark_mean:q.benchmark_mean,gap:q.gap,change_from_previous:.1})),history:scores.history,
     recorded_progress:teams.map((t:any)=>({team_name:t.team_name,done:1,total:10,questions:{}})),question_progress:a11yData.bootstrap.questions.map((q:any)=>({question:q.id,score_change:.1,recorded_addressed:1,recorded_total:10,team_changes:teams.map((t:any)=>({team_name:t.team_name,change:.1}))}))},
    relationships:team==='all'?coverage:relations,details:team==='all'?coverage:relations,
    questions:relations.map((r:any,i:number)=>({evidence_id:`item-${i}`,label:r.label,suggested_questions:[sentence.repeat(2)+' What matters to you?',sentence.repeat(2)+' What feels different?',sentence.repeat(2)+' What would you retain?'],saved_at:'2026-11-08T10:00:00-05:00'})),
    feedback:{recent_activity:Array.from({length:20},()=>({team_name:'Nursing',questions:['Q00','Q03'],kind:'note',addressed:null,date:'2026-11-08T10:00:00-05:00',text:sentence.repeat(15),current_displayed_relationship:true})),activity_count:20,older_entries_not_shown:0}}};
  return route.fulfill({json:original});
 });
 return {calls:()=>calls,original:()=>original};
}
async function pdf(page:Page,path:string,format:'Letter'|'A4'){
 await expect(page.getByRole('button',{name:'Print / Save PDF'})).toBeEnabled();
 await page.evaluate(()=>document.body.classList.add('printing-engagement-report'));await page.emulateMedia({media:'print'});
 // A late font completion during print must not clear the prepared page plan.
 await page.evaluate(()=>document.fonts.dispatchEvent(new Event('loadingdone')));
 const overflow=await page.locator('.report-pages .report-page-body').evaluateAll(es=>es.map(e=>({height:e.clientHeight,scroll:e.scrollHeight,overflow:getComputedStyle(e).overflow})));
 expect(overflow.length).toBeGreaterThan(0);
 expect(overflow.every(e=>e.scroll<=e.height+1&&e.overflow!=='hidden'),JSON.stringify(overflow)).toBe(true);
 await page.pdf({path,format,printBackground:true,preferCSSPageSize:false});
 await page.emulateMedia({media:'screen'});await page.evaluate(()=>document.body.classList.remove('printing-engagement-report'));
 return JSON.parse(execFileSync(fileURLToPath(new URL('../../.venv/bin/python',import.meta.url)),['-B','-c','import json,sys; from pypdf import PdfReader; r=PdfReader(sys.argv[1]); print(json.dumps({"pages":len(r.pages),"text":"\\n".join(p.extract_text() or "" for p in r.pages)}))',path],{encoding:'utf8'}));
}
for(const team of ['WH-O01-T01','all'])test(`long ${team} report fits 2/6 pages on Letter/A4 without clipping or extra AI`,async({page})=>{
 test.skip(true,'Legacy adjustable-summary pagination was replaced by fixed analyst report sections; the redesign uses separate Word and Chrome PDF checks.');
 const state=await setup(page,team);await page.goto('/');await page.getByLabel('Team',{exact:true}).selectOption(team);
 await page.getByRole('button',{name:'Report',exact:true}).click();const dialog=page.getByRole('dialog');await dialog.getByRole('button',{name:'Generate report',exact:true}).click();
 for(const limit of [2,6]){
  await dialog.getByLabel('Number of Pages').fill(String(limit));await expect(dialog.locator('.report-pagination-status')).toContainText(`of ${limit} maximum pages`);
  const logical=await dialog.locator('.report-pages > .report-page').count();expect(logical).toBeLessThanOrEqual(limit);expect(logical).toBeGreaterThan(0);
  for(const format of ['Letter','A4'] as const){const result=await pdf(page,`/private/tmp/iq12-pages-${team}-${limit}-${format}.pdf`,format);expect(result.pages).toBe(logical);expect(result.pages).toBeLessThanOrEqual(limit);for(const label of Object.values(labels))expect(result.text).toContain(label);expect(result.text).not.toContain('ORIGINAL-DRAFT-END');}
 }
 expect(state.calls()).toBe(1);
 await dialog.locator('.report-full-details > summary').click();await expect(dialog.locator('.report-full-content')).toContainText('ORIGINAL-DRAFT-END-feedback-3');
 expect(await dialog.locator('.report-full-content').evaluate(e=>e.scrollHeight)).toBeGreaterThan(12000);
 expect(state.original().sections[4].paragraphs[3]).toContain('ORIGINAL-DRAFT-END-feedback-3');
});
