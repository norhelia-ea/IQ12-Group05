import { test, expect } from "@playwright/test";
import { cachedDetectionFixture, detailsFixture } from "./ai-fixture";
import {
  format,
  technicalFormat,
  scoreTone,
  heatColor,
  relationshipStyle,
  hierarchyPalette,
  teamColor,
} from "../src/presentation";

test("display rounding and colors preserve thresholds and technical evidence precision", () => {
  expect(format(4.26)).toBe("4.3");
  expect(format(-0.01)).toBe("0.0");
  expect(format(NaN)).toBe("—");
  expect(format(null)).toBe("—");
  expect(technicalFormat(0.00000012345678)).toBe("1.23457e-7");
  expect(technicalFormat(4.256789)).toBe("4.25679");
  expect(technicalFormat(null)).toBe("Not evaluable");
  expect(scoreTone(2.9999)).toBe("low");
  expect(scoreTone(3)).toBe("moderate");
  expect(scoreTone(3.9999)).toBe("moderate");
  expect(scoreTone(4)).toBe("high");
  expect(heatColor(1)).toBe("rgb(207, 139, 126)");
  expect(heatColor(3)).toBe("rgb(235, 211, 134)");
  expect(heatColor(3.5)).toBe("rgb(205, 198, 128)");
  expect(heatColor(4.5)).toBe("rgb(144, 171, 117)");
  expect(heatColor(5)).toBe("rgb(113, 157, 111)");
  expect(heatColor(3.51)).not.toBe(heatColor(3.5));
  expect(relationshipStyle(0.3999).label).toBe("Weak");
  expect(relationshipStyle(-0.4).label).toBe("Moderate");
  expect(relationshipStyle(0.7).label).toBe("Moderate");
  expect(relationshipStyle(-0.700001).label).toBe("Strong");
  expect(hierarchyPalette("Individual")).toEqual(
    hierarchyPalette("Individual Contribution"),
  );
  expect(teamColor("WH-O01-T02")).toBe("#b09b68");
});

test.beforeEach(async ({ page }) => {
  await cachedDetectionFixture(page);
});

test("Home heatmap shows actual 11 by 13 means and updates for the selected year", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Home", exact: true }).click();
  await expect(page.getByRole("button", { name: "Team scores", exact: true })).toHaveCount(0);
  const table = page.locator(".team-score-heatmap");
  await expect(
    page.getByRole("heading", { name: "Team Engagement Score Heatmap" }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Relationships", exact: true }),
  ).toHaveCount(0);
  await expect(table.locator("tbody tr")).toHaveCount(11);
  await expect(table.locator("tbody td")).toHaveCount(143);
  await expect(
    table.locator("thead th").filter({ hasText: "Questions" }),
  ).toBeVisible();
  const response = await page.request.get(
    "/api/scores?team_id=WH-O01-T01&year=2026",
  );
  const scores = await response.json();
  const first = table.locator("tbody tr").first().locator("td").first();
  await expect(first).toHaveText(scores.team_scores[0].means.Q00.toFixed(1));
  await expect(first).toHaveCSS(
    "background-color",
    heatColor(scores.team_scores[0].means.Q00),
  );
  await page.getByLabel("Survey year", { exact: true }).selectOption("2022");
  await expect(table.locator("caption")).toContainText("2022");
  const earlier = await (
    await page.request.get("/api/scores?team_id=WH-O01-T01&year=2022")
  ).json();
  await expect(first).toHaveText(earlier.team_scores[0].means.Q00.toFixed(1));
  await expect(first).toHaveCSS(
    "background-color",
    heatColor(earlier.team_scores[0].means.Q00),
  );
  await page.screenshot({
    path: "../runtime/screenshots/v2-phase5-heatmap-desktop.png",
    fullPage: true,
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({
    path: "../runtime/screenshots/v2-phase5-heatmap-mobile.png",
    fullPage: true,
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth + 1,
    ),
  ).toBe(true);
});

test("v2 logo, rings, hierarchy nodes and high precision inference remain readable", async ({
  page,
}) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  await expect(page.locator(".logo .logo-node")).toHaveCount(12);
  await expect(page.locator(".logo .logo-globe")).toHaveAttribute(
    "fill",
    "#b5dce8",
  );
  const analysis = await (
    await page.request.get("/api/analysis?team_id=WH-O01-T01&year=2026")
  ).json();
  const scores = await (
    await page.request.get("/api/scores?team_id=WH-O01-T01&year=2026")
  ).json();
  const ring = page.getByRole("button", { name: "Q00: Overall satisfaction" });
  await expect(ring).toHaveAttribute(
    "title",
    new RegExp(`Score ${scores.questions.Q00.mean.toFixed(1)} out of 5`),
  );
  await expect(ring.locator("span").first()).toHaveCSS("box-shadow", /rgb\(/);
  await expect(page.locator(".gauge-value").first()).toHaveText(
    scores.questions.Q00.mean.toFixed(1),
  );
  await page
    .getByRole("button", { name: "View internal statistical evidence" })
    .click();
  const modal = page.getByRole("dialog", {
    name: "Internal statistical evidence",
  });
  await expect(modal).toContainText("Nursing · 2026 · Q00");
  const raw = await (
    await page.request.get(
      `/api/evidence?team_id=WH-O01-T01&year=2026&finding_id=${encodeURIComponent(analysis.inventory.find((i: any) => i.type === "Score Difference" && i.questions[0] === "Q00").id)}`,
    )
  ).json();
  await expect(modal).toContainText(
    raw.finding.scores.Q00.team_mean.toPrecision(6),
  );
  await page.getByRole("button", { name: "Close dialog" }).click();
  await page.getByRole("button", { name: "Next pattern", exact: true }).click();
  await expect(page.locator(".finding-meta .type-badge")).toHaveCSS(
    "font-size",
    "14px",
  );
  const chart = page.locator(".network");
  await expect(chart).toBeVisible();
  expect(await chart.locator(".edge-value").allTextContents()).toEqual(
    expect.arrayContaining([expect.stringMatching(/r = -?\d\.\d{2}$/)]),
  );
  const label = await chart.getAttribute("aria-label");
  const item = analysis.inventory.find(
    (i: any) => label === `${i.type}: ${i.questions.join(", ")}`,
  );
  await expect(chart.locator('.relationship-node')).toHaveCount(
    item.questions.length,
  );
  const metadata = await (await page.request.get("/api/bootstrap")).json();
  for (let index = 0; index < item.questions.length; index++) {
    const q = metadata.questions.find(
      (q: any) => q.id === item.questions[index],
    );
    await expect(
      chart.locator('.relationship-node').nth(index),
    ).toHaveAttribute("fill", hierarchyPalette(q.hierarchy).fill);
  }
});

test("all five IQ12 Notes buttons show loading, errors, recovery and real category parameters", async ({
  page,
}) => {
  // A preserved older bootstrap label must not break category request membership.
  await page.route(/\/api\/bootstrap$/, async (route) => {
    const response = await route.fetch();
    if (!response.ok()) return route.fulfill({ response });
    const data = await response.json();
    data.questions = data.questions.map((q: any) => ({
      ...q,
      hierarchy:
        q.hierarchy === "Individual Contribution" ? "Individual" : q.hierarchy,
    }));
    return route.fulfill({ json: data });
  });
  let release!: () => void;
  const requests: string[][] = [];
  await page.route(/\/api\/ai\/score-notes\?/, async (route) => {
    const qs = new URL(route.request().url()).searchParams
      .get("questions")!
      .split(",");
    requests.push(qs);
    if (requests.length === 1) {
      await new Promise<void>((resolve) => {
        release = resolve;
      });
      return route.fulfill({
        status: 503,
        json: { detail: "Offline category generation failure fixture" },
      });
    }
    return route.fulfill({ json: detailsFixture(requests.length) });
  });
  await page.goto("/");
  await page
    .getByRole("button", { name: "Score Analysis", exact: true })
    .click();
  const cards = page.locator(".notes-grid > div");
  await expect(cards).toHaveCount(5);
  await expect(cards.nth(2)).toContainText("Individual Contribution");
  await cards
    .first()
    .getByRole("button", { name: "Generate notes", exact: true })
    .click();
  await expect(cards.first().getByRole("status")).toContainText(
    "Generating notes",
  );
  await expect.poll(() => !!release).toBe(true);
  release();
  await expect(cards.first().getByRole("alert")).toContainText(
    "Offline category generation failure fixture",
  );
  await cards
    .first()
    .getByRole("button", { name: "Retry notes", exact: true })
    .click();
  await expect(cards.first()).toContainText("Browser fixture explanation 2.");
  await expect(cards.first().getByRole("alert")).toHaveCount(0);
  for (let i = 1; i < 5; i++) {
    await cards
      .nth(i)
      .getByRole("button", { name: "Generate notes", exact: true })
      .click();
    await expect(
      cards.nth(i).getByRole("button", { name: "Refresh notes" }),
    ).toBeVisible();
  }
  expect(requests).toEqual([
    ["Q00"],
    ["Q00"],
    ["Q01", "Q02"],
    ["Q03", "Q04", "Q05", "Q06"],
    ["Q07", "Q08", "Q09", "Q10"],
    ["Q11", "Q12"],
  ]);
});

test("team managers see only their authorized row in the Home score heatmap", async ({
  page,
}) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  expect(
    (
      await page.request.post("/api/access/WH-O01-T02", {
        data: { enabled: true },
      })
    ).ok(),
  ).toBe(true);
  expect(
    (
      await page.request.post("/api/session", {
        data: { profile: "WH-O01-T02" },
      })
    ).ok(),
  ).toBe(true);
  await page.reload();
  await expect(
    page.getByRole("heading", { name: "Exploring Q00" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Home", exact: true }).click();
  await expect(page.getByRole("button", { name: "Team scores", exact: true })).toHaveCount(0);
  const table = page.locator(".team-score-heatmap");
  await expect(table.locator("tbody tr")).toHaveCount(1);
  await expect(table.locator("tbody tr th")).toHaveText("Emergency Services");
  await expect(table.locator("tbody td")).toHaveCount(13);
  await expect(
    page.locator(".team-score-map .section-description"),
  ).toContainText("your authorized team");
});
