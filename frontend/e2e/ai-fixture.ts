import type { Page } from "@playwright/test";

/** Explicit browser fixture: navigation/layout regression tests never spend API credits. */
export const detailsFixture = (version = 0, note_ids: string[] = []) => ({
  what_it_means: `Browser fixture explanation ${version}.`,
  why_it_matters: "Different experiences can inform a team conversation.",
  potential_impact: "Further conversation may clarify the context.",
  questions: [
    `Fixture question ${version}-1?`,
    `Fixture question ${version}-2?`,
    `Fixture question ${version}-3?`,
  ],
  citations: [],
  cached: true,
  model: "browser-test-fixture",
  note_ids,
});
export async function cachedDetectionFixture(page: Page) {
  await page.route(/\/api\/ai\/score-notes\?/, route => route.fulfill({json: detailsFixture()}));
  await page.route(/\/api\/daily-tip(?:\?|$)/, route => route.fulfill({json: {
    date: new Date().toISOString().slice(0,10), timezone: "America/New_York", status: "ready",
    tip: "Offline daily-tip browser fixture: invite a colleague to share one work experience.",
    error: null, retry_at: null, next_refresh_at: new Date(Date.now()+86400000).toISOString(),
  }}));
  await page.route(/\/api\/ai\/details\/cached\?/, (route) =>
    route.fulfill({ json: { available: true, details: detailsFixture() } }),
  );
  await page.route(/\/api\/ai\/details\?/, async (route) => {
    const scope = new URL(route.request().url()).search;
    const saved = await (await page.request.get(`/api/notes${scope}`)).json();
    return route.fulfill({
      json: detailsFixture(
        1,
        saved.notes.map((n: any) => n.note_id),
      ),
    });
  });
}
