import { cachedDetectionFixture } from "./ai-fixture";
import { test, expect } from "@playwright/test";

test.beforeEach(async ({ page }, info) => {
  if (!info.title.includes("persisted real AI output"))
    await cachedDetectionFixture(page);
});

test("manager can explore scores, patterns, evidence, and reversible completion", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  let azureRequests = 0;
  page.on("request", (r) => {
    if (r.url().includes("openai.azure.com")) azureRequests++;
  });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Engagement Progress", exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Next pattern", exact: true }).click();
  await expect(
    page.getByRole("img", { name: /Connected|Unique Relationship/ }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "View internal statistical evidence" })
    .click();
  await expect(
    page.getByRole("dialog", { name: "Internal statistical evidence" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Close dialog" }).click();
  await page.getByRole("button", { name: "Mark as addressed" }).click();
  await expect(
    page.getByRole("button", { name: "Reopen issue" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Reopen issue" }).click();
  await expect(
    page.getByRole("button", { name: "Mark as addressed" }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Score Analysis", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: /survey overview/ }),
  ).toBeVisible();
  await page.getByRole("button", { name: "View Q02 details" }).click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Response distribution" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Close dialog" }).click();
  await page.getByRole("button", { name: "Home", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Your current progress" }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: /Nursing/ }).first(),
  ).toBeVisible();
  expect(errors).toEqual([]);
  expect(azureRequests).toBe(0);
});

test("responsive workspace remains usable and navigation makes no AI requests", async ({
  page,
}) => {
  const aiCalls: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST" && /\/api\/ai\//.test(r.url()))
      aiCalls.push(r.url());
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Q07: Employee voice" }).click();
  await expect(
    page.getByRole("heading", { name: "Exploring Q07" }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth + 1,
    ),
  ).toBe(true);
  expect(aiCalls).toEqual([]);
});

test("persisted real AI output loads without a generation request", async ({
  page,
}) => {
  const generationCalls: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST" && /\/api\/ai\//.test(r.url()))
      generationCalls.push(r.url());
  });
  const cached = page.waitForResponse(
    (r) => r.url().includes("/api/ai/details/cached") && r.status() === 200,
  );
  await page.goto("/");
  const result = await (await cached).json();
  test.skip(
    !result.available,
    "No previously generated output exists; this test never calls Azure to create it.",
  );
  await expect(page.locator(".suggestion-list > div")).toHaveCount(3);
  await expect(page.locator(".details-panel .sources a").first()).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Refresh questions" }),
  ).toBeVisible();
  expect(generationCalls).toEqual([]);
});

test("all-team scores, score heatmap and team details stay usable", async ({
  page,
}) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Score Analysis", exact: true })
    .click();
  await page.getByLabel("Team", { exact: true }).selectOption("all");
  await expect(
    page.getByRole("heading", { name: /survey overview/ }),
  ).toBeVisible();
  await expect(page.locator(".team-performance-details")).toBeVisible();
  await expect(page.locator(".error-banner")).toHaveCount(0);
  await page.getByRole("button", { name: "Home", exact: true }).click();
  await expect(page.getByRole("button", { name: "Team scores", exact: true })).toHaveCount(0);
  await expect(page.locator(".team-score-heatmap")).toBeVisible();
  await expect(page.locator(".error-banner")).toHaveCount(0);
});
