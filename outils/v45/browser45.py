"""v45 : fumée navigateur (Chrome sans tête, mobile 412x915, CSP de production, wiki = v45-test/tree/wiki). Aucun déploiement."""
import functools, http.server, json, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = '/workspace/wowkipedia-v21-elite/v45-test/tree/wiki'; OUT = Path('/workspace/wowkipedia-v21-elite/v45-test/captures')
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'"
hits = []
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self): self.send_header('Content-Security-Policy', CSP); super().end_headers()
    def log_message(self, fmt, *a):
        hits.append(self.path)
        if len(a)>1 and str(a[1])=='404': hits.append('404:'+self.path)
    def guess_type(self, p): return 'text/javascript' if p.endswith('.mjs') else super().guess_type(p)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8797), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:8797'; res = {}; problems = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    for lang in ('fr', 'en'):
        ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'{base}/{lang}/index.html'); pg.wait_for_load_state('networkidle')
        pg.click('[data-wk-search-open]'); inp = pg.locator('#wk-search-input')
        def q(text):
            inp.fill(''); inp.type(text, delay=5); pg.wait_for_timeout(1500)
            return {'status': pg.locator('#wk-search-status').inner_text() if pg.locator('#wk-search-status').count() else '',
                    'chips': pg.locator('.wk-search-box .wk-dfilters:not([hidden]) > .wk-dfilter').all_inner_texts()[:14],
                    'results': pg.locator('.wk-search-box ul.wk-search-results:not(.wk-dlist) > li strong').all_inner_texts()[:8],
                    'related': pg.locator('.wk-search-box .wk-related-chip').all_inner_texts()[:9]}
        qs = ['chaseur', 'hurlevent', 'zephras', 'alchimie'] if lang == 'fr' else ['huntr', 'stormwind', 'zephras', 'alchemy']
        r = {t: q(t) for t in qs}
        # clic sur la 2e puce de catégorie de la 1re requête
        r[qs[1]]['filtered'] = None
        inp.fill(''); inp.type(qs[1], delay=5); pg.wait_for_timeout(1200)
        chips = pg.locator('.wk-search-box > .wk-dfilters:not([hidden]) > .wk-dfilter, .wk-search-box .wk-dfilters:not([hidden]):not(.x) > .wk-dfilter')
        n = chips.count()
        if n >= 3:
            label = chips.nth(1).inner_text(); chips.nth(1).click(); pg.wait_for_timeout(600)
            r['click'] = {'chip': label, 'pressed': pg.locator('.wk-search-box [aria-pressed="true"]').first.inner_text(), 'results': pg.locator('.wk-search-box ul.wk-search-results:not(.wk-dlist) > li strong').all_inner_texts()[:8], 'status': pg.locator('#wk-search-status').inner_text()}
        pg.screenshot(path=str(OUT / f'v45-{lang}-mobile.png'))
        # tailles tactiles des puces
        r['min_chip_height'] = pg.evaluate("Math.min(...[...document.querySelectorAll('.wk-dfilter,.wk-related-chip')].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect().height))")
        r['overflow_x'] = pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
        r['errors'] = errs; res[lang] = r
        if errs: problems.append((lang, errs[:3]))
        if r['overflow_x']: problems.append((lang, 'débordement horizontal'))
        ctx.close()
    b.close()
res['404'] = sorted({h for h in hits if h.startswith('404:')}); res['fetched'] = sorted({h for h in hits if ('search-' in h or 'ui-core' in h) and not h.startswith('404:')})
print(json.dumps(res, ensure_ascii=False, indent=1)); print('PROBLEMES', problems)
