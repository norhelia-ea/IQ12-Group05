import { test, expect } from "@playwright/test";
import { cachedDetectionFixture } from "./ai-fixture";
import { displayedRelationships, ordinal, format, hierarchyPalette } from "../src/presentation";

test("retained counting excludes Score Difference, hidden pairs and duplicate question views; ordinals and correlations only format", () => {
  const pair={id:"pair", displayed:true, type:"Unique Relationship", questions:["Q01","Q02"]};
  const trio={id:"trio", displayed:true, type:"Connected Weakness", questions:["Q01","Q02","Q03"]};
  expect(displayedRelationships([pair,pair,trio,{...pair,id:"hidden",displayed:false},
    {...pair,id:"score",type:"Score Difference",questions:["Q01"]}])).toEqual([pair,trio]);
  expect(displayedRelationships([])).toEqual([]);
  expect([80,55,1,2,3,11,12,13,21,22,23,99.6].map(ordinal))
    .toEqual(["80th","55th","1st","2nd","3rd","11th","12th","13th","21st","22nd","23rd","100th"]);
  expect([.754,.786,-.743].map(n=>format(n,2))).toEqual(["0.75","0.79","-0.74"]);
});

test.beforeEach(async ({page}) => { await cachedDetectionFixture(page); });

test("Home defaults to V2 detection involvement and keeps the score heatmap available", async ({page}) => {
  await page.goto("/");
  await expect(page.getByRole("heading", {name:"Exploring Q00"})).toBeVisible();
  const analysis=await (await page.request.get("/api/analysis?team_id=WH-O01-T01&year=2026")).json();
  const expected=Array.from({length:13},(_,index)=>{
    const question=`Q${String(index).padStart(2,"0")}`;
    return String(displayedRelationships(analysis.inventory).filter(f=>f.questions.includes(question)).length);
  });
  await page.getByRole("button",{name:"Home",exact:true}).click();
  const detectionTab=page.getByRole("tab",{name:"Detection Heatmap"});
  await expect(detectionTab).toHaveAttribute("aria-selected","true");
  const header=page.locator(".results-header");
  const titleBox=await header.getByRole("heading",{name:"Your results"}).boundingBox();
  const tabsBox=await header.getByRole("tablist",{name:"Your results view"}).boundingBox();
  const headerBox=await header.boundingBox();
  expect(titleBox && tabsBox && headerBox && tabsBox.x>titleBox.x &&
    tabsBox.y>=headerBox.y && tabsBox.y+tabsBox.height<=headerBox.y+headerBox.height+1).toBeTruthy();
  const heatmap=page.getByRole("region",{name:"Scrollable detection involvement counts"});
  await expect(page.getByRole("heading",{name:"Question Detection Involvement Across Teams"})).toBeVisible();
  await expect(heatmap.getByRole("row",{name:/^Nursing /}).locator("td")).toHaveText(expected);
  await page.getByRole("tab",{name:"Score Heatmap"}).click();
  await expect(page.getByRole("heading",{name:"Team Engagement Score Heatmap"})).toBeVisible();
  await detectionTab.click();
  await page.getByLabel("Survey year",{exact:true}).selectOption("2025");
  await expect(page.getByRole("region",{name:"Scrollable detection involvement counts"})).toContainText("2025");
});

test("Home counters reuse retained findings for team/year and All Teams; daily tip survives navigation and filters", async ({page}) => {
  let tipRequests=0;
  page.on("request", r => {if(r.url().includes("/api/daily-tip"))tipRequests++;});
  await page.goto("/");
  await expect(page.getByRole("heading", {name:"Exploring Q00"})).toBeVisible();
  await expect(page.locator(".sidebar-guide .daily-tip")).toContainText("Offline daily-tip browser fixture");
  await page.getByRole("button", {name:"Home",exact:true}).click();
  await expect(page.locator(".eyebrow")).toHaveText("Connect. Understand. Improve.");
  await expect(page.getByText("Welcome back! Continue where you left off, make progress on a different team, or look at topline results with IQ12.",{exact:true})).toBeVisible();
  await expect(page.getByRole("button",{name:"Coverage report",exact:true})).toHaveCount(0);
  const check = async (team:string, year:number) => {
    const bootstrap=await(await page.request.get("/api/bootstrap")).json();
    const ids=team==="all" ? bootstrap.teams.map((t:any)=>t.team_id) : [team];
    const analyses=await Promise.all(ids.map(async(id:string)=>(await page.request.get(`/api/analysis?team_id=${id}&year=${year}`)).json()));
    const items=displayedRelationships(analyses.flatMap(a=>a.inventory));
    for(const size of [2,3]) await expect(page.getByRole("region",{name:`${size}-question relationships`,exact:true}))
      .toContainText(`${items.filter(i=>i.questions.length===size).length} Detections Found`);
  };
  await check("WH-O01-T01",2026);
  await page.getByLabel("Team",{exact:true}).selectOption("WH-O01-T04");
  await check("WH-O01-T04",2026);
  await page.getByLabel("Survey year",{exact:true}).selectOption("2023");
  await check("WH-O01-T04",2023);
  await page.getByLabel("Team",{exact:true}).selectOption("all");
  await check("all",2023);
  expect(tipRequests).toBe(1);
  for(const width of [1440,768,390]) {
    await page.setViewportSize({width,height:1000});
    await expect(page.getByRole("region",{name:"2-question relationships",exact:true})).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBe(true);
  }
});

test("question counts, hierarchy backgrounds, two-decimal networks, notes privacy and whole percentile column", async ({page}) => {
  await page.goto("/");
  await expect(page.getByRole("heading",{name:"Exploring Q00"})).toBeVisible();
  const a=await(await page.request.get("/api/analysis?team_id=WH-O01-T01&year=2026")).json();
  const relationships=displayedRelationships(a.inventory);
  for(let n=0;n<=12;n++) {
    const q=`Q${String(n).padStart(2,"0")}`;
    await expect(page.getByRole("button",{name:new RegExp(`^${q}:`)}).locator("small"))
      .toHaveText(String(relationships.filter(i=>i.questions.includes(q)).length));
  }
  await expect(page.getByLabel("Related progress items")).toHaveCount(0);
  await expect(page.getByRole("textbox",{name:"Team feedback notes"})).toHaveAttribute("placeholder","What did you learn from your team? Type in feedback to help improve generated responses");
  await expect(page.locator("#feedback-privacy")).toHaveText("Keep notes free of employee names and sensitive information.");
  await expect(page.getByLabel("Message IQ12")).toHaveAttribute("placeholder","Ask IQ12 about this detection…");
  await page.getByRole("button",{name:/^Q03:/}).click();
  const rgb=await page.evaluate(hex=>{const el=document.createElement("span");el.style.color=hex;document.body.append(el);const v=getComputedStyle(el).color;el.remove();return v;},hierarchyPalette("Individual Contribution").fill);
  await expect(page.locator(".question-tag")).toHaveCSS("background-color",rgb);
  await page.getByRole("button",{name:/^Q00:/}).click();
  await page.getByRole("button",{name:"Next pattern",exact:true}).click();
  const first=relationships.find(i=>i.questions.includes("Q00")) as any;
  await expect(page.locator(".edge-value").first()).toHaveText(`r = ${format(first.edges[0].team_r,2)}`);
  await page.getByRole("button",{name:"Score Analysis",exact:true}).click();
  await expect(page.locator(".percentile-chip")).toHaveCount(13);
  for(const text of await page.locator(".percentile-chip").allTextContents()) expect(text.trim()).toMatch(/^\d+(st|nd|rd|th)$/);
  await expect(page.locator(".engagement-levels .lucide-users-round")).toHaveCount(1);
  await expect(page.locator(".engagement-levels .lucide-user-round")).toHaveCount(1);
  await expect(page.locator(".engagement-levels .lucide-user-round-x")).toHaveCount(1);
});

test("daily tip failure is unobtrusive and retries only on explicit request", async ({page}) => {
  let calls=0;
  await page.route(/\/api\/daily-tip(?:\?|$)/,route=>{
    calls++;
    return route.fulfill({json:{date:"2026-11-05",timezone:"America/New_York",status:"failed",tip:null,
      error:"The AI service could not complete this request. No automatic retry was made.",retry_at:null,
      next_refresh_at:new Date(Date.now()+86400000).toISOString()}});
  });
  await page.goto("/");
  await expect(page.locator(".sidebar-guide .daily-tip")).toContainText("could not complete");
  await page.getByRole("button",{name:"Home",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Your current progress"})).toBeVisible();
  await page.getByLabel("Survey year",{exact:true}).selectOption("2025");
  expect(calls).toBe(1);
  await page.locator(".sidebar-guide .daily-tip").getByRole("button",{name:"Try again"}).click();
  await expect.poll(()=>calls).toBe(2);
});

test("daily tip shows another worker's loading state then reuses its result", async ({page}) => {
  let calls=0;
  await page.clock.install();
  await page.route(/\/api\/daily-tip(?:\?|$)/, route => {
    calls++;
    return route.fulfill({json:{date:"2026-11-05",timezone:"America/New_York",
      status:calls===1?"generating":"ready",tip:calls===1?null:"Offline shared tip fixture after generation.",
      error:null,retry_at:null,next_refresh_at:new Date(Date.now()+86400000).toISOString()}});
  });
  await page.goto("/");
  await expect(page.locator(".sidebar-guide .daily-tip")).toContainText("Preparing today’s tip…");
  await page.getByRole("button",{name:"Home",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Your current progress"})).toBeVisible();
  await page.clock.fastForward(3100);
  await expect(page.locator(".sidebar-guide .daily-tip")).toContainText("after generation");
  expect(calls).toBe(2);
});

test("open application requests the next shared tip at the server's calendar boundary", async ({page}) => {
  let calls=0;
  await page.clock.install({time:new Date("2026-11-06T04:59:59Z")});
  await page.route(/\/api\/daily-tip(?:\?|$)/,route=>{
    calls++;
    return route.fulfill({json:{date:calls===1?"2026-11-05":"2026-11-06",timezone:"America/New_York",
      status:"ready",tip:`Offline calendar-day fixture ${calls}.`,error:null,retry_at:null,
      next_refresh_at:calls===1?"2026-11-06T00:00:00-05:00":"2026-11-07T00:00:00-05:00"}});
  });
  await page.goto("/");
  await expect(page.locator(".sidebar-guide .daily-tip")).toContainText("fixture 1");
  await page.clock.fastForward(1200);
  await expect(page.locator(".sidebar-guide .daily-tip")).toContainText("fixture 2");
  expect(calls).toBe(2);
});
