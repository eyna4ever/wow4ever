/** Remplit le cache (profil persistant) avec la version servie actuellement (base 491e37). */
import { chromium } from 'playwright-core';
const [origin, profile] = process.argv.slice(2);
for (const dev of [{ id: 'desktop', viewport: { width: 1280, height: 860 }, touch: false }, { id: 'mobile360', viewport: { width: 360, height: 740 }, touch: true }])
for (const lang of ['fr', 'en']) {
  const ctx = await chromium.launchPersistentContext(`${profile}-${dev.id}-${lang}`, { viewport: dev.viewport, isMobile: dev.touch, hasTouch: dev.touch, executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-gpu'] });
  const p = await ctx.newPage();
  const atlas = lang === 'fr' ? '/fr/guides/atlas-mondial/' : '/en/guides/world-atlas/';
  for (const u of [`/${lang}/`, `/${lang}/wiki/`, atlas + '?z=durotar', atlas + '?z=foret-d-elwynn&m=npc%3A448', `/${lang}/creatures/hogger-448/`]) {
    await p.goto(origin + u, { waitUntil: 'load' }); await p.waitForTimeout(800);
  }
  await p.goto(origin + `/${lang}/wiki/`, { waitUntil: 'load' });
  try { await p.locator('#wk-search-input').fill('Hogger'); await p.waitForTimeout(1500); } catch {}
  const html = await p.content();
  console.log(`prewarm ${dev.id}-${lang}: ${html.includes('wk-header.js?v=491e37') ? 'base 491e37 en cache' : 'ATTENTION jeton inattendu'}`);
  await ctx.close();
}
