// Smoke tests run against tests/server.js, which serves dist/ the way GitHub Pages does
// (trailing-slash redirects, 404.html with a 404 status). Set BASE_URL to test a live site.
const { defineConfig } = require("@playwright/test");

const PORT = 8765;
module.exports = defineConfig({
  testDir: "tests",
  timeout: 30_000,
  reporter: [["list"]],
  use: {
    baseURL: process.env.BASE_URL || `http://localhost:${PORT}`,
    channel: process.env.PW_CHANNEL || "chrome",
    // Pre-launch check: PW_HOST_MAP="flight-bridge.com 185.199.108.153" sends the browser
    // to GitHub before DNS points there (the certificate isn't issued yet, so errors are ignored).
    ...(process.env.PW_HOST_MAP && {
      launchOptions: { args: [`--host-resolver-rules=MAP ${process.env.PW_HOST_MAP}`] },
      ignoreHTTPSErrors: true,
    }),
  },
  projects: [
    { name: "phone", use: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } },
    { name: "tablet", use: { viewport: { width: 768, height: 1024 } } },
    { name: "desktop", use: { viewport: { width: 1440, height: 900 } } },
  ],
  webServer: process.env.BASE_URL ? undefined : {
    command: "node tests/server.js",
    url: `http://localhost:${PORT}/`,
    reuseExistingServer: true,
  },
});
