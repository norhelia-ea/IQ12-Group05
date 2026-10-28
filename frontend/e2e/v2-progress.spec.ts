import { cachedDetectionFixture } from "./ai-fixture";
import { test, expect } from "@playwright/test";

test.beforeEach(async ({ page }, info) => {
  if (!info.title.includes("persisted real AI output"))
    await cachedDetectionFixture(page);
});

test("v2 score notes cannot complete relationships and status follows the same relationship across questions", async ({
  page,
}) => {
  test.skip(
    !process.env.IQ12_E2E_BASE_URL,
    "Requires an explicitly isolated backend URL",
  );
  const posts: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST" && /\/api\/ai\//.test(r.url()))
      posts.push(r.url());
  });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  const params = "team_id=WH-O01-T01&year=2026";
  const read = async () =>
    (await page.request.get(`/api/analysis?${params}`)).json();
  const initial = await read();
  const score = initial.inventory.find(
    (i: any) => i.type === "Score Difference" && i.questions.includes("Q00"),
  );
  expect(score.displayed).toBe(true);
  expect(score.counts_toward_progress).toBe(false);
  expect(score.progress_id).toBeNull();
  await expect(
    page.getByRole("button", { name: "Mark as addressed", exact: true }),
  ).toHaveCount(0);
  await expect(page.getByLabel("Related progress items")).toBeVisible();
  await page
    .getByLabel("Conversation notes")
    .fill("Phase 3 browser fixture: score context only.");
  await page.getByRole("button", { name: "Save notes", exact: true }).click();
  await expect(
    page.getByRole("button", { name: "Saved", exact: true }),
  ).toBeVisible();
  const saved = await read();
  expect(saved.progress.done).toBe(initial.progress.done);
  expect(saved.states[score.id]?.addressed ?? 0).toBe(0);
  const notes = await (
    await page.request.get(
      `/api/notes?${params}&finding_id=${encodeURIComponent(score.id)}`,
    )
  ).json();
  expect(notes.notes.at(-1).text).toBe(
    "Phase 3 browser fixture: score context only.",
  );
  const relationship = initial.inventory.find(
    (i: any) =>
      i.displayed &&
      i.type !== "Score Difference" &&
      i.questions.includes("Q00"),
  );
  const label = `${relationship.type}: ${relationship.questions.join(", ")}`;
  await page
    .getByLabel("Related progress items")
    .getByRole("button", {
      name: `${relationship.type} · ${relationship.questions.join(" – ")}`,
      exact: true,
    })
    .click();
  await expect(
    page.getByRole("img", { name: label, exact: true }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Mark as addressed", exact: true })
    .click();
  await expect(
    page.getByRole("button", { name: "Reopen issue", exact: true }),
  ).toBeVisible();
  const otherQuestion = relationship.questions.find((q: string) => q !== "Q00");
  await page
    .getByRole("button", { name: new RegExp(`^${otherQuestion}:`) })
    .click();
  await expect(
    page.getByRole("heading", { name: `Exploring ${otherQuestion}` }),
  ).toBeVisible();
  const relevant = initial.inventory.filter(
    (i: any) =>
      i.displayed &&
      i.type !== "Score Difference" &&
      i.questions.includes(otherQuestion),
  );
  for (let i = 0; i <= relevant.length; i++) {
    if (await page.getByRole("img", { name: label, exact: true }).count())
      break;
    await page
      .getByRole("button", { name: "Next pattern", exact: true })
      .click();
  }
  await expect(
    page.getByRole("img", { name: label, exact: true }),
  ).toBeVisible();
  await expect(page.locator(".explore.detection-addressed")).toBeVisible();
  await expect(page.locator(".explore .addressed-label")).toContainText(
    "Done · shared across",
  );
  await expect(
    page.getByRole("button", { name: "Reopen issue", exact: true }),
  ).toBeVisible();
  const done = await read();
  expect(done.progress.done).toBe(initial.progress.done + 1);
  for (const q of relationship.questions)
    expect(done.progress.questions[q].done).toBe(
      initial.progress.questions[q].done + 1,
    );
  expect(
    Object.keys(done.states).filter((id) => done.states[id].addressed),
  ).toEqual([relationship.id]);
  await page.getByRole("button", { name: "Reopen issue", exact: true }).click();
  await expect(page.locator(".explore.detection-addressed")).toHaveCount(0);
  expect(posts).toHaveLength(1); // The note save now automatically refreshes AI.
});
