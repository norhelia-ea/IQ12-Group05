import {test,expect} from '@playwright/test';
import {writeFileSync} from 'node:fs';
import {accessibilityFixture,a11yData,longNote} from './accessibility-fixture';
const baseline=process.env.IQ12_A11Y_BASELINE==='1';
async function contrast(page:any,selector:string,property='color'){
 return page.locator(selector).first().evaluate((el:Element,property:string)=>{
  const rgba=(v:string)=>{const a=v.match(/[\d.]+/g)!.map(Number);return [a[0],a[1],a[2],a[3]??1];};
  const blend=(a:number[],b:number[])=>[...a.slice(0,3).map((v,i)=>v*a[3]+b[i]*(1-a[3])),1];
  const chain=[];let node:Element|null=el;
  while(node){chain.unshift(node);node=node.parentElement;}
  let bg=[255,255,255,1];
  for(const node of chain)bg=blend(rgba(getComputedStyle(node).backgroundColor),bg);
  const input=rgba(getComputedStyle(el).getPropertyValue(property));
  input[3]*=chain.reduce((value,node)=>value*parseFloat(getComputedStyle(node).opacity),1);
  const fg=blend(input,bg);
  const lum=(c:number[])=>c.slice(0,3).reduce((sum,v,i)=>{v/=255;return sum+[.2126,.7152,.0722][i]*(v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4));},0);
  const values=[lum(fg),lum(bg)].sort((a,b)=>a-b);
  return {foreground:fg.slice(0,3),background:bg.slice(0,3),ratio:(values[1]+.05)/(values[0]+.05),font:getComputedStyle(el).fontSize};
 },property);
}
test.beforeEach(async({page})=>{await accessibilityFixture(page);await page.goto('/');await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();});

test('measure targeted text and graphic contrast against actual component backgrounds',async({page})=>{
 const measurements:any={};
 measurements.suggestedQuestions=await contrast(page,'.suggestion-list p');
 measurements.detectionDetails=await contrast(page,'.details-columns p');
 await page.locator('.details-panel').screenshot({path:`/private/tmp/iq12-a11y-${baseline?'before':'after'}/details.png`});
 measurements.scoreDifference=await contrast(page,'.type-badge.score-difference');
 await page.getByRole('button',{name:'View internal statistical evidence'}).click();
 measurements.evidence=await contrast(page,'.evidence-card dt');
 await page.getByRole('button',{name:'Close dialog'}).click();
 await page.getByRole('button',{name:'Next pattern',exact:true}).click();
 await expect(page.locator('.network')).toBeVisible();
 measurements.relationshipEdge=await contrast(page,'.network line','stroke');
 await page.locator('.network').screenshot({path:`/private/tmp/iq12-a11y-${baseline?'before':'after'}/relationship-desktop.png`});
 await page.getByRole('button',{name:'Return to question',exact:true}).click();
 measurements.benchmarkLine=await contrast(page,'.trend polyline[stroke-dasharray]','stroke');
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 measurements.tableHeading=await contrast(page,'th');
 measurements.legendSelected=await contrast(page,'.dotplot-team');
 await page.locator('.dotplot-team').first().click();
 await expect(page.locator('.dotplot-team').first()).toHaveAttribute('aria-pressed','false');
 measurements.legendDeselected=await contrast(page,'.dotplot-team');
 const path=process.env.IQ12_A11Y_BASELINE?'/private/tmp/iq12-a11y-before/contrast.json':'/private/tmp/iq12-a11y-after/contrast.json';
 writeFileSync(path,JSON.stringify(measurements,null,2));
 if(!baseline)for(const [key,value] of Object.entries(measurements) as any){expect(value.ratio,key).toBeGreaterThanOrEqual(['relationshipEdge','benchmarkLine'].includes(key)?3:4.5);}
});

test('IQNotes are compact initially, expand independently in table flow, and show complete text',async({page})=>{
 test.skip(baseline);
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 const cards=page.locator('.score-note-card');await expect(cards).toHaveCount(5);
 for(const card of [cards.nth(0),cards.nth(2)])await card.getByRole('button',{name:'Generate notes',exact:true}).click();
 const first=cards.nth(0),other=cards.nth(2);
 await expect(first.getByRole('button',{name:'Show more'})).toHaveAttribute('aria-expanded','false');
 await expect(first.locator('.score-note-preview')).toContainText('…');
 const before=await first.evaluate(el=>el.closest('tr')!.getBoundingClientRect().height);
 await first.getByRole('button',{name:'Show more'}).press('Enter');
 await expect(first.getByRole('button',{name:'Show less'})).toHaveAttribute('aria-expanded','true');
 await expect(first.locator('.score-note-text')).toContainText(longNote.potential_impact.trim());
 expect(await first.evaluate(el=>el.closest('tr')!.getBoundingClientRect().height)).toBeGreaterThan(before);
 expect(await first.locator('.score-note-text').evaluate(el=>el.scrollHeight<=el.clientHeight+1)).toBe(true);
 await other.getByRole('button',{name:'Show more'}).click();
 await first.getByRole('button',{name:'Show less'}).click();
 await expect(other.getByRole('button',{name:'Show less'})).toHaveAttribute('aria-expanded','true');
 await first.getByRole('button',{name:'Show more'}).click();
 await first.screenshot({path:'/private/tmp/iq12-a11y-after/expanded-iqnote.png'});
 const ids=await cards.locator('.score-note-text').evaluateAll(els=>els.map(el=>el.id));expect(new Set(ids).size).toBe(ids.length);
});

test('native dialogs focus and contain keyboard navigation, block background, close with Escape and restore focus',async({page})=>{
 test.skip(baseline);
 for(const opener of [page.getByRole('button',{name:'View internal statistical evidence'}),page.getByRole('button',{name:'Team access',exact:true})]){
  await opener.focus();await opener.press('Enter');
  const dialog=page.getByRole('dialog');await expect(dialog).toBeVisible();
  expect(await dialog.evaluate(el=>el.contains(document.activeElement))).toBe(true);
  for(const key of ['Shift+Tab','Tab','Tab','Shift+Tab']){
   await page.keyboard.press(key);
   // Native modal focus navigation may include the browser chrome, but never a background control.
   expect(await page.evaluate(()=>document.activeElement===document.body||!!document.activeElement?.closest('dialog[open]'))).toBe(true);
  }
  expect(await page.locator('dialog').evaluate((el:HTMLDialogElement)=>el.matches(':modal'))).toBe(true);
  await page.keyboard.press('Escape');await expect(dialog).toHaveCount(0);await expect(opener).toBeFocused();
 }
 await page.locator('.saved-notes summary').click();
 const saved=page.locator('.saved-note-preview').first();await saved.focus();await saved.press('Enter');
 await expect(page.getByRole('dialog',{name:'Saved note'})).toBeVisible();
 await page.keyboard.press('Escape');await expect(saved).toBeFocused();
});

test('navigation, text and three-node diagrams remain readable without clipped evidence at all required widths',async({page})=>{
 test.skip(baseline);
 const a=a11yData.analysis['WH-O01-T01:2026'];
 const trio=a.inventory.find((i:any)=>i.displayed&&i.type==='Connected Strength'&&i.questions.length===3);
 for(const width of [320,375,768,900,1024,1440]){
  await page.setViewportSize({width,height:1000});
  await expect(page.getByLabel('Manager view',{exact:true})).toBeVisible();
  await expect(page.getByLabel('Manager view',{exact:true})).toHaveAccessibleName('Manager view');
  await expect(page.getByRole('button',{name:'Coverage report',exact:true})).toHaveCount(0);
  await page.getByRole('button',{name:'Engagement Progress',exact:true}).click();
  // All Teams now remains selected for organization reports; choose this test's individual network scope.
  await page.getByLabel('Team',{exact:true}).selectOption('WH-O01-T01');
  const q=trio.questions[0];await page.getByRole('button',{name:new RegExp(`^${q}:`)}).click();
  const relevant=a.inventory.filter((i:any)=>i.displayed&&i.type!=='Score Difference'&&i.questions.includes(q));
  for(let n=0;n<=relevant.findIndex((i:any)=>i.id===trio.id);n++)await page.getByRole('button',{name:'Next pattern',exact:true}).click();
  await expect(page.locator('.network .edge-value')).toHaveCount(3);
  for(const edge of await page.locator('.relationship-benchmark').all()){
   const font=await edge.evaluate(el=>parseFloat(getComputedStyle(el).fontSize)*el.closest('svg')!.getBoundingClientRect().width/(el.closest('svg') as SVGSVGElement).viewBox.baseVal.width);
   expect(font).toBeGreaterThanOrEqual(13.8);
  }
  const fits=await page.locator('.network foreignObject').evaluateAll(elements=>elements.every(el=>el.firstElementChild!.getBoundingClientRect().height<=el.getBoundingClientRect().height+1));
  expect(fits,`network labels fit at ${width}`).toBe(true);
  if([320,768,1440].includes(width))await page.locator('.network').screenshot({path:`/private/tmp/iq12-a11y-after/relationship-${width}.png`});
  for(const name of ['Home','Score Analysis','Engagement Progress']){
   await page.getByRole('button',{name,exact:true}).click();
   expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),`${name} at ${width}`).toBe(true);
  }
 }
});

test('200 percent text resizing retains controls, expanded notes, and readable relationship evidence',async({page})=>{
 test.skip(baseline);
 await page.setViewportSize({width:768,height:1000});
 await page.addStyleTag({content:':root {font-size:32px !important;}'});
 await expect(page.getByLabel('Manager view',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Next pattern',exact:true}).click();
 await expect(page.locator('.network .edge-value').first()).toBeVisible();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 const card=page.locator('.score-note-card').first();await card.getByRole('button',{name:'Generate notes',exact:true}).click();
 await card.getByRole('button',{name:'Show more'}).click();
 expect(await card.locator('.score-note-text').evaluate(el=>el.scrollHeight<=el.clientHeight+1)).toBe(true);
 await page.setViewportSize({width:320,height:1000});
 await expect(page.getByLabel('Manager view',{exact:true})).toBeVisible();
 const yearsFit=await page.locator('.trend').evaluateAll(charts=>charts.every(chart=>{
   const boxes=[...chart.querySelectorAll('text')].filter(el=>/^20[0-9]{2}$/.test(el.textContent||'')).map(el=>el.getBoundingClientRect());
   return boxes.every((a,i)=>boxes.every((b,j)=>i===j || a.right<=b.left || b.right<=a.left || a.bottom<=b.top || b.bottom<=a.top));
 }));
 expect(yearsFit,'annual labels remain separate at 200% text size and 320px').toBe(true);
 const overflow=await page.evaluate(()=>[...document.querySelectorAll('body *')].filter(el=>el.getBoundingClientRect().right>innerWidth+1 && !el.closest('.table-scroll,.dotplot')).map(el=>({tag:el.tagName,css:el.className,right:el.getBoundingClientRect().right})).slice(0,15));
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),JSON.stringify(overflow)).toBe(true);
});

test('200 percent zoom-equivalent reflow retains navigation, scores and dialog operation',async({browser,baseURL})=>{
 test.skip(baseline);
 // 1440 physical pixels at DPR 2 -> 720 CSS pixels: the reflow geometry of 200% zoom.
 const context=await browser.newContext({viewport:{width:720,height:500},deviceScaleFactor:2});
 const page=await context.newPage();await accessibilityFixture(page);await page.goto(baseURL!);
 await expect(page.getByRole('heading',{name:'Exploring Q00',exact:true})).toBeVisible();
 await expect(page.getByLabel('Manager view',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Score Analysis',exact:true}).click();
 await expect(page.locator('.percentile-chip')).toHaveCount(13);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
 const opener=page.getByRole('button',{name:'View Q00 details',exact:true});await opener.click();
 await expect(page.getByRole('dialog')).toBeVisible();await page.keyboard.press('Escape');await expect(opener).toBeFocused();
 await page.screenshot({path:'/private/tmp/iq12-a11y-after/zoom-equivalent-200.png',fullPage:true});
 await context.close();
});

test('Manager view remains keyboard reachable and changes the displayed profile on mobile',async({page})=>{
 test.skip(baseline);await page.setViewportSize({width:375,height:900});
 const control=page.getByLabel('Manager view',{exact:true});await expect(control).toBeVisible();
 await control.focus();await expect(control).toBeFocused();
 await control.selectOption('WH-O01-T01');await expect(control).toHaveValue('WH-O01-T01');
 await expect(page.getByLabel('Team',{exact:true}).locator('option')).toHaveCount(1);
 await control.selectOption('coordinator');await expect(control).toHaveValue('coordinator');
 await expect(page.getByLabel('Team',{exact:true}).locator('option')).toHaveCount(12); // Eleven teams plus the new All Teams report scope.
});
