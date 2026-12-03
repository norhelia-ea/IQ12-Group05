/** Display-only regressions using existing V2 view fixtures; no live AI or DB writes. */
import {test,expect} from '@playwright/test';
import {accessibilityFixture} from './accessibility-fixture';

for(const width of [1280,768,390])test(`all five workflow steps share a readable badge and observations remain available at ${width}px`,async({page})=>{
 await accessibilityFixture(page);
 await page.setViewportSize({width,height:900});
 await page.goto('/');
 await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();
 const steps=page.locator('.workflow-step-title');
 await expect(steps).toHaveCount(5);
 const titles=await steps.allTextContents();
 expect(titles.map(t=>t.replace(/\s+/g,' ').trim().toUpperCase())).toEqual([
  '1 SELECT A QUESTION','2 REVIEW DETECTIONS','3 DETECTION DETAILS',
  '4 QUESTIONS TO START A CONVERSATION','5 SHARE YOUR OBSERVATIONS',
 ]);
 const badges=await page.locator('.workflow-step-title .step-number').evaluateAll(els=>els.map(el=>{
  const box=el.getBoundingClientRect(),style=getComputedStyle(el);
  return {width:box.width,height:box.height,font:parseFloat(style.fontSize),border:parseFloat(style.borderTopWidth)};
 }));
 expect(badges).toHaveLength(5);
 for(const badge of badges){
  expect(badge.width).toBeGreaterThanOrEqual(30);
  expect(Math.abs(badge.width-badge.height)).toBeLessThan(1);
  expect(badge.font).toBeGreaterThanOrEqual(15);
  expect(badge.border).toBeGreaterThanOrEqual(1);
 }
 const observations=page.getByRole('button',{name:/Share your observations/i});
 if(await observations.getAttribute('aria-expanded')==='false')await observations.click();
 await expect(page.getByRole('textbox',{name:'Team feedback notes'})).toBeVisible();
 await expect(page.getByText(/Saved Notes|No Saved Notes/).first()).toBeVisible();
});

for(const width of [1440,768,390,320])test(`100.0th fits its percentile circle and legend instructions are readable at ${width}px`,async({page})=>{
 await accessibilityFixture(page);
 await page.setViewportSize({width,height:1000});await page.goto('/');
 await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();
 await page.getByLabel('Team',{exact:true}).selectOption('WH-O01-T01');
 const ring=page.locator('.percentile-ring');
 await expect(ring.locator('.percentile-value')).toHaveText('100.0');
 await expect(ring.locator('sup')).toHaveText('th');
 await page.evaluate(()=>document.fonts.ready);
 const geometry=await ring.evaluate(el=>{
  const r=el.getBoundingClientRect();
  const v=el.querySelector('.percentile-value')!.getBoundingClientRect();
  const suffix=el.querySelector('sup')!.getBoundingClientRect();
  return {width:r.width,height:r.height,left:v.left-r.left,right:r.right-suffix.right,
   top:Math.min(v.top,suffix.top)-r.top,bottom:r.bottom-Math.max(v.bottom,suffix.bottom),
   centered:Math.abs((v.left+suffix.right)/2-(r.left+r.right)/2),overflow:el.scrollWidth>el.clientWidth};
 });
 expect(geometry.width).toBe(geometry.height);
 expect(geometry.left).toBeGreaterThanOrEqual(6);expect(geometry.right).toBeGreaterThanOrEqual(6);
 expect(geometry.top).toBeGreaterThanOrEqual(6);expect(geometry.bottom).toBeGreaterThanOrEqual(6);
 expect(geometry.centered).toBeLessThanOrEqual(1);expect(geometry.overflow).toBe(false);
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 const help=page.getByText('Click a team name to hide or show it in the chart.',{exact:true});
 await expect(help).toBeVisible();
 const font=await help.evaluate(e=>parseFloat(getComputedStyle(e).fontSize));expect(font).toBeGreaterThanOrEqual(14);
 const bounds=await help.boundingBox(),legend=await page.getByRole('group',{name:'Visible teams',exact:true}).boundingBox();
 expect(bounds!.y+bounds!.height).toBeLessThanOrEqual(legend!.y+1);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
 if(width===1440)await page.screenshot({path:'/private/tmp/iq12-legend-help.png',fullPage:true});
});
