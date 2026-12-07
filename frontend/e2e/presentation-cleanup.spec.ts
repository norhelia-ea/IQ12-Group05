import { test, expect } from "@playwright/test";
import { cachedDetectionFixture } from "./ai-fixture";

test("confirmed note deletion and chat clearing persist; cancellation keeps both", async ({ page }) => {
  await cachedDetectionFixture(page); // No live AI requests.
  let history = [
    { id: 1, role: "user", content: "Previous question", citations: [] },
    { id: 2, role: "assistant", content: "Previous answer", citations: [] },
  ];
  await page.route(/\/api\/ai\/history\?/, route => {
    if (route.request().method() === "DELETE") {
      const cleared = history.length;
      history = [];
      return route.fulfill({ json: { cleared } });
    }
    return route.fulfill({ json: history });
  });
  await page.goto("/");
  await expect(page.getByRole("button", { name: "Clear chat" })).toBeEnabled();
  page.once("dialog", dialog => dialog.dismiss());
  await page.getByRole("button", { name: "Clear chat" }).click();
  await expect(page.locator(".chat-message")).toHaveCount(2);
  page.once("dialog", dialog => dialog.accept());
  await page.getByRole("button", { name: "Clear chat" }).click();
  await expect(page.locator(".chat-message")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Clear chat" })).toBeDisabled();

  const noteText = "Presentation cleanup test note";
  await page.getByRole("textbox", { name: "Team feedback notes" }).fill(noteText);
  await page.getByRole("button", { name: "Save notes", exact: true }).click();
  await expect(page.getByText("Saved Notes (1)")).toBeVisible();
  await page.getByText("Saved Notes (1)").click();
  await expect(page.getByRole("button", { name: "Delete Saved Note" })).toBeVisible();
  page.once("dialog", dialog => dialog.dismiss());
  await page.getByRole("button", { name: "Delete Saved Note" }).click();
  await expect(page.getByText("Saved Notes (1)")).toBeVisible();
  page.once("dialog", dialog => dialog.accept());
  await page.getByRole("button", { name: "Delete Saved Note" }).click();
  await expect(page.getByText("No Saved Notes", { exact: true })).toBeVisible();
  await page.reload();
  await expect(page.getByText("No Saved Notes", { exact: true })).toBeVisible();
  await expect(page.getByRole("button", { name: "Clear chat" })).toBeDisabled();
  await page.getByRole("button", { name: "Home", exact: true }).click();
  await expect(page.getByRole("heading", { name: /Find a Solution\./ })).toBeVisible();
});
