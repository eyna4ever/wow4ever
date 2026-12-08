/**
 * Regression: a long "The whole wiki" result must not sit behind the filter panel.
 * Serve wiki/ on 127.0.0.1, then run:
 *   node tests/v491-design/fiche01_registry_playwright.mjs http://127.0.0.1:8000 /path/to/chrome
 */
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright-core';

export async function testRegistry(browser, origin) {
  const cases = [
    { lang: 'en', query: 'Hogger', width: 360, touch: true, atlas: 'world-atlas' },
    { lang: 'en', query: 'Hogger', width: 393, touch: true, atlas: 'world-atlas' },
    { lang: 'en', query: 'Hogger', width: 768, touch: true, atlas: 'world-atlas' },
    { lang: 'fr', query: 'Lardeur', width: 393, touch: true, atlas: 'atlas-mondial' },
    { lang: 'en', query: 'Hogger', width: 1280, touch: false, atlas: 'world-atlas' },
  ];
  for (const { lang, query, width, touch, atlas } of cases) {
    const context = await browser.newContext({ viewport: { width, height: 800 }, isMobile: touch, hasTouch: touch });
    try {
      const page = await context.newPage();
      const entry = new URL(`/${lang}/wiki/`, origin).href;
      await page.goto(entry, { waitUntil: 'domcontentloaded' });
      await page.locator('#wk-search-input').fill(query);
      const result = page.locator('.wk-cresults [data-wk-id="npc:448"]').first();
      await result.waitFor();
      const checkLayout = () => result.evaluate(link => {
        const content = link.closest('.wk-search-inline');
        const panel = content.closest('.wk-da-mainpanel');
        return {
          naturalHeight: getComputedStyle(content).maxHeight === 'none',
          insidePanel: link.getBoundingClientRect().bottom <= panel.getBoundingClientRect().bottom,
          availableFilters: [...document.querySelectorAll('.wk-da-side.is-filters a')].some(a => a.getClientRects().length > 0),
        };
      });
      const measure = await checkLayout();
      assert.deepEqual(measure, { naturalHeight: true, insidePanel: true, availableFilters: true }, `${lang}/${width}`);
      if (touch) await result.tap({ timeout: 5000 });
      else await result.click({ timeout: 5000 });
      await page.waitForURL(u => u.pathname.endsWith(`/${atlas}/`) && u.searchParams.get('m') === 'npc:448');
      await page.goBack({ waitUntil: 'domcontentloaded' });
      await result.waitFor();
      assert.equal(await page.locator('#wk-search-input').inputValue(), query);
      await page.locator('.wk-da-side.is-filters a:visible').first().click({ trial: true, timeout: 5000 });
      console.log(`PASS ${lang}/${width}: result opens Atlas, Back restores search, filter links still work`);
    } finally { await context.close(); }
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const origin = process.argv[2] || 'http://127.0.0.1:8000';
  const browser = await chromium.launch({
    executablePath: process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome',
    args: ['--disable-gpu', '--no-sandbox', '--disable-dev-shm-usage'],
  });
  try { await testRegistry(browser, origin); }
  finally { await browser.close(); }
}
