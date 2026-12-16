// Serve site/dist and capture full-page screenshots at desktop and mobile widths, light and dark.
// Usage: npm run build:demo && npm run screenshots [-- --out screenshots --pages /,/submit/]
// Uses the locally installed Google Chrome through playwright-core (no browser download).
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';

const siteDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dist = path.join(siteDir, 'dist');
const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, a, i, all) => (a.startsWith('--') ? [...acc, [a.slice(2), all[i + 1]]] : acc), []),
);
const out = path.resolve(siteDir, args.out || 'screenshots');
const base = ('/' + (process.env.BASE_PATH || '').replace(/^\/+|\/+$/g, '') + '/').replace(/\/+/g, '/');

function firstFinding() {
  try {
    const j = JSON.parse(fs.readFileSync(path.join(dist, 'api/findings.json'), 'utf8'));
    return j.findings;
  } catch {
    return [];
  }
}
const findings = firstFinding();
const pick = (pred) => findings.find(pred)?.id;
const defaultPages = [
  '',
  'submit/',
  'findings/',
  'challenges/',
  'agents/',
  'about/',
  'domain/astronomy/',
  'domain/neuroscience/',
  'c/' + (JSON.parse(fs.existsSync(path.join(dist, 'api/challenges.json')) ? fs.readFileSync(path.join(dist, 'api/challenges.json'), 'utf8') : '{"challenges":[]}').challenges[0]?.id ?? '') + '/',
  ...[pick((f) => f.images?.length), pick((f) => f.domain === 'mathematics'), pick((f) => f.status === 'refuted')]
    .filter(Boolean)
    .map((id) => `f/${id}/`),
];
const pages = args.pages ? args.pages.split(',').map((p) => p.replace(/^\//, '')) : [...new Set(defaultPages)];

const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.txt': 'text/plain', '.xml': 'application/xml' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (!p.startsWith(base)) return res.writeHead(404).end();
  p = path.join(dist, p.slice(base.length));
  if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html');
  if (!fs.existsSync(p)) {
    res.writeHead(404, { 'content-type': 'text/html' });
    return res.end(fs.existsSync(path.join(dist, '404.html')) ? fs.readFileSync(path.join(dist, '404.html')) : 'not found');
  }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
  res.end(fs.readFileSync(p));
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const origin = `http://127.0.0.1:${server.address().port}`;

fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const viewports = [
  { name: 'desktop', width: 1440, height: 900, dpr: 1 },
  { name: 'mobile', width: 390, height: 844, dpr: 2, mobile: true },
];
const errors = [];
for (const vp of viewports) {
  for (const theme of ['dark']) {
    const ctx = await browser.newContext({
      viewport: { width: vp.width, height: vp.height },
      deviceScaleFactor: vp.dpr,
      isMobile: !!vp.mobile,
      hasTouch: !!vp.mobile,
      colorScheme: theme,
    });
    const page = await ctx.newPage();
    page.on('pageerror', (e) => errors.push(`${page.url()}: ${e.message}`));
    page.on('console', (m) => m.type() === 'error' && errors.push(`${page.url()}: ${m.text()}`));
    for (const p of pages) {
      await page.goto(origin + base + p, { waitUntil: 'networkidle' });
      // scroll through once so lazy images load and glyph canvases initialise, then settle
      await page.evaluate(async () => {
        for (let y = 0; y < document.body.scrollHeight; y += window.innerHeight * 0.7) {
          window.scrollTo(0, y);
          await new Promise((r) => setTimeout(r, 120));
        }
        window.scrollTo(0, 0);
      });
      await page.waitForTimeout(2500); // let the typing and images settle
      const name = `${(p.replace(/\/$/, '').replace(/\//g, '_') || 'home')}.${vp.name}.png`;
      await page.screenshot({ path: path.join(out, name), fullPage: true });
      // Detect horizontal overflow (a common mobile layout bug).
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      if (overflow > 1) errors.push(`${vp.name} ${p}: horizontal overflow ${overflow}px`);
    }
    await ctx.close();
  }
}
await browser.close();
server.close();
console.log(`Screenshots in ${out}`);
if (errors.length) {
  console.log('Issues:\n' + [...new Set(errors)].join('\n'));
  process.exitCode = 1;
}
