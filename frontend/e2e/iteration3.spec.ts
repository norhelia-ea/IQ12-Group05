import { test, expect } from "@playwright/test";
import { cachedDetectionFixture } from "./ai-fixture";

test.beforeEach(async ({ page }) => { await cachedDetectionFixture(page); });

test("Iteration 3 shorthand and detection descriptions follow the selected finding", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", {name:"Exploring Q00"})).toBeVisible();
  const boot = await (await page.request.get("/api/bootstrap")).json();
  expect(boot.questions.map((q: {short:string}) => q.short)).toEqual([
    "Overall Satisfaction", "Clear Expectations", "Materials & Equipment", "Able to Be My Best",
    "Recognition", "Personal Support", "Urged Development", "Opinions Count",
    "Important Mission", "Commitment to Quality", "A Best Friend", "Progress Conversations", "Learning & Growth",
  ]);
  const analysis = await (await page.request.get("/api/analysis?team_id=WH-O01-T01&year=2026")).json();
  const relationships = analysis.inventory.filter((item: any) => item.displayed && item.type !== "Score Difference" && item.questions.includes("Q00"));
  await page.getByRole("button", { name: "Next pattern", exact: true }).click();
  const first = relationships[0];
  const description = page.locator(".detection-description");
  await expect(description).toBeVisible();
  await expect(description).toHaveCSS("text-align", "center");
  if (first.type === "Unique Relationship") {
    const direction = first.edges.every((edge: any) => edge.team_r < edge.benchmark_r) ? "weaker" : "stronger";
    await expect(description).toContainText(`${direction} correlation than the industry benchmark`);
  } else {
    await expect(description).toContainText("strong correlation with each other");
  }
  await expect(page.getByText("Preserved pair notes and history", { exact: true })).toHaveCount(0);
});

test("quick prompts use chat, while Saved Notes remain a separate action", async ({ page }) => {
  const chatRequests: any[] = [];
  let noteRequests = 0;
  await page.route(/\/api\/ai\/history\?/, route => route.fulfill({ json: [] }));
  await page.route(/\/api\/ai\/chat\?/, route => {
    chatRequests.push(route.request().postDataJSON());
    return route.fulfill({ json: { answer: "Explore the team's experience without assuming a cause.", citations: [] } });
  });
  page.on("request", request => { if (request.method() === "POST" && /\/api\/notes\?/.test(request.url())) noteRequests++; });
  await page.goto("/");
  await page.getByRole("button", { name: "Next pattern", exact: true }).click();
  const chat = page.getByRole("region", { name: "Understand this detection" });
  await chat.getByRole("button", { name: "Suggest Possible Dynamics" }).click();
  await expect(page.getByRole("textbox", { name: "Message IQ12" })).not.toBeEmpty();
  await page.getByRole("button", { name: "Send message" }).click();
  await expect.poll(() => chatRequests.length).toBe(1);
  expect(noteRequests).toBe(0);
  await expect(chat.locator(".chat-message.assistant")).toContainText("without assuming a cause");
  await chat.getByRole("button", { name: "Industry Impact" }).click();
  await expect(page.getByRole("textbox", { name: "Message IQ12" })).toHaveValue("If the detection is not discussed with employees, how might this affect their team and workplace?");
  await chat.getByRole("button", { name: "Questions to Ask" }).click();
  await expect(page.getByRole("textbox", { name: "Message IQ12" })).toHaveValue("Based on the detection, what are some additional questions I could ask the employees on this team?");
  const initialNotes = Number((await page.locator(".saved-notes summary").textContent())?.match(/\((\d+)\)/)?.[1] ?? 0);
  const note = page.getByRole("textbox", { name: "Team feedback notes" });
  await note.fill("The team discussed scheduling during a recent meeting.");
  await page.getByRole("button", { name: "Save notes", exact: true }).click();
  await expect.poll(() => noteRequests).toBe(1);
  await expect(page.locator(".saved-notes summary")).toHaveText(`Saved Notes (${initialNotes+1})`);
});

test("chat stays scrollable, keeps its input visible and preserves messages when collapsed", async ({ page }) => {
  const longHistory = Array.from({length: 18}, (_, index) => ({id:index+1,role:index%2 ? "user" : "assistant",content:`Earlier message ${index+1}. ${"Context ".repeat(25)}`,citations:[]}));
  await page.route(/\/api\/ai\/history\?/, route => route.fulfill({ json: longHistory }));
  await page.route(/\/api\/ai\/chat\?/, route => route.fulfill({ json: { answer: "A new reply.", citations: [] } }));
  await page.goto("/");
  const chat = page.getByRole("region", { name: "Understand this detection" });
  const history = chat.locator(".chat-history");
  await expect(history.locator(".chat-message")).toHaveCount(18);
  const dimensions = await history.evaluate(el => ({ scroll: el.scrollHeight, client: el.clientHeight }));
  expect(dimensions.scroll).toBeGreaterThan(dimensions.client);
  await expect(page.getByRole("textbox", { name: "Message IQ12" })).toBeVisible();
  await history.evaluate(el => { el.scrollTop=0; el.dispatchEvent(new Event("scroll")); });
  await page.getByRole("textbox", { name: "Message IQ12" }).fill("Follow-up question");
  await page.getByRole("button", { name: "Send message" }).click();
  await expect(history.locator(".chat-message")).toHaveCount(20);
  expect(await history.evaluate(el => el.scrollTop)).toBeLessThan(10);
  await chat.getByRole("button", { name: "Understand this detection" }).click();
  await expect(chat.getByRole("button", { name: "Understand this detection" })).toHaveAttribute("aria-expanded", "false");
  await expect(history).toHaveCount(0);
  await chat.getByRole("button", { name: "Understand this detection" }).click();
  await expect(history.locator(".chat-message")).toHaveCount(20);
  await expect(history).toContainText("A new reply.");
  await history.evaluate(el => { el.scrollTop=el.scrollHeight; el.dispatchEvent(new Event("scroll")); });
  await page.getByRole("textbox", { name: "Message IQ12" }).fill("Another question");
  await page.getByRole("button", { name: "Send message" }).click();
  await expect(history.locator(".chat-message")).toHaveCount(22);
  expect(await history.evaluate(el => el.scrollHeight-el.clientHeight-el.scrollTop)).toBeLessThan(10);
});

test("minimizing chat does not interrupt an in-flight reply", async ({ page }) => {
  let release!: () => void;
  const pending = new Promise<void>(resolve => { release=resolve; });
  await page.route(/\/api\/ai\/history\?/, route => route.fulfill({json:[]}));
  await page.route(/\/api\/ai\/chat\?/, async route => {
    await pending;
    return route.fulfill({json:{answer:"Reply preserved after minimizing.",citations:[]}});
  });
  await page.goto("/");
  const chat=page.getByRole("region",{name:"Understand this detection"});
  await page.getByRole("textbox",{name:"Message IQ12"}).fill("Can you explain this?");
  await page.getByRole("button",{name:"Send message"}).click();
  await chat.getByRole("button",{name:"Understand this detection"}).click();
  release();
  await chat.getByRole("button",{name:"Understand this detection"}).click();
  await expect(chat.locator(".chat-message.assistant")).toContainText("Reply preserved after minimizing.");
});
