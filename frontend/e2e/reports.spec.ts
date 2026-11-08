/** Offline UI validation only: report generation endpoints use labelled test fixtures. */
import {test,expect,type Page} from '@playwright/test';
import {cachedDetectionFixture} from './ai-fixture';
// Drain in-flight offline callbacks before Playwright closes their request context.
test.afterEach(async({page})=>{await page.unrouteAll({behavior:'wait'});});
async function fixture(page:Page){
 await cachedDetectionFixture(page);
 const calls:{scope:URLSearchParams;body:any}[]=[];
 const control={fail:false,delay:0};
 await page.route(/\/api\/ai\/report\?/,async route=>{
  const scope=new URL(route.request().url()).searchParams;
  const body=route.request().postDataJSON();calls.push({scope,body});
  if(control.delay)await new Promise(r=>setTimeout(r,control.delay));
  if(control.fail)return route.fulfill({status:503,json:{detail:'Offline report generation failure; no real API call made.'}});
  const year=Number(scope.get('year')),team=scope.get('team_id')!;
  const scores=await(await page.request.get(`/api/scores?team_id=${team}&year=${year}`)).json();
  const teams=team==='all'?scores.team_scores:[scores.team_scores.find((t:any)=>t.team_id===team)];
  return route.fulfill({json:{title:'Offline report UI fixture',scope:{team_id:team,team_name:team==='all'?'Willowmere Health — All Teams':teams[0].team_name,year,organization_wide:team==='all'},audience:body.audience,audience_label:{myself:'Myself',senior_leadership:'Senior Leadership',employees:'Employees I Manage'}[body.audience as string],target_pages:body.pages,generated_at:'2026-11-07T12:00:00-05:00',cached:false,selected_content:body.content,
   sections:body.content.map((category:string)=>({category,heading:'Report section: '+category,paragraphs:['Explicit offline report fixture for interface testing.'],bullets:[],evidence:[{id:'test',label:'Verified offline evidence'}],citations:[]})),
   availability:{},limitations:['Recorded progress is not proof of survey improvement.'],figures:{
    ...(body.content.includes('descriptive')?{descriptive:{overall:scores.overall,benchmark_overall:3.5,respondents:scores.respondents,
     questions:Object.entries(scores.questions).map(([question,q]:[string,any])=>({question,wording:'Survey question',mean:q.mean,benchmark_mean:q.benchmark_mean,gap:q.gap,change_from_previous:null})),history:scores.history.filter((h:any)=>h.year<=year),
     recorded_progress:teams.map((t:any)=>({team_name:t.team_name,done:0,total:5,questions:{}})),question_progress:[]}}:{}),
    ...(body.content.includes('relationships')?{relationships:team==='all'?{detection_counts:{'Unique Relationship':2},question_coverage:[]}:[]}:{})
   }}});
 });
 return {calls,control};
}
test('Report is immediately left of filters, inherits scope and has accessible options',async({page})=>{
 const {calls}=await fixture(page);await page.goto('/');
 const button=page.getByRole('button',{name:'Report',exact:true});
 await expect(button).toBeVisible();
 const reportBox=await button.boundingBox(),teamBox=await page.getByLabel('Team',{exact:true}).boundingBox();
 expect(reportBox!.x+reportBox!.width).toBeLessThanOrEqual(teamBox!.x);
 await button.click();const dialog=page.getByRole('dialog',{name:'AI-Generated Report'});
 await expect(dialog).toContainText('Nursing · 2026');expect(calls).toHaveLength(0);
 await expect(dialog.getByLabel('Number of Pages')).toHaveValue('2');
 await expect(dialog.getByRole('checkbox')).toHaveCount(5);
 await dialog.getByLabel('Intended Audience').selectOption('senior_leadership');
 await dialog.getByLabel('Number of Pages').fill('1');
 await dialog.getByRole('checkbox',{name:'Detected Relationship Details',exact:true}).uncheck();
 await dialog.getByRole('button',{name:'Generate report',exact:true}).click();
 await expect(page.getByRole('article',{name:'Generated engagement report'})).toBeVisible();
 expect(calls).toHaveLength(1);expect(calls[0].scope.get('team_id')).toBe('WH-O01-T01');expect(calls[0].scope.get('year')).toBe('2026');
 expect(calls[0].body).toEqual({pages:1,audience:'senior_leadership',content:['descriptive','relationships','questions','feedback']});
 await expect(dialog.getByRole('button',{name:'Print / Save PDF'})).toBeVisible();
 await page.keyboard.press('Escape');await expect(dialog).toHaveCount(0);await expect(button).toBeFocused();
});
test('All Teams is available in Engagement Progress and the next report uses changed year',async({page})=>{
 const {calls}=await fixture(page);await page.goto('/');
 await page.getByLabel('Team',{exact:true}).selectOption('all');
 await page.getByLabel('Survey year',{exact:true}).selectOption('2024');
 await expect(page.getByRole('heading',{name:'Organization-wide engagement'})).toBeVisible();
 await page.getByRole('button',{name:'Report',exact:true}).click();
 const dialog=page.getByRole('dialog');await expect(dialog).toContainText('All teams · 2024 · Organization-wide report');
 await dialog.getByRole('button',{name:'Generate report',exact:true}).click();
 await expect(dialog.locator('.report-pages').getByRole('heading',{name:'Team progress · findings addressed'})).toBeVisible();
 expect(calls[0].scope.get('team_id')).toBe('all');expect(calls[0].scope.get('year')).toBe('2024');
 await expect(dialog.locator('.report-pages progress')).toHaveCount(11);
 await expect(dialog.locator('.network')).toHaveCount(0);
});
test('Loading, error, explicit retry and previous report preservation',async({page})=>{
 const {calls,control}=await fixture(page);await page.goto('/');
 await page.getByRole('button',{name:'Report',exact:true}).click();const dialog=page.getByRole('dialog');
 control.delay=500;await dialog.getByRole('button',{name:'Generate report',exact:true}).click();
 await expect(dialog.getByRole('status')).toContainText('Generating a report');
 await expect(dialog.getByRole('article')).toBeVisible();
 control.fail=true;await dialog.getByRole('button',{name:'Generate report'}).click();
 await expect(dialog.getByRole('alert')).toContainText('Your previous report is still shown below');
 await expect(dialog.getByRole('article')).toBeVisible();expect(calls).toHaveLength(2);
 control.fail=false;await dialog.getByRole('button',{name:'Generate report'}).click();await expect(dialog.getByRole('alert')).toHaveCount(0);
 await expect(dialog.getByRole('button',{name:'Print / Save PDF'})).toBeEnabled();expect(calls).toHaveLength(3);
});
test('Unselected content stays absent and closing pending work cannot show another scope',async({page})=>{
 const {calls,control}=await fixture(page);await page.goto('/');
 await page.getByRole('button',{name:'Report',exact:true}).click();let dialog=page.getByRole('dialog');
 for(const box of await dialog.getByRole('checkbox').all())await box.uncheck();
 await expect(dialog.getByRole('button',{name:'Generate report',exact:true})).toBeDisabled();
 await dialog.getByRole('checkbox',{name:'Detection Relationships',exact:true}).check();
 control.delay=700;await dialog.getByRole('button',{name:'Generate report',exact:true}).click();
 await dialog.getByRole('button',{name:'Close report'}).click();
 await page.getByLabel('Team',{exact:true}).selectOption('WH-O01-T02');
 await page.getByRole('button',{name:'Report',exact:true}).click();dialog=page.getByRole('dialog');
 await expect(dialog).toContainText('Emergency Services · 2026');
 await page.waitForTimeout(800);await expect(dialog.getByRole('article')).toHaveCount(0);expect(calls).toHaveLength(1);
});
for(const width of [1440,768,390])test(`report is readable, keyboard accessible and printable at ${width}px`,async({page})=>{
 await fixture(page);await page.setViewportSize({width,height:960});await page.goto('/');
 await page.getByRole('button',{name:'Report',exact:true}).click();const dialog=page.getByRole('dialog');
 await dialog.getByRole('button',{name:'Generate report',exact:true}).click();await expect(dialog.getByRole('article')).toBeVisible();
 const fit=await dialog.evaluate(d=>d.scrollWidth<=d.clientWidth+1);expect(fit).toBe(true);
 await dialog.getByLabel('Intended Audience').focus();await page.keyboard.press('Tab');
 expect(await dialog.evaluate(d=>d.contains(document.activeElement))).toBe(true);
 await expect(dialog.getByRole('button',{name:'Print / Save PDF'})).toBeEnabled();
 await page.evaluate(()=>document.body.classList.add('printing-engagement-report'));await page.emulateMedia({media:'print'});
 await expect(dialog.getByRole('article')).toBeVisible();await expect(page.locator('#root')).toBeHidden();
 await expect(dialog.locator('.report-controls').first()).toBeHidden();
 await page.emulateMedia({media:'screen'});await page.evaluate(()=>document.body.classList.remove('printing-engagement-report'));
});

test('report print exports a PDF without dashboard or configuration controls',async({page})=>{
 await fixture(page);await page.goto('/');await page.getByRole('button',{name:'Report',exact:true}).click();
 const dialog=page.getByRole('dialog');await dialog.getByRole('button',{name:'Generate report',exact:true}).click();
 await expect(dialog.getByRole('article')).toBeVisible();
 await expect(dialog.getByRole('button',{name:'Print / Save PDF'})).toBeEnabled();
 await page.evaluate(()=>document.body.classList.add('printing-engagement-report'));
 await page.emulateMedia({media:'print'});
 const pdf=await page.pdf({path:'/private/tmp/iq12-report-print-fixture.pdf',format:'A4',printBackground:true});
 expect(pdf.subarray(0,4).toString()).toBe('%PDF');
 expect(pdf.byteLength).toBeGreaterThan(2000);
});

test('captured real GWU report renders and exports with current evidence binding (offline replay)',async({page})=>{
 test.skip(!process.env.IQ12_REAL_REPORT_REPLAY,'Requires an explicitly supplied captured real report; never generates one.');
 const {readFileSync}=await import('node:fs');
 const report=JSON.parse(readFileSync(process.env.IQ12_REAL_REPORT_REPLAY!,'utf8'));
 const {accessibilityFixture}=await import('./accessibility-fixture');await accessibilityFixture(page);
 await page.route(/\/api\/ai\/report\?/,route=>route.fulfill({json:report}));
 await page.goto('/');await page.getByLabel('Team',{exact:true}).selectOption(report.scope.team_id);
 await page.getByRole('button',{name:'Report',exact:true}).click();const dialog=page.getByRole('dialog');
 await dialog.getByLabel('Intended Audience').selectOption(report.audience);await dialog.getByLabel('Number of Pages').fill(String(report.target_pages));
 for(const label of ['Descriptive Survey Results','Detected Relationship Details','Detection Relationships’ Key Suggested Questions','Detected Relationships’ Key Notes/Feedback'])await dialog.getByRole('checkbox',{name:label,exact:true}).uncheck();
 await dialog.getByRole('button',{name:'Generate report',exact:true}).click();
 await expect(dialog.getByRole('article')).toContainText('Pharmacy');
 await expect(dialog.getByRole('article')).toContainText('not because of item score directions');
 await dialog.locator('.report-full-details > summary').click();
 await expect(dialog.getByRole('article')).toContainText('4 key relationships selected');
 await dialog.locator('.report-full-details > summary').click();
 await expect(dialog.getByRole('article')).not.toContainText('No manager-recorded');
 await expect(dialog.getByRole('button',{name:'Print / Save PDF'})).toBeEnabled();
 await page.evaluate(()=>document.body.classList.add('printing-engagement-report'));
 await page.emulateMedia({media:'print'});
 await page.pdf({path:'/private/tmp/iq12-actual-report-preview.pdf',format:'A4',printBackground:true});
});
