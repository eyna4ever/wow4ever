/**
 * Étape 08 forum: captures desktop/mobile + 4 densités, pas de données de maquette.
 * Usage: node elite08_playwright.mjs [baseUrl] [chrome] [shotDir]
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const base = process.argv[2] || 'http://127.0.0.1:8018';
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape08';
fs.mkdirSync(SHOT, { recursive: true });

const fails = [];
const ok = (name, cond, extra = '') => {
  if (cond) console.log('OK', name, extra);
  else { console.log('FAIL', name, extra); fails.push(name + ' ' + extra); }
};

async function shot(page, name) {
  await page.screenshot({ path: path.join(SHOT, name), fullPage: true });
}

(async () => {
  const browser = await chromium.launch({
    executablePath: chrome,
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  });

  const views = [
    [1648, 928],
    [1440, 900],
    [768, 1024],
    [390, 844],
    [3840, 2160],
  ];
  for (const [w, h] of views) {
    const context = await browser.newContext({ viewport: { width: w, height: h }, locale: 'fr-FR' });
    const page = await context.newPage();
    await page.goto(base + '/community/', { waitUntil: 'networkidle' });
    await page.waitForSelector('.wk-forum-table, .wk-forum-hero', { timeout: 20000 });
    const st = await page.evaluate(() => {
      const overflow = document.documentElement.scrollWidth > document.documentElement.clientWidth + 1;
      const table = document.querySelector('.wk-forum-table');
      const side = document.querySelector('.wk-forum-side');
      const dens = document.querySelectorAll('[data-wk-density-value]').length;
      const viewsCol = [...document.querySelectorAll('.wk-forum-table th')].some(th => /vues/i.test(th.textContent));
      return {
        overflow,
        hasTable: !!table,
        hasSide: !!side,
        dens,
        viewsCol,
        title: document.title,
        current: document.querySelector('.wk-ds-shell')?.getAttribute('data-wk-density'),
      };
    });
    ok(`layout-${w}x${h}`, st.hasTable && st.hasSide && st.dens === 4 && !st.viewsCol, JSON.stringify(st));
    ok(`no-hscroll-${w}x${h}`, !st.overflow, 'scrollWidth overflow');
    await shot(page, `forum-${w}x${h}.png`);
    await context.close();
  }

  // 4 densités at 1648
  const context = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
  const page = await context.newPage();
  await page.goto(base + '/community/', { waitUntil: 'networkidle' });
  for (const mode of ['ultra', 'compact', 'confort', 'tv']) {
    await page.click(`[data-wk-density-value="${mode}"]`);
    await page.waitForTimeout(150);
    const applied = await page.getAttribute('.wk-ds-shell', 'data-wk-density');
    ok(`density-${mode}`, applied === mode, applied);
    await shot(page, `forum-1648x928-density-${mode}.png`);
  }

  // topic page if a seeded topic exists
  const href = await page.locator('.wk-forum-table a[href*="/community/topics/"]').first().getAttribute('href').catch(() => null);
  if (href) {
    await page.goto(new URL(href, base).href, { waitUntil: 'networkidle' });
    await shot(page, 'forum-sujet-1648x928.png');
    ok('topic-page', await page.locator('article.post, .post-content, #reply').count() > 0, page.url());
    const ctxm = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: 'fr-FR' });
    const pm = await ctxm.newPage();
    await pm.goto(new URL(href, base).href, { waitUntil: 'networkidle' });
    await shot(pm, 'forum-sujet-390x844.png');
    await ctxm.close();
  } else {
    console.log('NOTE no topic to capture (empty forum is honest)');
  }

  await context.close();
  await browser.close();
  fs.writeFileSync(path.join(SHOT, 'report.json'), JSON.stringify({ fails, ok: fails.length === 0 }, null, 2));
  console.log(fails.length ? 'PLAYWRIGHT FAIL ' + fails.length : 'PLAYWRIGHT OK', SHOT);
  process.exit(fails.length ? 1 : 0);
})().catch(err => { console.error(err); process.exit(2); });
