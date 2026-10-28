import { test, expect } from '@playwright/test';
import { cachedDetectionFixture, detailsFixture } from './ai-fixture';

test.beforeEach(async ({page}) => { await cachedDetectionFixture(page); });

test('chat submits the exact displayed snapshot identity', async ({page}) => {
  const snapshot_id = 'a2db7844-2b28-4f38-8901-958bbf6db712';
  await page.route(/\/api\/ai\/details\/cached\?/, route => route.fulfill({json:{available:true,details:{...detailsFixture(),snapshot_id}}}));
  await page.route(/\/api\/ai\/history\?/, route => route.fulfill({json:[]}));
  const requests: any[]=[];
  await page.route(/\/api\/ai\/chat\?/, route => {
    requests.push(route.request().postDataJSON());
    return route.fulfill({json:{answer:'Explicit browser fixture',citations:[]}});
  });
  await page.goto('/');
  await expect(page.locator('.suggestion-list > div')).toHaveCount(3);
  await page.getByRole('textbox',{name:'Message IQ12'}).fill('Explain the second question.');
  await page.getByRole('textbox',{name:'Message IQ12'}).press('Enter');
  await expect.poll(()=>requests.length).toBe(1);
  expect(requests[0]).toEqual({message:'Explain the second question.',question:'Q00',snapshot_id});
});

test('Home recent activity resumes the exact relationship and filters year', async ({page}) => {
  await page.goto('/');
  await expect(page.getByRole('heading',{name:'Exploring Q00'})).toBeVisible();
  const analysis=await (await page.request.get('/api/analysis?team_id=WH-O01-T01&year=2026')).json();
  const finding=analysis.inventory.find((i:any)=>i.displayed&&i.type==='Unique Relationship'&&i.questions.includes('Q00'));
  expect(finding).toBeTruthy();
  const requests:URL[]=[];
  await page.route(/\/api\/activity\?/,route=>{
    requests.push(new URL(route.request().url()));
    return route.fulfill({json:[{issue_id:finding.id,team_id:'WH-O01-T01',year:2026,kind:'chat',legacy:0}]});
  });
  await page.getByRole('button',{name:'Home',exact:true}).click();
  const row=page.locator('.activity-row').filter({hasText:'Chat with IQ12'});
  await expect(row).toHaveCount(1);
  expect(requests[0].searchParams.get('year')).toBe('2026');
  expect(requests[0].searchParams.get('team_id')).toBe('WH-O01-T01');
  await row.click();
  const graph=page.getByRole('img',{name:/Unique Relationship/});
  await expect(graph).toBeVisible();
  for(const q of finding.questions) await expect(graph).toContainText(q);
  await expect(page.locator('.error-banner')).toHaveCount(0);
});
