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

test('Home last detections resumes the exact relationship and filters year', async ({page}) => {
  await page.goto('/');
  await expect(page.getByRole('heading',{name:'Exploring Q00'})).toBeVisible();
  const analysis=await (await page.request.get('/api/analysis?team_id=WH-O01-T01&year=2026')).json();
  const finding=analysis.inventory.find((i:any)=>i.displayed&&i.type!=='Score Difference'&&i.questions.includes('Q00'));
  expect(finding).toBeTruthy();
  await page.getByRole('button',{name:'Next pattern'}).click();
  await expect(page.getByRole('img',{name:new RegExp(finding.type)})).toBeVisible();
  await page.getByRole('button',{name:'Home',exact:true}).click();
  const row=page.locator('.last-detections .activity-row').filter({hasText:finding.questions.join(' / ')});
  await expect(row).toHaveCount(1);
  await row.click();
  const graph=page.getByRole('img',{name:new RegExp(finding.type)});
  await expect(graph).toBeVisible();
  for(const q of finding.questions) await expect(graph).toContainText(q);
  await expect(page.locator('.error-banner')).toHaveCount(0);
});
