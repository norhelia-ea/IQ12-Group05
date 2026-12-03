import { test, expect } from "@playwright/test";
import { detailsFixture } from "./ai-fixture";

test("Detection Details waits for local AI contention and then completes", async ({page}) => {
  let attempts=0;
  await page.route(/\/api\/notes\?/,route=>route.fulfill({json:{notes:[],preserved_feedback:null}}));
  await page.route(/\/api\/ai\/details\/cached\?/,route=>route.fulfill({json:{available:false,details:null}}));
  await page.route(/\/api\/ai\/details\?/,route=>{
    attempts++;
    return attempts===1
      ? route.fulfill({status:409,headers:{"Retry-After":"2"},json:{code:"ai_busy",detail:"Another AI request is in progress."}})
      : route.fulfill({json:detailsFixture()});
  });
  await page.goto("/");
  await expect(page.getByText("Waiting for another AI request to finish before generating details…")).toBeVisible();
  await expect(page.locator(".details-columns")).toContainText("Browser fixture explanation 0.",{timeout:8000});
  expect(attempts).toBe(2);
  await expect(page.locator(".ai-error")).toHaveCount(0);
});

test("an unverified AI explanation stops with a neutral retry notice", async ({page}) => {
  await page.route(/\/api\/notes\?/,route=>route.fulfill({json:{notes:[],preserved_feedback:null}}));
  await page.route(/\/api\/ai\/details\/cached\?/,route=>route.fulfill({json:{available:false,details:null}}));
  await page.route(/\/api\/ai\/details\?/,route=>route.fulfill({status:503,json:{detail:"The AI implied a causal effect unsupported by the supplied analysis."}}));
  await page.goto("/");
  const notice=page.locator(".ai-error");
  await expect(notice).toContainText("IQ12 could not finish a verified explanation.");
  await expect(notice.getByRole("button",{name:"Retry AI generation"})).toBeVisible();
  await expect(notice).toHaveCSS("background-color","rgb(243, 245, 237)");
  await expect(page.getByText("Generating detection details and three questions…")).toHaveCount(0);
  await notice.locator("summary").click();
  await expect(notice).toContainText("causal effect unsupported");
});

test("automatic AI, immediate notes, failure recovery, and exact local snapshot restore", async ({
  page,
}) => {
  const notes: any[] = [];
  const snapshots = new Map<string, any>();
  let current: any = null;
  let calls = 0;
  let fail = false;
  let release: (() => void) | undefined;
  let waitForGeneration = false;
  const posts: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST") posts.push(r.url());
  });
  await page.route(/\/api\/notes\?/, (route) => {
    if (route.request().method() === "POST") {
      const input = route.request().postDataJSON();
      notes.push({
        ...input,
        saved_by: "coordinator",
        saved_at: new Date(2026, 9, 28, 12, notes.length).toISOString(),
        snapshot_id: null,
      });
    }
    return route.fulfill({ json: { notes, preserved_feedback: null } });
  });
  await page.route(/\/api\/ai\/details\/cached\?/, (route) =>
    route.fulfill({
      json: {
        available: !!current && current.note_ids.length === notes.length,
        details: current,
        previous_details: current,
      },
    }),
  );
  await page.route(/\/api\/ai\/details\?/, async (route) => {
    calls++;
    if (waitForGeneration)
      await new Promise<void>((resolve) => {
        release = resolve;
      });
    if (fail)
      return route.fulfill({
        status: 503,
        json: { detail: "Offline provider failure fixture" },
      });
    const ids = notes.map((n) => n.note_id);
    current = {
      ...detailsFixture(calls, ids),
      snapshot_id: `snapshot-${calls}`,
      cached: false,
    };
    const snapshot = {
      snapshot_id: current.snapshot_id,
      created_at: new Date().toISOString(),
      note_ids: ids,
      details: current,
      policy_version: "iq12-v2",
      prompt_version: "4-saved-notes",
      corpus_fingerprint: "fixture",
    };
    snapshots.set(snapshot.snapshot_id, snapshot);
    if (notes.length && !notes.at(-1).snapshot_id)
      notes.at(-1).snapshot_id = snapshot.snapshot_id;
    return route.fulfill({ json: current });
  });
  await page.route(/\/api\/ai\/snapshots\//, (route) => {
    const id = new URL(route.request().url()).pathname.split("/").at(-1)!;
    return route.fulfill({ json: snapshots.get(id) });
  });
  await page.goto("/");
  await expect(page.locator(".details-columns")).toContainText(
    "Browser fixture explanation 1.",
  );
  expect(calls).toBe(1);
  await expect(page.getByText("No Saved Notes", { exact: true })).toBeVisible();
  await page.reload();
  await expect(page.locator(".details-columns")).toContainText(
    "Browser fixture explanation 1.",
  );
  expect(calls).toBe(1); // Valid cache survives browser refresh without another generation.
  waitForGeneration = true;
  const text =
    "First conversation observation.\nThe complete text remains in its own note.";
  await page.getByRole("textbox", { name: "Team feedback notes" }).fill(text);
  await page.getByRole("button", { name: "Save notes", exact: true }).click();
  await expect(
    page.getByText("Saved Notes (1)", { exact: true }),
  ).toBeVisible();
  await expect(page.locator(".note-confirmation")).toContainText("Note saved");
  await expect(page.locator(".details-columns")).toContainText(
    "Browser fixture explanation 1.",
  );
  await expect.poll(() => !!release).toBe(true);
  waitForGeneration = false;
  release!();
  await expect(page.locator(".details-columns")).toContainText(
    "Browser fixture explanation 2.",
  );
  await expect(page.locator(".suggestion-list > div")).toHaveCount(3);
  const firstSnapshot = structuredClone(current);
  fail = true;
  await page
    .getByRole("textbox", { name: "Team feedback notes" })
    .fill("Later observation must never disappear during restoration.");
  await page.getByRole("button", { name: "Save notes", exact: true }).click();
  await expect(
    page.getByText("Saved Notes (2)", { exact: true }),
  ).toBeVisible();
  await expect(page.locator(".ai-error")).toContainText(
    "Offline provider failure fixture",
  );
  await expect(page.locator(".details-columns")).toContainText(
    firstSnapshot.what_it_means,
  );
  expect(calls).toBe(3);
  await page.locator(".saved-notes summary").click();
  await expect(page.locator(".saved-note-row").first()).toContainText(
    "Later observation",
  );
  const firstNote = page.locator(".saved-note-row").last();
  await firstNote.locator(".saved-note-preview").click();
  await expect(page.getByRole("dialog", { name: "Saved note" })).toContainText(
    text,
  );
  await page.getByRole("button", { name: "Close dialog" }).click();
  const postCount = posts.length;
  await firstNote.getByRole("button", { name: "Restore AI snapshot" }).click();
  await expect(page.locator(".snapshot-banner")).toContainText(
    "Historical AI view",
  );
  await expect(page.locator(".details-columns")).toContainText(
    firstSnapshot.what_it_means,
  );
  expect(posts.length).toBe(postCount);
  expect(notes).toHaveLength(2);
  expect(calls).toBe(3);
  await page.getByRole("button", { name: "Return to current AI" }).click();
  fail = false;
  await page.getByRole("button", { name: "Retry AI generation" }).click();
  await expect(page.locator(".details-columns")).toContainText(
    "Browser fixture explanation 4.",
  );
  expect(notes).toHaveLength(2);
  expect(current.note_ids).toEqual(notes.map((n) => n.note_id));
  await expect(page.locator(".ai-error")).toHaveCount(0);
  await page.getByRole("button", { name: "Refresh questions" }).click();
  await expect(page.locator(".details-columns")).toContainText(
    "Browser fixture explanation 5.",
  );
  expect(notes).toHaveLength(2);
  expect(snapshots.get(firstSnapshot.snapshot_id).details).toEqual(
    firstSnapshot,
  );
  await page.reload();
  await expect(
    page.getByText("Saved Notes (2)", { exact: true }),
  ).toBeVisible();
  await expect(page.locator(".details-columns")).toContainText(
    "Browser fixture explanation 5.",
  );
  expect(calls).toBe(5);
});

test("a late generation cannot replace a different team's active finding", async ({
  page,
}) => {
  let release!: () => void;
  let oldRequestStarted = false;
  await page.route(/\/api\/notes\?/, (route) =>
    route.fulfill({ json: { notes: [], preserved_feedback: null } }),
  );
  await page.route(/\/api\/ai\/details\/cached\?/, (route) =>
    route.fulfill({ json: { available: false, details: null } }),
  );
  await page.route(/\/api\/ai\/details\?/, async (route) => {
    const old =
      new URL(route.request().url()).searchParams.get("team_id") ===
      "WH-O01-T01";
    if (old) {
      oldRequestStarted = true;
      await new Promise<void>((resolve) => {
        release = resolve;
      });
    }
    return route.fulfill({
      json: {
        ...detailsFixture(),
        what_it_means: old
          ? "Old team fixture must stay out of the new view."
          : "New team active fixture.",
      },
    });
  });
  await page.goto("/");
  await expect.poll(() => oldRequestStarted).toBe(true);
  await page.getByLabel("Team", { exact: true }).selectOption("WH-O01-T02");
  await expect(page.locator(".details-columns")).toContainText(
    "New team active fixture.",
  );
  release();
  await expect(page.locator(".details-columns")).not.toContainText(
    "Old team fixture",
  );
});
