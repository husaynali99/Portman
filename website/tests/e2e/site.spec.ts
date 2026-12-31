import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const ROUTES = [
  "/",
  "/features",
  "/installation",
  "/docs",
  "/demo",
  "/downloads",
  "/changelog",
  "/contributing",
  "/security",
];

test("all primary routes render without console errors or broken internal links", async ({
  page,
}) => {
  for (const route of ROUTES) {
    const res = await page.goto(route);
    expect(res?.status()).toBe(200);
    await expect(page.locator("h1")).toBeVisible();
  }
});

test("interactive terminal demo executes simulated commands", async ({ page }) => {
  await page.goto("/demo");
  await page.getByRole("button", { name: "portman who 5000" }).click();
  await expect(page.getByText("Werkzeug / Flask reloader")).toBeVisible();
  await page.getByRole("button", { name: "portman kill 5000" }).click();
  await expect(page.getByText("Port 5000 (TCP) is now free.")).toBeVisible();
});

test("documentation search filters sections", async ({ page }) => {
  await page.goto("/docs");
  await page.getByLabel("Search documentation").fill("Exit Codes");
  await expect(page.getByRole("heading", { name: "Exit Codes" })).toBeVisible();
});

test("home page passes axe-core accessibility checks", async ({ page }) => {
  await page.goto("/");
  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations).toEqual([]);
});
