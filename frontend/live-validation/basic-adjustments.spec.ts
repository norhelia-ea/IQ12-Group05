/** Opt-in actual local app acceptance: no response mocks or route interception. */
import {test,expect} from '@playwright/test';
import {writeFileSync} from 'node:fs';
import {hierarchyPalette,ordinal,format} from '../src/presentation';
const enabled=process.env.IQ12_LIVE_VALIDATION==='1';
test.skip(!enabled,'Explicit IQ12_LIVE_VALIDATION=1 and approved GWU calls required');
const evidence:any={};
const output='../runtime/daily-tip-browser-verification.json';
const retained=(a:any)=>[...new Map(a.inventory.filter((i:any)=>i.displayed&&i.type!=='Score Difference').map((i:any)=>[i.id,i])).values()] as any[];

test('actual application: real daily tip, all 55 Home counters, exact wording, real scores, notes and responsive navigation',async({page})=>{
 const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/');
 await expect(page.getByRole('heading',{name:'Exploring Q00'})).toBeVisible();
 const widget=page.locator('.sidebar-guide .daily-tip');
 await expect(widget.locator('p')).not.toHaveText('Preparing today’s tip…',{timeout:120000});
 const tip=await(await page.request.post('/api/daily-tip',{data:{}})).json();
 expect(tip.status).toBe('ready');await expect(widget).toContainText(tip.tip);await expect(widget.locator('a')).toHaveCount(0);
 const traceBefore=await(await page.request.get('/api/local-validation/trace')).json();
 const bootstrap=await(await page.request.get('/api/bootstrap')).json();
 const analyses:any[]=[];
 await expect(page.locator('.score-ring-legend')).toHaveText('Questions with a red ring indicate a lower overall score, whereas questions with a green ring indicate a higher overall score.');
 const a=await(await page.request.get('/api/analysis?team_id=WH-O01-T01&year=2026')).json();
 for(const q of bootstrap.questions)await expect(page.getByRole('button',{name:new RegExp(`^${q.id}:`)}).locator('small')).toHaveText(String(retained(a).filter(i=>i.questions.includes(q.id)).length));
 await expect(page.getByLabel('Related progress items')).toHaveCount(0);
 await expect(page.getByLabel('Conversation notes')).toHaveAttribute('placeholder','Ask about this finding, or let IQ12 know what you already know to help improve generated responses.');
 await expect(page.getByLabel('Message IQ12')).toHaveAttribute('placeholder','What did you learn from your team? Type in feedback to help improve generated responses.');
 await expect(page.locator('#feedback-privacy')).toHaveText('Keep notes free of employee names and sensitive information.');
 const color=await page.evaluate(hex=>{const el=document.createElement('span');el.style.color=hex;document.body.append(el);const v=getComputedStyle(el).color;el.remove();return v;},hierarchyPalette('Overall Satisfaction').fill);
 await expect(page.locator('.question-tag')).toHaveCSS('background-color',color);
 await expect(page.getByRole('button',{name:'Mark as addressed',exact:true})).toHaveCount(0);
 await page.getByRole('button',{name:'Next pattern',exact:true}).click();
 await expect(page.locator('.network')).toBeVisible();
 const label=await page.locator('.network').getAttribute('aria-label');
 const finding=a.inventory.find((i:any)=>`${i.type}: ${i.questions.join(', ')}`===label);
 expect(await page.locator('.network .edge-value').allTextContents()).toEqual(finding.edges.map((e:any)=>`r = ${format(e.team_r,2)}`));
 await page.locator('.relationship-history summary').click();await expect(page.locator('.relationship-history tbody tr')).toHaveCount(5);
 for(const t of await page.locator('.relationship-history tbody td').allTextContents())expect(t).toMatch(/^-?\d\.\d{2} \/ -?\d\.\d{2}$/);
 evidence.network={finding:finding.id,edges:finding.edges};
 await page.getByRole('button',{name:'Home',exact:true}).click();
 await expect(page.getByText('Welcome back! Continue where you left off, make progress on a different team, or look at topline results with IQ12',{exact:true})).toBeVisible();
 await expect(page.getByRole('button',{name:'Coverage report',exact:true})).toHaveCount(0);
 await expect(page.locator('.welcome-orbit')).toHaveCount(0);
 for(const y of bootstrap.years){
  await page.getByLabel('Survey year',{exact:true}).selectOption(String(y));
  for(const t of bootstrap.teams){
   await page.getByLabel('Team',{exact:true}).selectOption(t.team_id);
   const data=await(await page.request.get(`/api/analysis?team_id=${t.team_id}&year=${y}`)).json();
   const items=retained(data);
   for(const size of [2,3])await expect(page.getByRole('region',{name:`${size}-question relationships`,exact:true})).toContainText(`${items.filter(i=>i.questions.length===size).length} Detections Found`);
   analyses.push({team:t.team_id,year:y,pairs:items.filter(i=>i.questions.length===2).length,trios:items.filter(i=>i.questions.length===3).length,progress:data.progress.total});
  }
  await page.getByLabel('Team',{exact:true}).selectOption('all');
  for(const size of [2,3])await expect(page.getByRole('region',{name:`${size}-question relationships`,exact:true})).toContainText(`${analyses.filter(a=>a.year===y).reduce((n,a)=>n+(size===2?a.pairs:a.trios),0)} Detections Found`);
  await expect(widget).toContainText(tip.tip);
 }
 await page.getByLabel('Survey year',{exact:true}).selectOption('2026');
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 for(const team of ['all',...bootstrap.teams.map((t:any)=>t.team_id)]){
  await page.getByLabel('Team',{exact:true}).selectOption(team);
  const s=await(await page.request.get(`/api/scores?team_id=${team}&year=2026`)).json();
  for(let n=0;n<13;n++)await expect(page.locator('.percentile-chip').nth(n)).toHaveText(ordinal(s.questions[`Q${String(n).padStart(2,'0')}`].percentile));
 }
 for(const name of ['users-round','user-round','user-round-x'])await expect(page.locator(`.engagement-levels .lucide-${name}`)).toHaveCount(1);
 const icons=await page.locator('.level-face svg').evaluateAll(els=>els.map(el=>({width:el.getAttribute('width'),stroke:el.getAttribute('stroke-width'),color:getComputedStyle(el).color,center:Math.abs(el.getBoundingClientRect().left+el.getBoundingClientRect().width/2-(el.closest('.level-face')!.getBoundingClientRect().left+el.closest('.level-face')!.getBoundingClientRect().width/2))})));
 expect(icons.every(i=>i.width==='24'&&i.stroke==='1.6'&&i.center<1)).toBe(true);
 evidence.icons=icons;
 await page.getByRole('button',{name:'Home',exact:true}).click();
 await page.reload();await expect(widget).toContainText(tip.tip,{timeout:30000});
 await page.getByLabel('Team',{exact:true}).selectOption('WH-O01-T01');
 await page.getByLabel('Survey year',{exact:true}).selectOption('2026');
 for(const width of [1920,1440,1024,768,390,320]){
  await page.setViewportSize({width,height:1000});
  await expect(page.locator(width>900?'.sidebar-guide .daily-tip':'.mobile-daily-tip .daily-tip')).toContainText(tip.tip);
  for(const name of ['Home','Score Analysis','Engagement Progress']){
   await page.getByRole('button',{name,exact:true}).click();
   await expect(page.getByRole('heading',{name,exact:true})).toBeVisible();
   expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
   await expect(page.locator('.eyebrow')).toHaveText('Discover. Understand. Improve.');
  }
  await page.getByRole('button',{name:'Home',exact:true}).click();
  await expect(page.getByRole('region',{name:'2-question relationships',exact:true})).toBeVisible();
 }
 await page.setViewportSize({width:1440,height:1000});
 await page.screenshot({path:'../runtime/screenshots/live-tip-home-desktop.png',fullPage:true});
 await page.setViewportSize({width:390,height:844});
 await page.screenshot({path:'../runtime/screenshots/live-tip-home-mobile.png',fullPage:true});
 // Separate browser profile: same real SQLite cache, not browser session state.
 const other=await page.context().browser()!.newContext();const manager=await other.newPage();
 await manager.goto('http://127.0.0.1:8000');
 await expect(manager.locator('.sidebar-guide .daily-tip')).toContainText(tip.tip,{timeout:30000});
 await other.close();
 const traceAfter=await(await page.request.get('/api/local-validation/trace')).json();
 expect(traceAfter.calls.filter((c:any)=>c.operation==='responses').length).toBe(traceBefore.calls.filter((c:any)=>c.operation==='responses').length);
 expect(errors).toEqual([]);
 Object.assign(evidence,{actual_tip:tip,contexts_checked:analyses,contexts:analyses.length,tip_and_page_reload_cache:true,second_browser_same_tip:true,trace:traceAfter,console_errors:errors});
 writeFileSync(output,JSON.stringify(evidence,null,2));
});

test('actual hierarchy palette for every category and a real zero-relationship question without triggering needless AI',async({page})=>{
 await page.goto('/');await expect(page.getByRole('heading',{name:'Exploring Q00'})).toBeVisible();
 const boot=await(await page.request.get('/api/bootstrap')).json();
 const candidates:any[]=[];
 for(const year of boot.years)for(const team of boot.teams){
  const a=await(await page.request.get(`/api/analysis?team_id=${team.team_id}&year=${year}`)).json();
  if(!a.inventory.some((i:any)=>i.displayed&&i.type==='Score Difference'&&i.questions[0]==='Q00'))candidates.push(a);
 }
 const choices=boot.questions.filter((q:any)=>['Q01','Q03','Q07','Q11'].includes(q.id)).map((q:any)=>{
  const a=candidates.find(a=>!a.inventory.some((i:any)=>i.displayed&&i.type==='Score Difference'&&i.questions[0]===q.id));
  expect(a,`${q.id} actual nonqualifying score context exists`).toBeTruthy();return {a,q};
 });
 let zero:any;
 for(const a of candidates){const q=boot.questions.find((q:any)=>!a.inventory.some((i:any)=>i.displayed&&i.questions.includes(q.id)));if(q){zero={a,q};break;}}
 expect(zero,'Actual zero-findings question exists').toBeTruthy();choices.push(zero);
 const verified=[];
 for(const {a,q} of choices){
  await page.getByRole('button',{name:'Home',exact:true}).click();
  await page.getByLabel('Team',{exact:true}).selectOption(a.team_id);await page.getByLabel('Survey year',{exact:true}).selectOption(String(a.year));
  await page.getByRole('button',{name:'Engagement Progress',exact:true}).click();
  await expect(page.getByRole('heading',{name:'Exploring Q00'})).toBeVisible();
  await page.getByRole('button',{name:new RegExp(`^${q.id}:`)}).click();
  const rgb=await page.evaluate(hex=>{const el=document.createElement('span');el.style.color=hex;document.body.append(el);const v=getComputedStyle(el).color;el.remove();return v;},hierarchyPalette(q.hierarchy).fill);
  await expect(page.locator('.question-tag')).toHaveCSS('background-color',rgb);
  const count=retained(a).filter(i=>i.questions.includes(q.id)).length;
  await expect(page.getByRole('button',{name:new RegExp(`^${q.id}:`)}).locator('small')).toHaveText(String(count));
  await expect(page.getByLabel('Related progress items')).toHaveCount(0);
  verified.push({team:a.team_id,year:a.year,question:q.id,hierarchy:q.hierarchy,count});
  await page.getByRole('button',{name:/^Q00:/}).click();
 }
 writeFileSync('../runtime/daily-tip-hierarchy-zero-verification.json',JSON.stringify(verified,null,2));
});
