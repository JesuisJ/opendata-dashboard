// UI smoke test: serves site/ (DEMO data) and checks every language x tab x viewport combination.
// Exit code 1 and a list of failing combinations when anything is wrong.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";

const PORT = 8765;
const BASE = `http://127.0.0.1:${PORT}`;
const LANGS = ["en", "fr", "ko"];
const EXPECTED_CANVASES = { weather: 4, transport: 3, bikes: 4, mobility: 2 };
const VIEWPORTS = [{ width: 1280, height: 900 }, { width: 390, height: 844 }];
const RAW_KEY = /\b(table|chart|bikes|mobility|status|history|tab|demo)\.[a-z_.]+\b/;

// Uses the local playwright (npm ci); falls back to the globally installed one for local runs.
async function loadPlaywright() {
  try {
    return await import("playwright");
  } catch {
    const root = execFileSync("npm", ["root", "-g"], { encoding: "utf8" }).trim();
    return createRequire(`${root}/`)("playwright");
  }
}

async function startServer() {
  const server = spawn("python3", ["-m", "http.server", String(PORT), "--bind", "127.0.0.1", "-d", "site"], { stdio: "ignore" });
  for (let i = 0; i < 50; i++) {
    try {
      await fetch(`${BASE}/index.html`);
      return server;
    } catch {
      await new Promise((resolve) => setTimeout(resolve, 100));
    }
  }
  server.kill();
  throw new Error("http.server did not start");
}

function watchPage(page, problems) {
  page.on("pageerror", (error) => problems.push(`pageerror: ${error.message}`));
  page.on("console", (msg) => {
    if (msg.type() !== "error") return;
    if (msg.location().url.endsWith("/data/dashboard.json")) return; // expected 404 before the DEMO fallback
    problems.push(`console error: ${msg.text()}`);
  });
}

// Pure check on values read from the page, so it can be reasoned about without a browser.
export function judge(tab, facts) {
  const problems = [];
  if (facts.canvases !== EXPECTED_CANVASES[tab]) problems.push(`canvas count ${facts.canvases}, expected ${EXPECTED_CANVASES[tab]}`);
  if (facts.tables !== facts.canvases) problems.push(`details.chart-table count ${facts.tables}, canvas count ${facts.canvases}`);
  if (facts.scrollWidth > facts.clientWidth) problems.push(`horizontal overflow ${facts.scrollWidth} > ${facts.clientWidth}`);
  if (facts.rawKey) problems.push(`raw i18n key visible: ${facts.rawKey}`);
  if (facts.badges < 1) problems.push("no DEMO badge");
  return problems;
}

async function readFacts(page) {
  return page.evaluate(() => {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const parts = [];
    while (walker.nextNode()) parts.push(walker.currentNode.textContent);
    const text = parts.join("\n"); // one line per text node, so adjacent elements do not glue words together
    return {
      canvases: document.querySelectorAll("#content canvas").length,
      tables: document.querySelectorAll("#content details.chart-table").length,
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
      badges: [...document.querySelectorAll(".badge")].filter((b) => b.textContent.trim() === "DEMO").length,
      text,
    };
  });
}

async function checkCombo(browser, lang, tab, viewport) {
  const context = await browser.newContext({ viewport });
  const page = await context.newPage();
  const problems = [];
  watchPage(page, problems);
  await page.goto(`${BASE}/?lang=${lang}#${tab}`);
  try {
    await page.waitForSelector("#content canvas", { timeout: 10000 });
  } catch {
    problems.push("no canvas rendered");
  }
  await page.waitForTimeout(300);
  const facts = await readFacts(page);
  facts.rawKey = RAW_KEY.exec(facts.text)?.[0];
  await context.close();
  return [...problems, ...judge(tab, facts)];
}

async function main() {
  const { chromium } = await loadPlaywright();
  const server = await startServer();
  const browser = await chromium.launch();
  const failures = [];
  let total = 0;
  try {
    for (const lang of LANGS) {
      for (const tab of Object.keys(EXPECTED_CANVASES)) {
        for (const viewport of VIEWPORTS) {
          total++;
          const problems = await checkCombo(browser, lang, tab, viewport);
          const name = `${lang} #${tab} ${viewport.width}px`;
          if (problems.length) failures.push(`FAIL ${name}\n  - ${problems.join("\n  - ")}`);
          else console.log(`ok   ${name}`);
        }
      }
    }
  } finally {
    await browser.close();
    server.kill();
  }
  if (failures.length) console.error(failures.join("\n"));
  console.log(`${total - failures.length}/${total} combinations passed`);
  process.exit(failures.length ? 1 : 0);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
