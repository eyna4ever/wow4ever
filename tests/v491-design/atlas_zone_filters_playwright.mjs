/** Usage: serve wiki on loopback; node atlas_zone_filters_playwright.mjs http://127.0.0.1:8000 /path/to/chrome */
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright-core';

export async function testAtlasZones(browser, origin) {
  for (const [locale, viewport, touch] of [
    ['fr', { width: 393, height: 851 }, true], ['en', { width: 1280, height: 820 }, false],
  ]) {
    const fr = locale === 'fr';
    const ctx = await browser.newContext({ viewport, hasTouch: touch, isMobile: touch });
    try {
      const p = await ctx.newPage();
      const bugs = [];
      p.on('pageerror', e => bugs.push(e.message));
      const target = new URL(fr ? '/fr/guides/atlas-mondial/' : '/en/guides/world-atlas/', origin).href;
      const zone = p.locator('#wk-atlas-zone');
      const badge = id => p.locator(`#wk-atlas-root label[data-cat="${id}"] .wk-atlas-count`);
      const check = id => p.locator(`#wk-atlas-root input[data-cat="${id}"]`);
      const pins = p.locator('#wk-atlas-root .wk-pin');
      const count = () => pins.evaluateAll(nodes => nodes.reduce((n, node) => n + (Number(node.textContent) || 1), 0));
      const expectCount = (id, value) => p.waitForFunction(([cat, n]) => {
        const b = document.querySelector(`#wk-atlas-root label[data-cat="${cat}"] .wk-atlas-count`);
        return !!b && !b.closest('label').hidden && b.textContent === n;
      }, [id, String(value)]);
      await p.goto(target, { waitUntil: 'domcontentloaded' });
      await expectCount('npc', 264);
      assert.equal(await badge('treasure').innerText(), '232');
      assert.equal(await badge('quest').innerText(), '1');
      assert.ok(await badge('npc').isVisible());
      assert.equal(await check('fishing').isVisible(), false);
      const full = await count();
      assert.ok(full > 497);
      await check('treasure').uncheck();
      await p.waitForFunction(n => document.querySelectorAll('#wk-atlas-root .wk-pin').length &&
        [...document.querySelectorAll('#wk-atlas-root .wk-pin')].reduce((a,p)=>a+(Number(p.textContent)||1),0)<n, full);
      assert.equal(await badge('treasure').innerText(), '232'); // availability, not visible clusters
      await zone.selectOption('1429');
      await expectCount('npc', 273);
      assert.equal(await badge('treasure').innerText(), '310');
      assert.equal(await check('treasure').isChecked(), false);
      await check('treasure').check();
      await zone.selectOption('2665');
      await p.getByText(fr ? 'Aucun repère documenté dans cette zone.' : 'No documented marker in this zone.', { exact: true }).waitFor();
      assert.equal(await pins.count(), 0);
      assert.equal(await badge('npc').isVisible(), false);

      await p.goto(target + '?z=foret-d-elwynn&m=npc%3A448&q=Hogger', { waitUntil: 'domcontentloaded' });
      await p.getByText(fr ? /Lardeur : 7 positions/ : /Hogger: 7 positions/).first().waitFor();
      assert.equal(await count(), 7);
      await p.locator('.wk-atlas-clear-focus').click();
      await expectCount('npc', 273);
      assert.ok(await count() > 583);
      assert.equal(new URL(p.url()).searchParams.has('m'), false);
      assert.deepEqual(bugs, []);
      console.log(locale + ': zone counts, filters, empty zone, seven focus positions and return OK');
    } finally { await ctx.close(); }
  }

  const context = await browser.newContext();
  try {
    const p = await context.newPage();
    await p.route('**/positions-forever-491e16/1411.json?*', r => r.fulfill({ status: 503, body: '' }));
    await p.goto(new URL('/fr/guides/atlas-mondial/', origin).href, { waitUntil: 'domcontentloaded' });
    await p.getByText(/Cette zone n’a pas pu être chargée/).waitFor();
    assert.equal(await p.locator('.wk-atlas-count:visible').count(), 0);
    await p.locator('#wk-atlas-zone').selectOption('1429');
    await p.getByText('273', { exact: true }).first().waitFor();
    console.log('Failed position request reports loading error, not zero available');
    let letSlowFinish, notifySlowStarted;
    const slowCanFinish = new Promise(resolve => { letSlowFinish = resolve; });
    const slowStarted = new Promise(resolve => { notifySlowStarted = resolve; });
    await p.route('**/positions-forever-491e16/1436.json?*', async route => {
      notifySlowStarted();
      await slowCanFinish;
      await route.continue();
    });
    try {
      await p.locator('#wk-atlas-zone').selectOption('1436');
      await slowStarted;
      await p.locator('#wk-atlas-zone').selectOption('2665');
      await p.getByText('Aucun repère documenté dans cette zone.', { exact: true }).waitFor();
      const late = p.waitForResponse(r => r.url().includes('/positions-forever-491e16/1436.json'));
      letSlowFinish();
      await (await late).finished();
      assert.equal(await p.locator('#wk-atlas-zone').inputValue(), '2665');
      assert.equal(await p.locator('.wk-pin').count(), 0);
      assert.equal(new URL(p.url()).searchParams.get('z'), 'ile-de-zephras');
      console.log('Delayed earlier zone does not replace the current one');
    } finally { letSlowFinish(); }
  } finally { await context.close(); }
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const b = await chromium.launch({ executablePath: process.argv[3] || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  try { await testAtlasZones(b, process.argv[2] || 'http://127.0.0.1:8000'); }
  finally { await b.close(); }
}
