import {test,expect} from '@playwright/test';
import {cachedDetectionFixture,detailsFixture} from './ai-fixture';
test.beforeEach(async({page})=>{await cachedDetectionFixture(page)});

test('Score Analysis defaults to all teams, compares selected history, and exposes calculation help',async({page})=>{
  await page.goto('/');
  await expect(page.getByRole('heading',{name:'Exploring Q00'})).toBeVisible();
  await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
  await expect(page.getByLabel('Team',{exact:true})).toHaveValue('all');
  await expect(page.getByLabel('Lookback')).toHaveValue('2025');
  await page.getByLabel('Lookback').selectOption('2022');
  const data=await(await page.request.get('/api/scores?team_id=all&year=2026')).json();
  const previous=data.history.find((h:any)=>h.year===2022);
  await expect(page.locator('.percentile-change')).toContainText(`Previous (2022): ${previous.overall_percentile.toFixed(1)}th`);
  await expect(page.locator('.engagement-levels')).toContainText(`2022: ${previous.levels.engaged} employees`);
  await page.getByRole('button',{name:'How overall engagement is calculated',exact:true}).click();
  await expect(page.getByRole('tooltip').filter({hasText:'Q00 satisfaction is excluded'})).toBeVisible();
  await page.getByRole('button',{name:'How overall engagement is calculated',exact:true}).click();
  await page.getByLabel('Survey year').selectOption('2022');
  await expect(page.getByLabel('Lookback')).toBeDisabled();
  await expect(page.locator('.percentile-change')).toHaveText('No previous survey wave');
  await page.getByLabel('Team',{exact:true}).selectOption('WH-O01-T04');
  await page.getByRole('button',{name:'Home',exact:true}).click();
  await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
  await expect(page.getByLabel('Team',{exact:true})).toHaveValue('WH-O01-T04');
});

test('Notes span hierarchy rows and expand in normal table flow',async({page})=>{
  await page.route(/\/api\/ai\/score-notes\?/,route=>route.fulfill({json:{...detailsFixture(),what_it_means:'Explicit offline browser fixture. '.repeat(35)}}));
  await page.goto('/');
  await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
  const cells=page.locator('.group-notes-cell');
  await expect(cells).toHaveCount(5);
  expect(await cells.evaluateAll(xs=>xs.map(x=>x.getAttribute('rowspan')))).toEqual(['1','2','4','4','2']);
  const card=page.locator('.notes-grid > div').nth(2);
  const before=await card.evaluate(el=>el.closest('tr')!.getBoundingClientRect().height);
  await card.getByRole('button',{name:'Generate notes',exact:true}).click();
  await expect(card.getByRole('button',{name:'Show more'})).toBeVisible();
  await card.getByRole('button',{name:'Show more'}).click();
  await expect(card).toContainText('Explicit offline browser fixture.');
  expect(await card.evaluate(el=>el.closest('tr')!.getBoundingClientRect().height)).toBeGreaterThan(before);
  await card.getByRole('button',{name:'Show less'}).click();
  await expect(card.getByRole('button',{name:'Show more'})).toBeVisible();
});

test('Home team filtering, About the Assistant, and complete coverage remain offline',async({page})=>{
  const aiRequests:string[]=[];
  page.on('request',r=>{if(r.method()==='POST'&&r.url().includes('/api/ai/'))aiRequests.push(r.url())});
  await page.goto('/');
  await page.getByRole('button',{name:'Home',exact:true}).click();
  await page.getByLabel('Team',{exact:true}).selectOption('WH-O01-T04');
  await expect(page.locator('.up-next')).toContainText('Pharmacy');
  await expect(page.locator('.up-next')).not.toContainText('Nursing');
  await page.getByText('About the Assistant',{exact:true}).click();
  await expect(page.locator('.home-assistant')).toContainText('does not calculate detections');
  await expect(page.getByRole('button',{name:'Coverage report',exact:true})).toHaveCount(0);
  const coverage=await(await page.request.get('/api/coverage')).json();
  const profile=await(await page.request.get('/api/health')).json();
  expect(coverage.summary.raw_detection_records).toBe(profile.local_profile==='validated-v2'?1283:1517);
  expect(coverage.runs).toHaveLength(55);
  expect(aiRequests).toEqual([]);
});

test('relationship history and internal sensitivity preserve the selected finding',async({page})=>{
  await page.goto('/');
  await expect(page.getByRole('heading',{name:'Exploring Q00'})).toBeVisible();
  await page.getByRole('button',{name:'Next pattern',exact:true}).click();
  await page.locator('.relationship-history summary').click();
  await expect(page.locator('.relationship-history tbody tr')).toHaveCount(5);
  await page.getByRole('button',{name:'View internal statistical evidence'}).click();
  const modal=page.getByRole('dialog');
  const profile=await(await page.request.get('/api/health')).json();
  if(profile.local_profile==='validated-v2'){
    await expect(modal).toContainText('BH-adjusted p ≤ 0.05 over all 78 Fisher tests');
    await expect(modal).toContainText('Raw Fisher p alone does not qualify Unique');
  }else{
    await modal.getByText('Diagnostic sensitivity (does not change qualification)',{exact:true}).click();
    await expect(modal).toContainText('Active alpha remains 0.05');
    await expect(modal.locator('tbody tr')).toHaveCount(91);
  }
});
