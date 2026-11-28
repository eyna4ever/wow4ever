#!/usr/bin/env python3
"""V46 MM4 : captures mobiles (412×915, CSP de production) d'une recette avec objet recette + prix, FR et EN.
Enregistre : /workspace/wowkipedia-v21-elite/v46-test/captures/mm4-fr-objet-recette-prix.png
             /workspace/wowkipedia-v21-elite/v46-test/captures/mm4-en-recipe-item-price.png
Sert wiki/ du dépôt. Aucun déploiement."""
import functools, http.server, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
REPO = Path(__file__).resolve().parents[2]
OUT = Path('/workspace/wowkipedia-v21-elite/v46-test/captures')
OUT.mkdir(parents=True, exist_ok=True)
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; "
       "connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; "
       "object-src 'none'; upgrade-insecure-requests")
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Content-Security-Policy', CSP); super().end_headers()
    def log_message(self, *a): pass
    def guess_type(self, p):
        return 'text/javascript' if p.endswith('.mjs') else super().guess_type(p)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8799), functools.partial(H, directory=str(REPO/'wiki')))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:8799'
pages = [
    ('fr', '/fr/metiers/recettes-alchimie/', '#r-potion-d-explosion-de-sorts-mineure',
     OUT / 'mm4-fr-objet-recette-prix.png', 'objet recette', '5 pa'),
    ('en', '/en/professions/alchemy-recipes/', '#r-minor-spellblasting-potion',
     OUT / 'mm4-en-recipe-item-price.png', 'recipe item', '5s'),
]
problems = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    for lang, url, anc, dest, kind, price in pages:
        ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(base + url + anc, wait_until='networkidle')
        row = pg.locator(f'tr{anc}')
        row.wait_for(timeout=8000)
        # amener la ligne en haut de l'écran, sous le bandeau s'il y en a un
        row.evaluate("el => el.scrollIntoView({block: 'center', inline: 'nearest'})")
        # le tableau (class table-wrap) dépasse en largeur : on le fait défiler pour montrer
        # à la fois « objet recette » / « recipe item » et le prix d'achat, comme sur un téléphone.
        vis = pg.evaluate("""(sel) => {
          const tr = document.querySelector(sel);
          const wrap = tr.closest('.table-wrap');
          const kind = tr.children[2], src = tr.children[3];
          wrap.scrollLeft = Math.max(0, kind.offsetLeft - 8);
          const wr = wrap.getBoundingClientRect(), kr = kind.getBoundingClientRect(), sr = src.getBoundingClientRect();
          return {scrollLeft: wrap.scrollLeft, kindIn: kr.left >= wr.left-1 && kr.right <= wr.right+1,
                  srcIn: sr.left >= wr.left-1 && sr.right <= wr.right+1, kind: kind.innerText, src: src.innerText,
                  wrapW: wr.width, wrapSW: wrap.scrollWidth};
        }""", anc)
        pg.wait_for_timeout(300)
        text = row.inner_text()
        if kind not in text or price not in text:
            problems.append(f'{lang}: ligne sans « {kind} » ou « {price} » : {text!r}')
        if not vis['kindIn'] or price not in vis['src']:
            problems.append(f'{lang}: colonnes non visibles {vis}')
        pg.screenshot(path=str(dest), full_page=False)
        print(dest, dest.stat().st_size, 'octets', vis, 'errs', errs)
        ctx.close()
    b.close()
srv.shutdown()
if problems:
    raise SystemExit('PROBLEMES ' + repr(problems))
print('OK')
