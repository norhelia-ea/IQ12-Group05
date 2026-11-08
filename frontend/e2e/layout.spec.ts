import { cachedDetectionFixture } from "./ai-fixture";
import { test, expect } from "@playwright/test";

test.beforeEach(async ({ page }, info) => {
  if (!info.title.includes("persisted real AI output"))
    await cachedDetectionFixture(page);
});
import { fileURLToPath } from "node:url";

for (const viewport of [
  { width: 1920, height: 1080 },
  { width: 1470, height: 956 },
  { width: 1280, height: 800 },
  { width: 1024, height: 768 },
  { width: 768, height: 1024 },
  { width: 390, height: 844 },
  { width: 320, height: 740 },
]) {
  test(`accessible pages at 100% zoom: ${viewport.width}px`, async ({
    page,
  }) => {
    await page.setViewportSize(viewport);
    const requests: string[] = [];
    page.on("request", (request) => {
      if (request.method() === "POST" && /\/api\/ai\//.test(request.url()))
        requests.push(request.url());
    });
    await page.goto("/");
    await expect(
      page.getByRole("heading", { name: "Exploring Q00" }),
    ).toBeVisible();
    for (const name of ["Engagement Progress", "Score Analysis", "Home"]) {
      await page.getByRole("button", { name, exact: true }).click();
      await expect(
        page.getByRole("heading", { name, exact: true }),
      ).toBeVisible();
      if (name === "Score Analysis")
        await expect(page.locator("table")).toBeVisible();
      if (name === "Home") {
        await expect(
          page.getByRole("heading", { name: "Your current progress" }),
        ).toBeVisible();
        await expect(
          page.locator(".team-progress-list button").first(),
        ).toBeVisible();
      }
      const sizes = await page.evaluate(() => {
        const main = document.querySelector("main")!;
        const sidebar = document.querySelector(".sidebar")!;
        return {
          zoom: window.visualViewport?.scale,
          root: getComputedStyle(document.documentElement).fontSize,
          body: getComputedStyle(document.body).fontSize,
          fits: document.documentElement.scrollWidth <= window.innerWidth + 1,
          overflowing: [...document.querySelectorAll('body *')].filter(el=>el.getBoundingClientRect().right>innerWidth+1 && !el.closest('.table-scroll,.dotplot')).slice(0,8).map(el=>({tag:el.tagName,css:String(el.className),right:el.getBoundingClientRect().right})),
          main: main.getBoundingClientRect().width,
          available: window.innerWidth - sidebar.getBoundingClientRect().width,
          sidebar: sidebar.getBoundingClientRect().width,
        };
      });
      expect(sizes.zoom).toBe(1);
      expect(sizes.root).toBe("16px");
      expect(sizes.body).toBe("16px");
      expect(sizes.fits, `${name} must fit ${viewport.width}px: ${JSON.stringify(sizes.overflowing)}`).toBe(true);
      expect(
        Math.abs(sizes.main - Math.min(sizes.available, 1640)),
      ).toBeLessThanOrEqual(2);
      const sidebarWidth =
        viewport.width >= 1550
          ? 245
          : viewport.width > 1200
            ? 228
            : viewport.width > 900
              ? 190
              : viewport.width > 600
                ? 70
                : 55;
      expect(sizes.sidebar).toBe(sidebarWidth);
      if ([1470, 390].includes(viewport.width)) {
        await page.screenshot({
          path: fileURLToPath(
            new URL(
              `../../runtime/screenshots/compact-${name.replaceAll(" ", "-").toLowerCase()}-${viewport.width}.png`,
              import.meta.url,
            ),
          ),
          fullPage: true,
        });
      }
    }
    await page
      .getByRole("button", { name: "Engagement Progress", exact: true })
      .click();
    // All Teams now remains selected for organization reports. This assertion
    // intentionally exercises an individual team's relationship network.
    await page.getByLabel("Team", { exact: true }).selectOption("WH-O01-T01");
    await page
      .getByRole("button", { name: "Next pattern", exact: true })
      .click();
    await expect(
      page.getByRole("img", { name: /Connected|Unique Relationship/ }),
    ).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth + 1,
      ),
      JSON.stringify(await page.evaluate(()=>[...document.querySelectorAll('body *')].filter(el=>el.getBoundingClientRect().right>innerWidth+1 && !el.closest('.table-scroll,.dotplot')).slice(0,12).map(el=>({tag:el.tagName,css:String(el.className),right:el.getBoundingClientRect().right}))))
    ).toBe(true);
    // Score Analysis now intentionally loads its five cached/real categories.
    // All these requests are intercepted by cachedDetectionFixture above.
    expect(requests.filter(url=>!url.includes('/api/ai/score-notes?'))).toEqual([]);
    expect(requests.length).toBeLessThanOrEqual(5);
    expect(requests.every(url=>new URL(url).searchParams.get('team_id')==='all' &&
      new URL(url).searchParams.get('year')==='2026')).toBe(true);
  });
}
