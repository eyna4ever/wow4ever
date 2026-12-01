import { chromium } from 'playwright-core';
import fs from 'fs';
import path from 'path';

const BASE = process.env.SHOT_BASE || 'http://127.0.0.1:8765';
const OUT = '/workspace/elite-refonte/captures-etape02';
const CHROME = '/usr/bin/google-chrome';
const sizes = [
  ['1648x928', 1648, 928],
  ['1440x900', 1440, 900],
  ['768x1024', 768, 1024],
  ['390x844', 390, 844],
];

async function shot(browser, url, file, w, h, after) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, locale: 'fr-FR' });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
  if (after) await after(page);
  await page.waitForTimeout(1200);
  await page.screenshot({ path: file, fullPage: false });
  await ctx.close();
  return file;
}

const report = { homeStyles: {}, focus: {}, density: {} };
fs.mkdirSync(OUT, { recursive: true });

const browser = await chromium.launch({
  executablePath: CHROME,
  args: ['--no-sandbox', '--disable-dev-shm-usage'],
  headless: true,
});

for (const [name, w, h] of sizes) {
  const file = path.join(OUT, `accueil-${name}.png`);
  await shot(browser, BASE + '/fr/', file, w, h);
  console.log('ACCUEIL', file);
}

{
  const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, deviceScaleFactor: 1, locale: 'fr-FR' });
  const page = await ctx.newPage();
  await page.goto(BASE + '/fr/', { waitUntil: 'domcontentloaded', timeout: 45000 });
  await page.waitForTimeout(400);
  report.homeStyles = await page.evaluate(() => {
    const cs = getComputedStyle(document.body);
    const root = getComputedStyle(document.documentElement);
    const word = document.querySelector('.wk-wordmark');
    return {
      bodyBg: cs.backgroundColor,
      wkBg: root.getPropertyValue('--wk-bg').trim(),
      wkGold: root.getPropertyValue('--wk-gold').trim(),
      wkText: root.getPropertyValue('--wk-text').trim(),
      wkPanel: root.getPropertyValue('--wk-panel').trim(),
      wkBorder: root.getPropertyValue('--wk-border').trim(),
      eliteBg: root.getPropertyValue('--wk-elite-bg').trim(),
      wordmarkColor: word ? getComputedStyle(word).color : null,
    };
  });
  console.log('STYLES', JSON.stringify(report.homeStyles));
  await ctx.close();
}

for (const [name, w, h] of sizes) {
  const file = path.join(OUT, `design-system-${name}.png`);
  await shot(browser, BASE + '/design-system/', file, w, h, async (page) => {
    await page.evaluate(() => { try { localStorage.removeItem('wk-density'); } catch (e) {} });
    await page.reload({ waitUntil: 'domcontentloaded' });
  });
  console.log('DS', file);
}

for (const mode of ['ultra', 'compact', 'tv']) {
  const file = path.join(OUT, `design-system-${mode}-1648x928.png`);
  await shot(browser, BASE + '/design-system/', file, 1648, 928, async (page) => {
    await page.evaluate((m) => localStorage.setItem('wk-density', m), mode);
    await page.reload({ waitUntil: 'domcontentloaded' });
    await page.waitForFunction((m) => {
      const el = document.querySelector('.wk-ds-shell');
      return el && el.getAttribute('data-wk-density') === m;
    }, mode);
  });
  console.log('DS MODE', mode, file);
}

{
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1, locale: 'fr-FR' });
  const page = await ctx.newPage();
  await page.goto(BASE + '/design-system/', { waitUntil: 'domcontentloaded', timeout: 45000 });
  await page.evaluate(() => localStorage.setItem('wk-density', 'ultra'));
  await page.reload({ waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(400);
  report.density.savedUltra = await page.getAttribute('.wk-ds-shell', 'data-wk-density');
  await page.check('input[data-wk-density-value="tv"]');
  report.density.afterTvClick = await page.getAttribute('.wk-ds-shell', 'data-wk-density');
  report.density.stored = await page.evaluate(() => localStorage.getItem('wk-density'));

  await page.locator('.wk-ds-action.is-primary').first().focus();
  const focusInfo = await page.evaluate(() => {
    const el = document.activeElement;
    if (!el) return { ok: false };
    const cs = getComputedStyle(el);
    return {
      tag: el.tagName,
      className: el.className,
      outline: cs.outline,
      outlineWidth: cs.outlineWidth,
      outlineColor: cs.outlineColor,
      outlineOffset: cs.outlineOffset,
      outlineStyle: cs.outlineStyle,
    };
  });
  report.focus = focusInfo;
  await page.screenshot({ path: path.join(OUT, 'design-system-focus-1440x900.png'), fullPage: false });
  console.log('FOCUS', JSON.stringify(focusInfo));
  await ctx.close();
}

await browser.close();
fs.writeFileSync(path.join(OUT, 'rapport-etape02.json'), JSON.stringify(report, null, 2));
console.log('REPORT_OK');
