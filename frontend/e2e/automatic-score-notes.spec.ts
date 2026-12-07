/** UI-only provider fixtures: automatic notes never spend GWU credits in tests. */
import {test, expect} from '@playwright/test';
import {cachedDetectionFixture, detailsFixture} from './ai-fixture';
const groups=[['Q00'],['Q01','Q02'],['Q03','Q04','Q05','Q06'],['Q07','Q08','Q09','Q10'],['Q11','Q12']];
const performanceQuestions=['Q00',...Array.from({length:12},(_,i)=>`Q${String(i+1).padStart(2,'0')}`)];

test('entry automatically loads Q00 and four hierarchy panels; revisits check the cache',async({page})=>{
 await cachedDetectionFixture(page);
 const calls:any[]=[];let concurrent=0,maxConcurrent=0;
 await page.route(/\/api\/ai\/score-notes\?/,async route=>{
  concurrent++;maxConcurrent=Math.max(maxConcurrent,concurrent);
  const p=new URL(route.request().url()).searchParams;
  calls.push({team:p.get('team_id'),year:p.get('year'),questions:p.get('questions')!.split(','),...route.request().postDataJSON()});
  await new Promise(r=>setTimeout(r,35));concurrent--;
  return route.fulfill({json:detailsFixture(calls.length)});
 });
 await page.goto('/');await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();expect(calls).toHaveLength(0);
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 await expect(page.locator('.score-note-card').getByRole('button',{name:'Refresh notes',exact:true})).toHaveCount(5);
 await expect.poll(()=>calls.length).toBe(6);
 expect(calls.map(c=>c.questions)).toEqual([...groups,performanceQuestions]);
 expect(calls).toEqual([...groups.map(questions=>({team:'all',year:'2026',questions,refresh:false})),
  {team:'WH-O01-T01',year:'2026',questions:performanceQuestions,refresh:false}]);
 await expect(page.locator('.team-performance-details')).toContainText('Browser fixture explanation 6.');
 await expect(page.getByRole('button',{name:'Generate team notes'})).toHaveCount(0);
 expect(maxConcurrent).toBe(1);
 await page.getByRole('button',{name:'Home',exact:true}).click();
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 await expect.poll(()=>calls.length).toBe(12);
 await expect(page.locator('.score-note-card').getByRole('status')).toHaveCount(0);
 expect(calls.every(c=>c.refresh===false)).toBe(true);
 await page.locator('.score-note-card').first().getByRole('button',{name:'Refresh notes',exact:true}).click();
 await expect.poll(()=>calls.length).toBe(13);
 expect(calls[12].refresh).toBe(true);
});

test('changing scope cancels queued categories and isolates a late response',async({page})=>{
 await cachedDetectionFixture(page);
 let release!:()=>void;const calls:any[]=[];
 await page.route(/\/api\/ai\/score-notes\?/,async route=>{
  const p=new URL(route.request().url()).searchParams;
  const call={team:p.get('team_id'),year:p.get('year'),questions:p.get('questions')!.split(',')};calls.push(call);
  if(calls.length===1)await new Promise<void>(r=>{release=r;});
  return route.fulfill({json:{...detailsFixture(),what_it_means:`Notes for ${call.team} ${call.year}.`}});
 });
 await page.goto('/');await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 await expect.poll(()=>!!release).toBe(true);
 await page.getByLabel('Team',{exact:true}).selectOption('WH-O01-T02');
 await page.getByLabel('Survey year',{exact:true}).selectOption('2025');
 await expect(page.locator('.score-note-card')).toHaveCount(5);
 release();
 await expect(page.locator('.score-note-card').getByRole('button',{name:'Refresh notes',exact:true})).toHaveCount(5);
 for(const card of await page.locator('.score-note-card').all()){
  await expect(card).toContainText('Notes for WH-O01-T02 2025.');
  await expect(card).not.toContainText('Notes for all 2026.');
 }
 expect(calls[0]).toEqual({team:'all',year:'2026',questions:['Q00']});
 expect(calls.filter(c=>c.team==='all')).toHaveLength(1);
 expect(calls.filter(c=>c.team==='WH-O01-T02'&&c.year==='2025').map(c=>c.questions)).toEqual([...groups,performanceQuestions]);
});

test('failed automatic generation does not loop and failed refresh preserves the previous notes',async({page})=>{
 await cachedDetectionFixture(page);
 let fail=true;const calls:any[]=[];
 await page.route(/\/api\/ai\/score-notes\?/,route=>{
  const p=new URL(route.request().url()).searchParams;calls.push({qs:p.get('questions'),...route.request().postDataJSON()});
  if(fail&&p.get('questions')==='Q00')return route.fulfill({status:503,json:{detail:'Offline notes failure'}});
  return route.fulfill({json:detailsFixture(7)});
 });
 await page.goto('/');await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 const cards=page.locator('.score-note-card'),first=cards.first();
 await expect(first.getByRole('alert')).toContainText('Offline notes failure');
 await expect(cards.last().getByRole('button',{name:'Refresh notes',exact:true})).toBeVisible();
 await expect.poll(()=>calls.length).toBe(6);
 fail=false;await first.getByRole('button',{name:'Retry notes',exact:true}).click();
 await expect(first).toContainText('Browser fixture explanation 7.');expect(calls[6].refresh).toBe(false);
 fail=true;await first.getByRole('button',{name:'Refresh notes',exact:true}).click();
 await expect(first.getByRole('alert')).toContainText('Offline notes failure');
 await expect(first).toContainText('Browser fixture explanation 7.');expect(calls[7].refresh).toBe(true);
 expect(calls).toHaveLength(8);
});

test('local AI contention waits visibly then loads all categories without manual retry',async({page})=>{
 await cachedDetectionFixture(page);
 let busy=true;const calls:any[]=[];
 await page.route(/\/api\/ai\/score-notes\?/,route=>{
  const p=new URL(route.request().url()).searchParams;calls.push({qs:p.get('questions'),...route.request().postDataJSON()});
  if(busy)return route.fulfill({status:409,headers:{'Retry-After':'2'},json:{code:'ai_busy',detail:'Another AI request is in progress.'}});
  return route.fulfill({json:detailsFixture(8)});
 });
 await page.goto('/');await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 const cards=page.locator('.score-note-card');
 await expect(cards.first().getByRole('status')).toHaveText('Waiting for another AI request to finish…');
 await expect(cards.first().getByRole('alert')).toHaveCount(0);expect(calls).toHaveLength(1);
 busy=false;
 await expect(cards.getByRole('button',{name:'Refresh notes',exact:true})).toHaveCount(5);
 await expect.poll(()=>calls.length).toBe(7);
 expect(calls.map(c=>c.qs)).toEqual(['Q00','Q00','Q01,Q02','Q03,Q04,Q05,Q06','Q07,Q08,Q09,Q10','Q11,Q12',performanceQuestions.join(',')]);
 expect(calls.every(c=>c.refresh===false)).toBe(true);
});

test('changing team cancels deferred busy requests from the previous scope',async({page})=>{
 await cachedDetectionFixture(page);const calls:any[]=[];
 await page.route(/\/api\/ai\/score-notes\?/,route=>{
  const p=new URL(route.request().url()).searchParams;calls.push({team:p.get('team_id'),qs:p.get('questions')});
  if(p.get('team_id')==='all')return route.fulfill({status:409,headers:{'Retry-After':'2'},json:{code:'ai_busy',detail:'Another AI request is in progress.'}});
  return route.fulfill({json:{...detailsFixture(),what_it_means:'Nursing-scoped offline notes fixture.'}});
 });
 await page.goto('/');await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 await expect(page.locator('.score-note-card').first().getByRole('status')).toContainText('Waiting for another AI request');
 await page.getByLabel('Team',{exact:true}).selectOption('WH-O01-T01');
 await expect(page.locator('.score-note-card').getByRole('button',{name:'Refresh notes',exact:true})).toHaveCount(5);
 expect(calls.filter(c=>c.team==='all')).toHaveLength(1);
 await expect.poll(()=>calls.filter(c=>c.team==='WH-O01-T01').length).toBe(6);
 for(const card of await page.locator('.score-note-card').all())await expect(card).toContainText('Nursing-scoped offline notes fixture.');
});

test('busy waiting is bounded and eventually offers manual retry',async({page})=>{
 await page.clock.install();await cachedDetectionFixture(page);let calls=0;
 await page.route(/\/api\/ai\/score-notes\?/,route=>{
  calls++;return route.fulfill({status:409,headers:{'Retry-After':'2'},json:{code:'ai_busy',detail:'Another AI request is in progress.'}});
 });
 await page.goto('/');await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 const first=page.locator('.score-note-card').first();await expect(first.getByRole('status')).toContainText('Waiting for another AI request');
 await page.clock.fastForward(121000);
 await expect(first.getByRole('alert')).toContainText('The AI service is still busy. Please try again');
 await expect(first.getByRole('button',{name:'Retry notes',exact:true})).toBeEnabled();
 expect(calls).toBeLessThan(5);
 await page.getByRole('button',{name:'Home',exact:true}).click();
});
