import {test,expect} from '@playwright/test';
import {cachedDetectionFixture} from './ai-fixture';

test('fixed analyst report renders, inherits filters, and offers editable Word download',async({page})=>{
 await cachedDetectionFixture(page);
 const requests:any[]=[];
 await page.route(/\/api\/ai\/report\?/,async route=>{
  const body=route.request().postDataJSON();requests.push(body);
  const scope=new URL(route.request().url()).searchParams;
  const team=scope.get('team_id')!,year=Number(scope.get('year'));
  const scores=await(await page.request.get(`/api/scores?team_id=${team}&year=${year}`)).json();
  const chart='data:image/svg+xml;base64,'+Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="80"><text x="10" y="40">Offline chart fixture</text></svg>').toString('base64');
  await route.fulfill({json:{title:'Nursing Team Engagement Report',scope:{team_id:team,team_name:'Nursing',year,organization_wide:false},
   audience:'myself',audience_label:'Myself',target_pages:body.pages,generated_at:'2026-11-18T00:00:00-05:00',cached:false,
   report_id:'a'.repeat(64),selected_content:body.content,sections:[],figures:{},availability:{},limitations:[],
   document:{scope:{team_name:'Nursing',year},audience:'myself',pages:body.pages,respondents:scores.respondents,
    sections:[{kind:'summary',number:1,title:'Summary',paragraphs:['The team has an area worth discussing.','The team can explore its survey results together.']},
     {kind:'table',number:2,title:'Results at a glance',columns:['Measure','Team this year','Benchmark','Team last year','Status'],rows:[['Engagement (Q01–Q12)','3.3','3.5','3.4','Below']]},
     {kind:'gap_chart',number:3,title:'Scores compared with the benchmark',paragraphs:['Average item scores compared with the benchmark.']}],
    closing:'Team-level results only.',charts:{gap:chart,trend:chart}}}});
 });
 await page.route(/\/api\/ai\/report\/docx\?/,route=>route.fulfill({status:200,body:Buffer.from('PK-fixture'),headers:{'Content-Type':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','Content-Disposition':'attachment; filename="Nursing_Team_Engagement_Report_2026.docx"'}}));
 await page.goto('/');await page.getByRole('button',{name:'Report',exact:true}).click();
 const dialog=page.getByRole('dialog');await expect(dialog.getByRole('checkbox')).toHaveCount(0);
 await dialog.getByRole('button',{name:'Generate report'}).click();
 await expect(dialog.getByRole('heading',{name:'1   Summary'})).toBeVisible();
 await expect(dialog.getByRole('heading',{name:'2   Results at a glance'})).toBeVisible();
 await expect(dialog.locator('.team-report-sheet img')).toHaveCount(1);
 expect(requests[0].layout).toBe('analyst');expect(requests[0].content).toHaveLength(5);
 const downloadPromise=page.waitForEvent('download');await dialog.getByRole('button',{name:'Download Word (.docx)'}).click();
 expect((await downloadPromise).suggestedFilename()).toBe('Nursing_Team_Engagement_Report_2026.docx');
 await expect(dialog.getByRole('button',{name:'Print / Save PDF'})).toBeEnabled();
});

test('temporary GWU interruption keeps report loading without a red error',async({page})=>{
 await cachedDetectionFixture(page);
 let attempts=0;
 await page.route(/\/api\/ai\/report\?/,async route=>{
  attempts++;
  if(attempts===1){
   await route.fulfill({status:503,headers:{'Retry-After':'2'},json:{code:'ai_transient',detail:'The GWU connection was interrupted.'}});
   return;
  }
  const scope=new URL(route.request().url()).searchParams;
  const team=scope.get('team_id')!,year=Number(scope.get('year'));
  await route.fulfill({json:{title:'Nursing Team Engagement Report',scope:{team_id:team,team_name:'Nursing',year,organization_wide:false},
   audience:'myself',audience_label:'Myself',target_pages:2,generated_at:'2026-11-19T00:00:00-05:00',cached:false,
   report_id:'b'.repeat(64),selected_content:[],sections:[],figures:{},availability:{},limitations:[],
   document:{scope:{team_name:'Nursing',year},audience:'myself',pages:2,respondents:220,
    sections:[{kind:'summary',number:1,title:'Summary',paragraphs:['The report is ready.']}],
    closing:'Team-level results only.',charts:{gap:'',trend:''}}}});
 });
 await page.goto('/');await page.getByRole('button',{name:'Report',exact:true}).click();
 const dialog=page.getByRole('dialog');await dialog.getByRole('button',{name:'Generate report'}).click();
 await expect(dialog.getByText('Waiting briefly for GWU to continue your report…')).toBeVisible();
 await expect(dialog.locator('.ai-error')).toHaveCount(0);
 await expect(dialog.getByRole('heading',{name:'1   Summary'})).toBeVisible();
 expect(attempts).toBe(2);
});

test('a real report validation failure stops without an automatic retry',async({page})=>{
 await cachedDetectionFixture(page);
 let attempts=0;
 await page.route(/\/api\/ai\/report\?/,async route=>{
  attempts++;
  await route.fulfill({status:503,json:{detail:'The report did not match the verified finding structure. No automatic retry was made.'}});
 });
 await page.goto('/');await page.getByRole('button',{name:'Report',exact:true}).click();
 const dialog=page.getByRole('dialog');await dialog.getByRole('button',{name:'Generate report'}).click();
 await expect(dialog.locator('.ai-error')).toContainText('verified finding structure');
 expect(attempts).toBe(1);
});
