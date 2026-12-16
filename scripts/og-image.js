// Renders scripts/og-image.html to src/static/assets/brand/og-image.png (1200x630).
// The logo is the original file, only scaled by the browser. Run: node scripts/og-image.js
const { chromium } = require("@playwright/test");
const path = require("path");
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await page.goto("file://" + path.join(__dirname, "og-image.html"));
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(__dirname, "..", "src/static/assets/brand/og-image.png") });
  await browser.close();
})();
