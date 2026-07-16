import { mkdir } from "node:fs/promises";
import { existsSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = path.resolve(import.meta.dirname, "..");
const screenshots = path.join(root, "tmp", "screenshots");
await mkdir(screenshots, { recursive: true });

const chromePath = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const browser = await chromium.launch(existsSync(chromePath) ? { executablePath: chromePath } : {});
const page = await browser.newPage({ viewport: { width: 1440, height: 980 } });

await page.goto("http://127.0.0.1:5173", { waitUntil: "networkidle" });
await page.getByRole("button", { name: /create referral case/i }).click();
await page.locator('input[type="file"]').setInputFiles([
  path.join(root, "sample-data", "case-001", "gp-referral.pdf"),
  path.join(root, "sample-data", "case-001", "medication-list.pdf"),
  path.join(root, "sample-data", "case-001", "pathology-report.pdf"),
]);
await page.getByText("gp-referral.pdf").waitFor({ timeout: 15000 });
await page.getByRole("button", { name: /^analyse$/i }).click();
await page.getByText("Persistent lower abdominal pain", { exact: false }).waitFor({ timeout: 20000 });
await page.getByRole("button", { name: /view evidence for reason for referral/i }).click();
await page.getByText("gp-referral.pdf, page 1").waitFor({ timeout: 10000 });
await page.screenshot({ path: path.join(screenshots, "desktop-evidence.png"), fullPage: true });
await page.keyboard.press("Escape");

await page.getByRole("button", { name: /^ask$/i }).click();
await page.getByText("full blood count", { exact: false }).first().waitFor({ timeout: 15000 });
await page.screenshot({ path: path.join(screenshots, "desktop-review.png"), fullPage: true });

const hasHorizontalOverflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);

const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true });
await mobile.goto("http://127.0.0.1:5173", { waitUntil: "networkidle" });
await mobile.screenshot({ path: path.join(screenshots, "mobile-initial.png"), fullPage: true });
const mobileOverflow = await mobile.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);

await browser.close();

if (hasHorizontalOverflow || mobileOverflow) {
  throw new Error("Detected horizontal overflow in desktop or mobile viewport.");
}

console.log("UI smoke test passed. Screenshots written to tmp/screenshots.");
