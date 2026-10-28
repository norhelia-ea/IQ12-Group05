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
