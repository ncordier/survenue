const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const baseUrl = (process.env.BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');
const axePath = require.resolve('axe-core/axe.min.js');
const pages = fs.readdirSync(root).filter(file => file.endsWith('.html')).sort();
const viewports = [
  { name: 'desktop', width: 1280, height: 900 },
  { name: 'mobile', width: 390, height: 844 }
];

async function waitForServer() {
  for (let attempt = 0; attempt < 40; attempt += 1) {
    try {
      const response = await fetch(`${baseUrl}/`, { signal: AbortSignal.timeout(2000) });
      if (response.ok) return;
    } catch {}
    await new Promise(resolve => setTimeout(resolve, 500));
  }
  throw new Error(`Serveur inaccessible: ${baseUrl}`);
}

async function main() {
  await waitForServer();
  const browser = await chromium.launch({ headless: true });
  const violations = [];
  try {
    for (const viewport of viewports) {
      const context = await browser.newContext({
        viewport: { width: viewport.width, height: viewport.height }
      });
      for (const file of pages) {
        const page = await context.newPage();
        const url = `${baseUrl}/${file}`;
        await page.goto(url, { waitUntil: 'networkidle' });
        await page.addScriptTag({ path: axePath });
        const results = await page.evaluate(async () => axe.run(document, {
          runOnly: {
            type: 'tag',
            values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
          }
        }));
        if (results.violations.length === 0) {
          console.log(`OK: ${file} (${viewport.name})`);
        }
        for (const violation of results.violations) {
          violations.push({
            page: file,
            viewport: viewport.name,
            id: violation.id,
            impact: violation.impact,
            help: violation.help,
            nodes: violation.nodes.map(node => ({
              target: node.target,
              summary: node.failureSummary
            }))
          });
        }
        await page.close();
      }
      await context.close();
    }
  } finally {
    await browser.close();
  }
  if (violations.length > 0) {
    console.error(JSON.stringify(violations, null, 2));
    throw new Error(`${violations.length} violation(s) axe-core`);
  }
  console.log(`OK: ${pages.length * viewports.length} contrôles axe-core`);
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
