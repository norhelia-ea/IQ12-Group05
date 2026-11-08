import type {Page} from '@playwright/test';
import {readFileSync} from 'node:fs';
export const a11yData=JSON.parse(readFileSync(process.env.IQ12_TEAM_PERFORMANCE_FIXTURE!,'utf8'));
export const longNote={
  what_it_means:'Offline accessibility fixture. A manager can review the supplied question ratings without assuming that every employee has the same experience. '.repeat(7),
  why_it_matters:'The complete note remains available as readable paragraphs, with no change to generated data or statistical evidence. '.repeat(5),
  potential_impact:'A conversation may clarify individual experiences without establishing causation. '.repeat(4),
  questions:['What would you like your manager to understand?','When do you feel heard at work?','How do you experience your work?'],
  citations:[],cached:true,model:'offline-accessibility-fixture',note_ids:[],
};
export async function accessibilityFixture(page:Page){
  let profile='coordinator';
  await page.route('**/api/**',async route=>{
    const url=new URL(route.request().url()),query=url.searchParams,key=`${query.get('team_id')}:${query.get('year')}`;
    const path=url.pathname;
    if(path==='/api/session'){profile=route.request().postDataJSON().profile;return route.fulfill({json:{profile}});}
    if(path==='/api/bootstrap')return route.fulfill({json:{...a11yData.bootstrap,profile,role:profile==='coordinator'?'Cross-team manager':'Team manager',teams:profile==='coordinator'?a11yData.bootstrap.teams:a11yData.bootstrap.teams.filter((t:any)=>t.team_id===profile)}});
    if(path==='/api/scores')return route.fulfill({json:a11yData.scores[key]});
    if(path==='/api/analysis')return route.fulfill({json:a11yData.analysis[key]});
    if(path==='/api/activity'||path==='/api/ai/history')return route.fulfill({json:[]});
    if(path==='/api/notes')return route.fulfill({json:{notes:[{note_id:'00000000-0000-4000-8000-000000000001',text:'Saved note keyboard accessibility fixture. No user records were read or written.',saved_at:'2026-11-07T00:00:00Z',saved_by:'coordinator',snapshot_id:null}],preserved_feedback:null}});
    if(path==='/api/ai/details/cached')return route.fulfill({json:{available:true,details:longNote}});
    if(path==='/api/ai/score-notes')return route.fulfill({json:longNote});
    if(path==='/api/evidence'){
      const run=a11yData.evidence[key];
      return route.fulfill({json:{finding:run.inventory.find((i:any)=>i.id===query.get('finding_id')),active_alpha:run.alpha,coverage_shortfall:null,ladder:run.ladder,benchmark_definition:run.benchmark_definition,qualification_policy:run.qualification_policy,zero_detection_questions:run.zero_detection_questions}});
    }
    if(path==='/api/diagnostics')return route.fulfill({json:{adjustment:'BH',family_size:78,candidates:[]}});
    if(path==='/api/access')return route.fulfill({json:a11yData.bootstrap.teams.map((t:any)=>({...t,enabled:true}))});
    if(path==='/api/daily-tip')return route.fulfill({json:{date:'2026-11-07',timezone:'America/New_York',status:'ready',tip:'Offline research fixture for visual testing only.',error:null,retry_at:null,next_refresh_at:new Date(Date.now()+86400000).toISOString()}});
    return route.fulfill({status:503,json:{detail:'No external or data-writing request is permitted in this accessibility test.'}});
  });
}
