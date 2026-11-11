import {test,expect} from '@playwright/test';
import {cachedDetectionFixture} from './ai-fixture';

test.beforeEach(async({page})=>{await cachedDetectionFixture(page);});

for(const width of [1440,768,390]){
 test(`Unique trio renders all three edges and preserves pair history at ${width}px`,async({page})=>{
  await page.setViewportSize({width,height:1000});
  await page.goto('/');
  await expect(page.getByRole('heading',{name:'Exploring Q00'})).toBeVisible();
  const response=await page.request.get('/api/analysis?team_id=WH-O01-T01&year=2026');
  const analysis=await response.json();
  const trio=analysis.inventory.find((i:any)=>i.type==='Unique Relationship'&&i.questions.length===3&&i.displayed&&i.questions.includes('Q00'));
  expect(trio).toBeTruthy();
  const hidden=analysis.inventory.filter((i:any)=>i.represented_by_ids.includes(trio.id));
  expect(hidden).toHaveLength(3);
  const record=await page.request.get('/api/notes/contained-pairs?'+new URLSearchParams({team_id:'WH-O01-T01',year:'2026',finding_id:trio.id}));
  expect(record.status()).toBe(200);
  expect((await record.json()).pairs).toHaveLength(3);
  await page.getByRole('button',{name:new RegExp(`^${trio.questions[0]}:`)}).click();
  const relevant=analysis.inventory.filter((i:any)=>i.displayed&&i.type!=='Score Difference'&&i.questions.includes(trio.questions[0]));
  for(let index=0;index<=relevant.findIndex((i:any)=>i.id===trio.id);index++)await page.getByRole('button',{name:'Next pattern',exact:true}).click();
  const graph=page.getByRole('img',{name:`Unique Relationship: ${trio.questions.join(', ')}`,exact:true});
  await expect(graph).toBeVisible();
  await expect(graph.locator('.relationship-node')).toHaveCount(3);
  await expect(graph.locator('.relationship-evidence')).toHaveCount(3);
  await expect(page.getByText('All three pairs differ from their benchmark correlations in the same direction.',{exact:false})).toBeVisible();
  await page.getByText('Preserved pair notes and history',{exact:true}).click();
  const history=page.locator('details').filter({has:page.locator('summary',{hasText:'Preserved pair notes and history'})});
  await expect(history.locator('article')).toHaveCount(3);
  await expect(history).toContainText('do not complete this trio');
  await expect(page.locator('.error-banner')).toHaveCount(0);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1)).toBeTruthy();
  if(width===1440){
   // Explicit historical-output fixture checks read-only UI restoration; it is
   // never an application fallback or a live-provider substitute.
   const preserved=await record.json();
   preserved.pairs[0].state={addressed:1,feedback:'Original pair feedback fixture.'};
   preserved.pairs[0].notes=[{note_id:'pair-note-fixture',text:'Original hidden pair note fixture.',saved_at:'2026-11-08T12:00:00Z',saved_by:'coordinator'}];
   preserved.pairs[0].snapshots=[{snapshot_id:'00000000-0000-4000-8000-000000000001',created_at:'2026-11-08T12:00:00Z'}];
   await page.route(/\/api\/notes\/contained-pairs\?/,route=>route.fulfill({json:preserved}));
   await page.route(/\/api\/ai\/snapshots\//,route=>route.fulfill({json:{created_at:'2026-11-08T12:00:00Z',details:{what_it_means:'Exact historical pair explanation fixture.',why_it_matters:'Original historical context.',potential_impact:'Original historical limitation.',questions:['Original first?','Original second?','Original third?'],citations:[]}}}));
   await page.getByText('Preserved pair notes and history',{exact:true}).click();
   await page.getByText('Preserved pair notes and history',{exact:true}).click();
   await expect(history).toContainText('Original hidden pair note fixture.');
   await expect(history).toContainText('Previous pair status: Addressed');
   await history.getByRole('button',{name:/View pair AI snapshot/}).click();
   await expect(history.getByRole('region',{name:'Preserved pair AI snapshot'})).toContainText('Exact historical pair explanation fixture.');
   await page.getByRole('button',{name:/View statistical evidence/}).click();
   const modal=page.getByRole('dialog');
   await expect(modal).toContainText('BH-adjusted p ≤ 0.05 over all 78 Fisher tests');
   await expect(modal.locator('.evidence-card').filter({hasText:'Fisher r-to-z'})).toHaveCount(3);
  }
 });
}
