import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const wiki = process.argv[2];
const chrome = process.argv[3] || '/usr/bin/google-chrome';
const SHOT = process.argv[4];
fs.mkdirSync(SHOT, { recursive: true });
const MIME = { '.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.woff2':'font/woff2','.xml':'application/xml','.txt':'text/plain','.gz':'application/gzip' };

function serve(root) {
  const server = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://127.0.0.1');
    let rel = decodeURIComponent(u.pathname);
    if (rel.endsWith('/')) rel += 'index.html';
    const file = path.normalize(path.join(root, rel));
    if (!file.startsWith(root)) { res.writeHead(403); res.end(); return; }
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(err.code === 'ENOENT' ? 404 : 500); res.end(); return; }
      res.writeHead(200, { 'content-type': MIME[path.extname(file)] || 'application/octet-stream' });
      res.end(data);
    });
  });
  return new Promise(r => server.listen(0, '127.0.0.1', () => r(server)));
}

const PAGES = [
  ['accueil-fr', '/fr/'],
  ['accueil-en', '/en/'],
  ['actualites-fr', '/fr/actualites/'],
  ['actualites-en', '/en/news/'],
  ['actualites-fiche-fr', '/fr/actualites/equilibrage-classes-10-novembre/'],
  ['encyclopedie-fr', '/fr/encyclopedie/'],
  ['encyclopedie-en', '/en/encyclopedia/'],
  ['wiki-az-fr', '/fr/wiki/'],
  ['zones-index-fr', '/fr/zones/'],
  ['zones-fiche-fr', '/fr/zones/durotar/'],
  ['zones-fiche-en', '/en/zones/durotar/'],
  ['donjons-index-fr', '/fr/donjons-raids/'],
  ['donjons-fiche-fr', '/fr/donjons-raids/donjon-d-ombrecroc/'],
  ['creatures-index-fr', '/fr/creatures/'],
  ['creatures-fiche-fr', '/fr/creatures/hogger-448/'],
  ['creatures-fiche-en', '/en/creatures/hogger-448/'],
  ['metiers-index-fr', '/fr/metiers/'],
  ['metiers-fiche-fr', '/fr/metiers/recettes-forge/'],
  ['objets-index-fr', '/fr/objets/'],
  ['objets-fiche-fr', '/fr/objets/worn-shortsword-25/'],
  ['quetes-index-fr', '/fr/quetes/'],
  ['jcj-index-fr', '/fr/jcj/'],
  ['classes-fiche-fr', '/fr/classes/paladin/'],
  ['races-fiche-fr', '/fr/races/orc-orque/'],
  ['guides-index-fr', '/fr/guides/'],
  ['guides-fiche-fr', '/fr/guides/installer-le-jeu-et-recuperer-son-compte/'],
  ['atlas-fr', '/fr/guides/atlas-mondial/'],
  ['sources-fr', '/fr/sources-et-licences/'],
  ['sources-en', '/en/sources-and-licences/'],
  ['le-jeu-fr', '/fr/le-jeu/'],
  ['glossaire-fr', '/fr/glossaire/'],
  ['design-system', '/design-system/'],
];

(async () => {
  const server = await serve(wiki);
  const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  const views = [[1648, 928], [390, 844]];
  const report = [];
  for (const [w, h] of views) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    for (const [name, url] of PAGES) {
      let resp;
      try { resp = await page.goto(base + url, { waitUntil: 'networkidle', timeout: 45000 }); }
      catch (e) { console.log('GOTO FAIL', name, url, e.message); report.push({name, url, error: e.message, w, h}); continue; }
      await page.waitForTimeout(200);
      try {
        await page.waitForSelector('.wk-ds-shell', { timeout: 8000 });
        await page.waitForSelector('[data-wk-density-value]', { timeout: 8000 });
      } catch (e) { console.log('WAIT FAIL', name, e.message); }
      const st = await page.evaluate(() => {
        const shell = document.querySelector('.wk-ds-shell');
        const overflow = document.documentElement.scrollWidth > document.documentElement.clientWidth + 2;
        const dens = document.querySelectorAll('[data-wk-density-value]').length;
        const bg = getComputedStyle(document.body).backgroundColor;
        const h1 = document.querySelector('h1');
        const h1c = h1 ? getComputedStyle(h1).color : '';
        return { status: 200, shell: !!shell, dens, overflow, bg, h1c, title: document.title };
      });
      st.status = resp ? resp.status() : 0;
      st.name = name; st.w=w; st.h=h;
      const contrast = await page.evaluate(() => {
        function parse(c){const m=String(c).match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);return m?[+m[1],+m[2],+m[3]]:null;}
        function lum([r,g,b]){const f=x=>{x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)};return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b);}
        function ratio(fg,bg){const a=lum(fg),b=lum(bg);const [hi,lo]=a>b?[a,b]:[b,a];return (hi+0.05)/(lo+0.05);}
        function bgOf(el){let e=el;while(e){const bg=parse(getComputedStyle(e).backgroundColor);if(bg && (bg[0]+bg[1]+bg[2]===0?getComputedStyle(e).backgroundColor.includes('0, 0, 0, 0')?false:true:true) && !/rgba\(\d+,\s*\d+,\s*\d+,\s*0\)/.test(getComputedStyle(e).backgroundColor)) return bg; e=e.parentElement;} return parse(getComputedStyle(document.body).backgroundColor);}
        const out=[];
        for (const sel of ['h1','p','a','.wk-ds-density legend']) {
          const el=document.querySelector(sel);
          if(!el) continue;
          const fg=parse(getComputedStyle(el).color); const bg=bgOf(el);
          if(fg&&bg) out.push({sel, ratio: Math.round(ratio(fg,bg)*100)/100, color:getComputedStyle(el).color, bg:null});
        }
        return out;
      });
      st.contrast = contrast;
      report.push(st);
      await page.screenshot({ path: path.join(SHOT, `${name}-${w}x${h}.png`), fullPage: false });
    }
    await ctx.close();
  }
  // 360 and 4K overflow check on a few types
  for (const [w,h] of [[360,800],[3840,2160]]) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h } });
    const page = await ctx.newPage();
    for (const [name, url] of [['accueil-fr','/fr/'],['creatures-fiche-fr','/fr/creatures/hogger-448/'],['zones-fiche-fr','/fr/zones/durotar/'],['encyclopedie-fr','/fr/encyclopedie/']]) {
      try {
        await page.goto(base + url, { waitUntil: 'networkidle', timeout: 45000 });
        const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 2);
        report.push({ name, w, h, overflow });
        await page.screenshot({ path: path.join(SHOT, `${name}-${w}x${h}.png`), fullPage: false });
      } catch (e) { console.log('GOTO FAIL', name, url, e.message); report.push({name,url,error:e.message,w,h}); }
    }
    await ctx.close();
  }
  await browser.close();
  server.close();
  const fails=[];
  for (const st of report) {
    if (st.error) { fails.push(st.name+' '+st.error); continue; }
    if (st.overflow) fails.push(st.name+' overflow '+st.w+'x'+st.h);
    if (st.shell === false) fails.push(st.name+' no-shell '+st.w);
    if (st.dens === 0) fails.push(st.name+' no-density '+st.w);
    if (st.contrast) {
      for (const c of st.contrast) {
        const need = c.sel === 'h1' ? 3 : 4.5;
        if (c.ratio < need) fails.push(st.name+' contrast '+c.sel+' '+c.ratio);
      }
    }
  }
  fs.writeFileSync(path.join(SHOT, 'report.json'), JSON.stringify({fails, report}, null, 2));
  console.log(fails.length ? 'PLAYWRIGHT FAIL '+fails.length+'\n'+fails.join('\n') : 'PLAYWRIGHT OK', report.length, SHOT);
  if (fails.length) process.exit(1);
})().catch(e => { console.error(e); process.exit(2); });
