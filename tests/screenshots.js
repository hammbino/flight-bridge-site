// Full-page screenshots for visual review: node tests/screenshots.js [baseURL]
const { chromium } = require("@playwright/test");
const base = process.argv[2] || "http://localhost:8765";
const out = process.argv[3] || "test-results/shots";
const pages = ["/", "/platform/", "/agencies/", "/about/", "/contact/", "/privacy/", "/missing/"];
const widths = [390, 768, 1440];
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  for (const w of widths) {
    const page = await browser.newPage({ viewport: { width: w, height: 900 } });
    for (const p of pages) {
      await page.goto(base + p, { waitUntil: "networkidle" });
      await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } scrollTo(0, 0); });
      const name = (p.replace(/\//g, "") || "home") + `-${w}.png`;
      await page.screenshot({ path: `${out}/${name}`, fullPage: true });
    }
    await page.close();
  }
  await browser.close();
  console.log("saved to", out);
})();
