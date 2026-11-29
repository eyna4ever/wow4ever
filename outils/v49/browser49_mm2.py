"""V49 MM2 : fumée navigateur de l'Atlas mondial (Chrome sans tête, mobile 412x915, CSP de production).
Sert wiki/ du dépôt. Aucun déploiement. Sortie : captures mm2-fr.png / mm2-en.png dans /workspace/wowkipedia-v21-elite/v49-test/captures."""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[2]
ROOT = str(REPO / 'wiki')
OUT = Path('/workspace/wowkipedia-v21-elite/v49-test/captures')
OUT.mkdir(parents=True, exist_ok=True)
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'"
hits, problems = [], []

def check(cond, msg):
    if not cond: problems.append(msg)

class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Content-Security-Policy', CSP)
        super().end_headers()
    def log_message(self, fmt, *a):
        hits.append(self.path)
        if len(a) > 1 and str(a[1]) == '404':
            hits.append('404:' + self.path)
    def guess_type(self, p):
        return 'text/javascript' if p.endswith('.mjs') else super().guess_type(p)

srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8801), functools.partial(H, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:8801'
URLS = {'fr': '/fr/guides/atlas-mondial/', 'en': '/en/guides/world-atlas/'}
EMPTY = 'non documenté' if True else ''

def run_lang(pg, lang, errs):
    r = {}
    url = base + URLS[lang]
    pg.goto(url)
    pg.wait_for_selector('#wk-atlas-zone', timeout=8000)
    pg.wait_for_selector('.wk-map-pins .wk-pin, .wk-atlas-msg', timeout=8000)
    check(pg.locator('#wk-atlas-root').get_attribute('lang') == lang, f'{lang}: lang racine')
    n_tiles = pg.locator('.wk-map-tiles img').count()
    check(n_tiles == 12, f'{lang}: tuiles Durotar {n_tiles}')
    n_pin = pg.locator('.wk-map-pins .wk-pin').count()
    r['pins'] = n_pin
    check(n_pin > 0, f'{lang}: aucun repère à Durotar')
    labs = pg.locator('.wk-map-filters label').all()
    check(len(labs) == 20, f'{lang}: {len(labs)} filtres')
    empty_lbl = 'non documenté' if lang == 'fr' else 'not documented'
    disabled = pg.locator('.wk-map-filters input:disabled').count()
    check(disabled == 5, f'{lang}: catégories vides {disabled}')
    empty_text = pg.locator('.wk-map-filters label.is-empty').all_inner_texts()
    check(len(empty_text) == 5 and all(empty_lbl in x for x in empty_text), f'{lang}: libellé vide {empty_text}')
    # ouvrir un repère
    pg.evaluate("document.querySelector('.wk-map-frame').scrollIntoView({block:'center'})")
    pg.wait_for_timeout(200)
    pg.evaluate("document.querySelector('.wk-map-pins .wk-pin').click()")
    pg.wait_for_function("() => { const c=document.querySelector('.wk-map-card'); return c && !c.hidden && c.innerText.trim().length>8; }", timeout=4000)
    card = pg.locator('.wk-map-card').inner_text()
    r['card'] = card[:240]
    conf = 'Confirmé' if lang == 'fr' else 'Confirmed'
    est = 'à confirmer' if lang == 'fr' else 'to be confirmed'
    check(conf in card or est in card, f'{lang}: statut absent de la fiche')
    check('null' not in card and 'undefined' not in card, f'{lang}: null dans la fiche')
    # zoom
    before = pg.evaluate("document.querySelector('.wk-map-stage').style.transform")
    pg.locator('.wk-atlas-zoom button[aria-label]').first.click()
    pg.wait_for_timeout(200)
    after = pg.evaluate("document.querySelector('.wk-map-stage').style.transform")
    check(after != before and 'scale(' in after, f'{lang}: zoom inchangé ({before} -> {after})')
    # coordonnées
    frame = pg.locator('.wk-map-frame')
    box = frame.bounding_box()
    pg.mouse.move(box['x'] + box['width'] * 0.4, box['y'] + box['height'] * 0.4)
    xy = pg.locator('.wk-atlas-xy').inner_text()
    r['xy'] = xy
    check((',' in xy) or ('—' in xy) or ('-' in xy), f'{lang}: coordonnées {xy!r}')
    # fiche de zone
    zlink = pg.locator('.wk-atlas-msg a.wk-atlas-sheet')
    check(zlink.count() == 1, f'{lang}: lien fiche de zone')
    href = zlink.get_attribute('href') or ''
    check('/zones/durotar/' in href, f'{lang}: lien zone {href}')
    # recherche
    q = 'Innkeeper' if lang == 'en' else 'boar'
    pg.fill('#wk-atlas-q', q)
    pg.wait_for_selector('.wk-atlas-hits:not([hidden]) button', timeout=5000)
    n_hits = pg.locator('.wk-atlas-hits button').count()
    r['hits'] = n_hits
    check(n_hits >= 1, f'{lang}: recherche {q} sans résultat')
    # Hyjal : carte vide
    pg.select_option('#wk-atlas-zone', label='Mount Hyjal' if lang == 'en' else 'Mont Hyjal')
    pg.wait_for_timeout(600)
    msg = pg.locator('.wk-atlas-msg').first.inner_text()
    r['hyjal'] = msg
    expect = 'Aucun repère documenté' if lang == 'fr' else 'No documented marker'
    check(expect in msg, f'{lang}: Hyjal message {msg!r}')
    # Barrens : clusters au zoom 1
    label = 'The Barrens' if lang == 'en' else 'Les Tarides'
    pg.select_option('#wk-atlas-zone', label=label)
    pg.wait_for_timeout(800)
    # reset zoom if needed
    pg.locator('.wk-atlas-zoom button').nth(2).click()
    pg.wait_for_timeout(300)
    clusters = pg.locator('.wk-map-pins .wk-pin[data-cluster]').count()
    pins = pg.locator('.wk-map-pins .wk-pin').count()
    r['barrens'] = {'clusters': clusters, 'pins': pins}
    check(pins > 0, f'{lang}: Tarides sans repères')
    check(clusters > 0, f'{lang}: Tarides sans regroupement (pins={pins})')
    # cibles et débordement
    too_small = pg.evaluate("""() => {
      const sel = '#wk-atlas-zone, #wk-atlas-q, .wk-atlas-zoom button, .wk-map-filters label, .wk-map-card:not([hidden]) button';
      return [...document.querySelectorAll(sel)].map(el => {
        const r = el.getBoundingClientRect();
        return {w: Math.round(r.width), h: Math.round(r.height), t: (el.innerText||el.getAttribute('aria-label')||'').slice(0,40)};
      }).filter(x => x.w > 0 && x.h > 0 && (x.h < 36 || x.w < 36) && x.h < 36);
    }""")
    check(not too_small, f'{lang}: cibles < 36px {too_small}')
    sw = pg.evaluate('document.documentElement.scrollWidth')
    check(sw <= 412, f'{lang}: débordement horizontal {sw}')
    # menu Plus
    # le lien est injecté dans le panneau : ouvrir le menu si besoin n'est pas obligatoire, le nœud existe
    has = pg.evaluate("!!document.querySelector('[data-wk-atlas]')")
    check(has, f'{lang}: lien menu Plus absent')
    if lang == 'fr':
        # revenir à Durotar pour la capture (filtres + carte + éventuellement fiche)
        pg.select_option('#wk-atlas-zone', label='Durotar')
        pg.wait_for_timeout(500)
        pg.locator('.wk-atlas-zoom button').nth(2).click()
        pg.wait_for_timeout(200)
        if pg.locator('.wk-map-pins .wk-pin').count():
            pg.evaluate("document.querySelector('.wk-map-pins .wk-pin') && document.querySelector('.wk-map-pins .wk-pin').click()")
            pg.wait_for_timeout(200)
        pg.evaluate("document.getElementById('atlas').scrollIntoView()")
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(OUT / 'mm2-fr.png'), full_page=False)
    else:
        pg.select_option('#wk-atlas-zone', label='Durotar')
        pg.wait_for_timeout(500)
        pg.fill('#wk-atlas-q', 'Innkeeper')
        pg.wait_for_selector('.wk-atlas-hits:not([hidden]) button', timeout=4000)
        pg.evaluate("document.getElementById('atlas').scrollIntoView()")
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(OUT / 'mm2-en.png'), full_page=False)
    interesting = [e for e in errs if 'font' not in e.lower() and 'cinzel' not in e.lower() and 'status of 404' not in e.lower()]
    check(not interesting, f'{lang}: console {interesting}')
    # 404 atlas
    notfound = [h for h in hits if h.startswith('404:') and ('atlas' in h or 'wk-atlas' in h or 'carte/1411' in h)]
    check(not notfound, f'{lang}: 404 {notfound}')
    return r

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True)
    for lang in ('fr', 'en'):
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') and 'font' not in (m.location.get('url','') if hasattr(m,'location') and isinstance(getattr(m,'location',None), dict) else str(getattr(m,'location',''))).lower() and 'cinzel' not in str(m.text).lower() else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # CSP violations
        pg.on('requestfailed', lambda req: errs.append('fail:' + req.url) if 'font' not in req.url else None)
        info = run_lang(pg, lang, errs)
        print(lang, json.dumps(info, ensure_ascii=False)[:500])
        pg.close()
    ctx.close(); b.close()

print('404s', [h for h in hits if str(h).startswith('404:')][:20])
if problems:
    print('ÉCHECS:')
    for p in problems: print(' -', p)
    sys.exit(1)
print('OK', len(hits), 'requêtes, captures dans', OUT)
