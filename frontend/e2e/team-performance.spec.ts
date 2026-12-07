/** Frontend-only: all API responses intercepted; no database or provider calls.
 * Prepare fixture with team-performance-fixture.py and set IQ12_TEAM_PERFORMANCE_FIXTURE.
 * Serve frontend/dist on a separate static origin and set IQ12_E2E_BASE_URL.
 */
import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';

const fixturePath=process.env.IQ12_TEAM_PERFORMANCE_FIXTURE;
if(!fixturePath) throw new Error('Set IQ12_TEAM_PERFORMANCE_FIXTURE to the read-only V2 fixture JSON.');
const fixture=JSON.parse(readFileSync(fixturePath,'utf8'));
let requests:string[];
let unexpected:string[];
let limitedList=false;

test.beforeEach(async({page,baseURL})=>{
  requests=[];unexpected=[];limitedList=false;
  await page.route('**/*', async route=>{
    const request=route.request(),url=new URL(request.url());
    if(url.origin!==new URL(baseURL!).origin)return route.abort();
    if(!url.pathname.startsWith('/api/'))return route.continue();
    requests.push(url.pathname+url.search);
    const key=`${url.searchParams.get('team_id')}:${url.searchParams.get('year')}`;
    if(url.pathname==='/api/bootstrap')return route.fulfill({json:fixture.bootstrap});
    if(url.pathname==='/api/scores'){
      const score=structuredClone(fixture.scores[key]);
      if(limitedList&&score.year===2025)score.team_scores=[score.team_scores[0],score.team_scores[1],score.team_scores[0]];
      return route.fulfill({json:score});
    }
    if(url.pathname==='/api/analysis')return route.fulfill({json:fixture.analysis[key]});
    if(['/api/activity','/api/ai/history'].includes(url.pathname))return route.fulfill({json:[]});
    if(url.pathname==='/api/notes')return route.fulfill({json:{notes:[],preserved_feedback:null}});
    if(url.pathname==='/api/ai/details/cached')return route.fulfill({json:{available:false,details:null}});
    if(['/api/daily-tip','/api/ai/details','/api/ai/score-notes'].includes(url.pathname))return route.fulfill({status:503,json:{detail:'AI is disabled in frontend-only tests; no provider request made.'}});
    unexpected.push(`${request.method()} ${url.pathname}`);
    return route.abort();
  });
  page.on('pageerror',error=>unexpected.push(String(error)));
  await page.goto('/');
  await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();
  await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
  await expect(page.locator('.dotplot')).toBeVisible();
  await expect(page.locator('.dotplot circle')).toHaveCount(143);
  await page.waitForLoadState('networkidle');
});
test.afterEach(()=>expect(unexpected).toEqual([]));
const legend=(page:any)=>page.getByRole('group',{name:'Visible teams',exact:true});
const triangles=(page:any)=>page.locator('.dotplot > svg path');
const markerPaths=(page:any)=>triangles(page).evaluateAll((els:Element[])=>els.map(e=>e.getAttribute('d')));

test('all teams start visible; toggles are independent, retain colors and make no API requests',async({page})=>{
  const group=legend(page),teams=fixture.bootstrap.teams;
  const colors=await page.locator('.dotplot circle').evaluateAll(els=>Object.fromEntries(els.map(e=>[e.getAttribute('data-team-id'),e.getAttribute('fill')])));
  const before=requests.length;
  for(const team of teams)await expect(group.getByRole('button',{name:team.team_name,exact:true})).toHaveAttribute('aria-pressed','true');
  const nursing=group.getByRole('button',{name:'Nursing',exact:true});
  await nursing.click();
  await expect(nursing).toHaveAttribute('aria-pressed','false');
  await expect(page.locator('.dotplot circle')).toHaveCount(130);
  await expect(page.locator('.dotplot circle[data-team-id="WH-O01-T01"]')).toHaveCount(0);
  await expect(group.getByRole('button',{name:'Pharmacy',exact:true})).toHaveAttribute('aria-pressed','true');
  await group.getByRole('button',{name:'Pharmacy',exact:true}).click();
  await expect(page.locator('.dotplot circle')).toHaveCount(117);
  await nursing.click();
  await expect(page.locator('.dotplot circle')).toHaveCount(130);
  await expect(group.getByRole('button',{name:'Pharmacy',exact:true})).toHaveAttribute('aria-pressed','false');
  await group.getByRole('button',{name:'Show All',exact:true}).click();
  await expect(page.locator('.dotplot circle')).toHaveCount(143);
  expect(await page.locator('.dotplot circle').evaluateAll(els=>Object.fromEntries(els.map(e=>[e.getAttribute('data-team-id'),e.getAttribute('fill')])))).toEqual(colors);
  expect(requests.length).toBe(before);
});

test('hide every team; organization mean stays visible and unchanged; Show All and refresh restore teams',async({page})=>{
  const group=legend(page);const paths=await markerPaths(page);const before=requests.length;
  for(const team of fixture.bootstrap.teams)await group.getByRole('button',{name:team.team_name,exact:true}).click();
  await expect(page.locator('.dotplot circle')).toHaveCount(0);
  await expect(triangles(page)).toHaveCount(13);
  for(const triangle of await triangles(page).all())await expect(triangle).toBeVisible();
  expect(await markerPaths(page)).toEqual(paths);
  const organization=group.getByText('Organization mean',{exact:true});
  await expect(organization).toBeVisible();
  await expect(organization.locator('i')).toHaveCount(0);
  await expect(organization.locator('svg path')).toHaveAttribute('d','M4,0 l-4,8 h8 Z');
  await expect(organization.locator('svg path')).toHaveAttribute('fill','#ac8171');
  await expect(group.getByRole('button',{name:'Organization mean'})).toHaveCount(0);
  await expect(group.getByRole('button',{name:'Clear All',exact:true})).toBeVisible();
  expect(requests.length).toBe(before);
  await group.getByRole('button',{name:'Show All',exact:true}).click();
  await expect(page.locator('.dotplot circle')).toHaveCount(143);
  await group.getByRole('button',{name:'Clear All',exact:true}).click();
  await expect(page.locator('.dotplot circle')).toHaveCount(0);
  await expect(triangles(page)).toHaveCount(13);
  await group.getByRole('button',{name:'Show All',exact:true}).click();
  await expect(page.locator('.dotplot circle')).toHaveCount(143);
  await group.getByRole('button',{name:'Nursing',exact:true}).click();
  await page.reload();
  await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();
  await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
  await expect(page.locator('.dotplot circle')).toHaveCount(143);
  await expect(group.getByRole('button',{name:'Nursing',exact:true})).toHaveAttribute('aria-pressed','true');
});

test('keyboard focus, Enter and Space; year changes restore defaults and correct mean values',async({page})=>{
  const button=legend(page).getByRole('button',{name:'Nursing',exact:true});
  await button.focus();await expect(button).toBeFocused();
  await page.keyboard.press('Tab');await page.keyboard.press('Shift+Tab');
  await expect(button).toHaveCSS('outline-style','solid');
  await expect(button).toHaveCSS('outline-width','2px');
  await button.press('Enter');await expect(button).toHaveAttribute('aria-pressed','false');
  await expect(button).toHaveCSS('opacity','1');
  await expect(button).toHaveCSS('text-decoration-line','line-through');
  await button.press('Space');await expect(button).toHaveAttribute('aria-pressed','true');
  await button.press('Space');
  await page.getByLabel('Survey year',{exact:true}).selectOption('2025');
  await expect(page.locator('.dotplot circle')).toHaveCount(143);
  await expect(button).toHaveAttribute('aria-pressed','true');
  const means=fixture.scores['all:2025'].organization_means;
  expect(await markerPaths(page)).toEqual(Object.keys(means).map((q,i)=>`M${80+(means[q]-1)*190},${18+i*25} l-4,8 h8 Z`));
  await button.press('Enter');await expect(page.locator('.dotplot circle')).toHaveCount(130);
  await legend(page).getByRole('button',{name:'Show All',exact:true}).press('Space');
  await expect(page.locator('.dotplot circle')).toHaveCount(143);
});

test('available team-list changes initialize safely and duplicate IDs produce one legend entry and point per question',async({page})=>{
  await legend(page).getByRole('button',{name:'Nursing',exact:true}).click();
  limitedList=true;
  await page.getByLabel('Survey year',{exact:true}).selectOption('2025');
  await expect(legend(page).getByRole('button')).toHaveCount(4); // Two distinct teams plus Show All/Clear All.
  await expect(page.locator('.dotplot circle')).toHaveCount(26);
  await expect(legend(page).getByRole('button',{name:'Nursing',exact:true})).toHaveAttribute('aria-pressed','true');
  await expect(triangles(page)).toHaveCount(13);
  await page.getByLabel('Survey year',{exact:true}).selectOption('2026');
  await expect(legend(page).getByRole('button')).toHaveCount(13);
  await expect(page.locator('.dotplot circle')).toHaveCount(143);
});

test('Home removes only redundant chart and controls, preserves heatmap, counters and navigation',async({page})=>{
  await page.getByRole('button',{name:'Home',exact:true}).click();
  await expect(page.getByRole('heading',{name:'Your results',exact:true})).toBeVisible();
  await expect(page.locator('.dotplot')).toHaveCount(0);
  await expect(page.getByRole('button',{name:'Team scores',exact:true})).toHaveCount(0);
  await expect(page.getByRole('button',{name:'Heatmap',exact:true})).toHaveCount(0);
  await expect(page.getByRole('heading',{name:'Question Detection Involvement Across Teams',exact:true})).toBeVisible();
  await expect(page.locator('.team-score-heatmap tbody tr')).toHaveCount(11);
  await expect(page.locator('.team-score-heatmap tbody td')).toHaveCount(143);
  await expect(page.getByRole('heading',{name:'Your current progress',exact:true})).toBeVisible();
  await expect(page.getByRole('heading',{name:'Continue where you left off',exact:true})).toBeVisible();
  const all=Object.values(fixture.analysis).filter((a:any)=>a.year===2026) as any[];
  const shown=all.flatMap(a=>a.inventory.filter((i:any)=>i.displayed&&i.type!=='Score Difference'));
  for(const size of [2,3])await expect(page.getByRole('region',{name:`${size}-question relationships`,exact:true})).toContainText(`${shown.filter(i=>i.questions.length===size).length} Detections Found`);
  await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
  await expect(page.locator('.dotplot circle')).toHaveCount(143);
});

test('legend stays readable and functional at desktop, tablet and mobile widths',async({page})=>{
  for(const width of [1440,768,390]){
    await page.setViewportSize({width,height:1000});
    for(const team of fixture.bootstrap.teams)await expect(legend(page).getByRole('button',{name:team.team_name,exact:true})).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
    const first=legend(page).getByRole('button',{name:'Nursing',exact:true});
    await first.click();await expect(first).toHaveAttribute('aria-pressed','false');
    await first.click();await expect(first).toHaveAttribute('aria-pressed','true');
    await page.locator('.dotplot').screenshot({path:`frontend/test-results/team-performance-${width}.png`});
  }
});
