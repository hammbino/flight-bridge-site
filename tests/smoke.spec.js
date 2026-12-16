const { test, expect } = require("@playwright/test");

const PAGES = [
  { path: "/", h1: "From travel deals to booked trips. One connected platform." },
  { path: "/platform/", h1: "One connected workflow, from deal to booked trip." },
  { path: "/agencies/", h1: "Grow your agency without losing the human touch." },
  { path: "/about/", h1: "A builder and a travel operator." },
  { path: "/contact/", h1: "Let's talk." },
  { path: "/privacy/", h1: "Privacy" },
];

for (const { path, h1 } of PAGES) {
  test(`page ${path} renders cleanly`, async ({ page }) => {
    const errors = [];
    page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
    page.on("pageerror", (e) => errors.push(String(e)));
    const failed = [];
    page.on("requestfailed", (r) => failed.push(r.url()));
    page.on("response", (r) => { if (r.status() >= 400) failed.push(`${r.status()} ${r.url()}`); });

    const res = await page.goto(path, { waitUntil: "networkidle" });
    expect(res.status()).toBe(200);
    await expect(page.locator("h1")).toHaveCount(1);
    await expect(page.locator("h1")).toHaveText(h1);
    await expect(page).toHaveTitle(/FlightBridge/);
    const desc = await page.locator('meta[name="description"]').getAttribute("content");
    expect(desc.length).toBeGreaterThan(50);
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute("href", `https://flight-bridge.com${path}`);
    await expect(page.locator('meta[property="og:image"]')).toHaveCount(1);

    // Every image is loaded (scroll so lazy images load too).
    await page.evaluate(async () => {
      for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 50)); }
      window.scrollTo(0, 0);
    });
    await page.waitForLoadState("networkidle");
    const broken = await page.evaluate(() =>
      Array.from(document.images).filter((i) => !i.complete || i.naturalWidth === 0).map((i) => i.currentSrc || i.src));
    expect(broken).toEqual([]);

    // No sideways scrolling at any width.
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(overflow).toBeLessThanOrEqual(0);

    expect(errors).toEqual([]);
    expect(failed).toEqual([]);
  });
}

test("all internal links resolve", async ({ request }) => {
  const seen = new Set();
  for (const { path } of PAGES) {
    const html = await (await request.get(path)).text();
    for (const m of html.matchAll(/(?:href|src)="(\/[^"#?]*)/g)) seen.add(m[1]);
    for (const m of html.matchAll(/srcset="([^"]+)"/g))
      for (const part of m[1].split(",")) seen.add(part.trim().split(" ")[0]);
  }
  for (const url of seen) {
    const r = await request.get(url);
    expect(r.status(), url).toBe(200);
  }
});

test("missing pages get the custom 404 with a 404 status", async ({ page }) => {
  const res = await page.goto("/no-such-page/");
  expect(res.status()).toBe(404);
  await expect(page.locator("h1")).toHaveText("This page isn't here.");
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute("content", "noindex");
});

test("content security policy and referrer policy are set in the page", async ({ page }) => {
  await page.goto("/");
  const csp = await page.locator('meta[http-equiv="Content-Security-Policy"]').getAttribute("content");
  expect(csp).toContain("default-src 'self'");
  expect(csp).toContain("script-src 'none'");
  await expect(page.locator('meta[name="referrer"]')).toHaveAttribute("content", "strict-origin-when-cross-origin");
});

test("keyboard: skip link comes first and moves focus to main", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(page.locator(".skip")).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/#main$/);
});

test("departure board bars pick a page, and Play goes back to cycling", async ({ page }) => {
  await page.goto("/");
  const d = require("../src/data/departures.json");
  const pages = Math.ceil(d.rows.length / d.page_size);
  await expect(page.locator(".board-dots .pip")).toHaveCount(pages);
  const last = pages - 1;
  await page.locator(`.pip-${last}`).click();
  await expect(page.locator(`#bp-pick-${last}`)).toBeChecked();
  await page.mouse.move(0, 0); // hovering the board pauses it; move away so only the pick holds it
  await page.waitForTimeout(700);
  await expect(page.locator(`.bp-${last}`)).toBeVisible();
  for (let p = 0; p < last; p++) await expect(page.locator(`.bp-${p}`)).toBeHidden();
  await expect(page.locator(".board-resume")).toBeVisible();
  await page.locator(".board-resume").click();
  await expect(page.locator("#board-auto")).toBeChecked();
  await expect(page.locator(".board-resume")).toBeHidden();
});

test("contact uses the public address and a mailto link", async ({ page }) => {
  await page.goto("/contact/");
  const href = await page.locator(".contact-main .button").getAttribute("href");
  expect(href).toMatch(/^mailto:owner@flight-bridge\.com\?subject=/);
});

test("departure board lists every deal for screen readers and can be paused", async ({ page, request }) => {
  await page.goto("/");
  const deals = require("../src/data/departures.json").rows;
  await expect(page.locator(".board .visually-hidden tbody tr")).toHaveCount(deals.length);
  await expect(page.locator(".board-visual")).toHaveAttribute("aria-hidden", "true");
  await expect(page.getByRole("checkbox", { name: "Pause the departure board" })).toHaveCount(1);
  expect((await request.get("/board.css")).status()).toBe(200);
});
