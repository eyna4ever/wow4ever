"""V46 MM2 : fumée navigateur (Chrome sans tête, mobile 412x915, CSP de production). Sert le dossier wiki/ du dépôt. Aucun déploiement."""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
REPO = Path(__file__).resolve().parents[2]; ROOT = str(REPO / 'wiki'); OUT = Path('/workspace/wowkipedia-v21-elite/v46-test/captures'); OUT.mkdir(parents=True, exist_ok=True)
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'"
D = json.loads((REPO / 'wiki/crafting-data.json').read_text('utf-8'))
alt = next(r for r in D['recipes'] if r['r'] and any(len(s) > 1 for s in r['r']) and D['professions'][r['p']]['id'] == 'leatherworking')
hits = []
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self): self.send_header('Content-Security-Policy', CSP); super().end_headers()
    def log_message(self, fmt, *a):
        hits.append(self.path)
        if len(a) > 1 and str(a[1]) == '404': hits.append('404:' + self.path)
    def guess_type(self, p): return 'text/javascript' if p.endswith('.mjs') else super().guess_type(p)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8798), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:8798'; res = {}; problems = []
def check(cond, msg):
    if not cond: problems.append(msg)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    for lang, url in (('fr', '/fr/metiers/recettes-alchimie/'), ('en', '/en/professions/alchemy-recipes/')):
        ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(base + url); pg.wait_for_selector('.wk-craft-card', timeout=8000)
        r = {'cards': pg.locator('.wk-craft-card').count(), 'status': pg.locator('.wk-craft-status').inner_text(), 'pressed': pg.locator('.wk-craft-filters [aria-pressed="true"]').all_inner_texts()}
        check(r['cards'] == 25, f'{lang}: 25 cartes attendues'); check(any(x in r['pressed'] for x in ('Alchimie', 'Alchemy')), f'{lang}: métier de la page non présélectionné')
        # recherche FR/EN + faute de frappe
        q = pg.locator('#wk-craft-q')
        for text in (('elixir de force', 'strength elixir', 'elexir de force') if lang == 'fr' else ('strength elixir', 'élixir de force', 'elixer of strenth')):
            q.fill(text); pg.wait_for_timeout(400)
            r['q:' + text] = {'status': pg.locator('.wk-craft-status').inner_text(), 'first': pg.locator('.wk-craft-name strong').first.inner_text() if pg.locator('.wk-craft-card').count() else None}
            check(pg.locator('.wk-craft-card').count() > 0, f'{lang}: « {text} » sans résultat')
        # ajout + quantité
        q.fill('Minor Strength' if lang == 'en' else 'Force mineure'); pg.wait_for_timeout(400)
        pg.locator('button[data-key^="add:"]').first.click(); pg.wait_for_timeout(200)
        pg.locator('.wk-craft-qty-in').fill('3'); pg.locator('.wk-craft-qty-in').dispatch_event('change'); pg.wait_for_timeout(200)
        r['totals_alchimie'] = pg.locator('.wk-craft-totals').first.inner_text().split('\n')
        check(all(x.split('×')[0].isdigit() and int(x.split('×')[0]) % 3 == 0 for x in r['totals_alchimie']), f'{lang}: quantités non multiples de 3')
        # filtres : compétence 1-75 + origine formateur
        q.fill(''); pg.wait_for_timeout(300)
        pg.locator('button[data-key="s:1-75"]').click(); pg.locator('button[data-key="k:trainer"]').click(); pg.wait_for_timeout(200)
        r['filtered'] = pg.locator('.wk-craft-status').inner_text(); r['skill_inputs'] = [pg.locator('#wk-craft-min').input_value(), pg.locator('#wk-craft-max').input_value()]
        pg.locator('button[data-key="k:trainer"]').click(); pg.locator('button[data-key="s:all"]').click()
        # MM3 : origine « objet recette » (client) : filtre, libellé, texte d'origine avec « où l'obtenir : non indiqué »
        pg.locator('button[data-key="k:recipe-item"]').click(); pg.wait_for_timeout(250)
        r['recipe_item_status'] = pg.locator('.wk-craft-status').inner_text(); r['recipe_item_card'] = pg.locator('.wk-craft-card').first.inner_text()
        check(('Objet recette' if lang == 'fr' else 'Recipe item') in r['recipe_item_card'] and ('non indiqué' if lang == 'fr' else 'not stated') in r['recipe_item_card'], f'{lang}: carte objet recette')
        pg.locator('button[data-key="k:recipe-item"]').click()
        # alternative « A ou B » (travail du cuir)
        pg.locator('button[data-key="p:leatherworking"]').click(); q.fill(alt['e'] if lang == 'en' else alt['f']); pg.wait_for_timeout(400)
        pg.locator('.wk-craft-card', has_text=(alt['e'] if lang == 'en' else alt['f'])).first.locator('button[data-key^="add:"]').click(); pg.wait_for_timeout(200)
        r['pending_text'] = pg.locator('.wk-craft-pending').first.inner_text(); r['pending_items'] = pg.locator('.wk-craft-pending + ul li').all_inner_texts()
        before = pg.locator('.wk-craft-totals').first.inner_text()
        pg.locator('.wk-craft-pick .wk-dfilter').first.click(); pg.wait_for_timeout(200)
        after = pg.locator('.wk-craft-totals').first.inner_text()
        r['choice_adds_to_totals'] = before != after; check(before != after, f'{lang}: le choix n’ajoute rien aux totaux')
        check(pg.locator('.wk-craft-pending').count() == 0, f'{lang}: « à choisir » devrait disparaître après le choix')
        # persistance
        pg.reload(); pg.wait_for_selector('.wk-craft-entry', timeout=8000); r['persisted_entries'] = pg.locator('.wk-craft-entry').count(); check(r['persisted_entries'] == 2, f'{lang}: panier non restauré')
        # tailles tactiles + débordement
        r['min_target_px'] = pg.evaluate("Math.min(...[...document.querySelectorAll('.wk-craft button,.wk-craft input,.wk-craft a.wk-craft-link')].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect().height))")
        check(r['min_target_px'] >= 36, f'{lang}: cible tactile {r["min_target_px"]}px')
        r['overflow_x'] = pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"); check(not r['overflow_x'], f'{lang}: débordement horizontal')
        r['panel_overflow'] = pg.evaluate("(()=>{const p=document.querySelector('.wk-craft').getBoundingClientRect();return [...document.querySelectorAll('.wk-craft *')].filter(e=>e.offsetParent&&e.getBoundingClientRect().right>p.right+1).length})()"); check(r['panel_overflow'] == 0, f'{lang}: éléments hors du panneau')
        pg.evaluate("document.getElementById('calculateur').scrollIntoView()"); pg.wait_for_timeout(300); pg.screenshot(path=str(OUT / f'v46-{lang}-mobile.png'))
        pg.evaluate("window.scrollBy(0, 900)"); pg.wait_for_timeout(200); pg.screenshot(path=str(OUT / f'v46-{lang}-mobile-liste.png'))
        pg.locator('button[data-key="clear"]').click(); r['cleared'] = pg.locator('.wk-craft-empty').first.inner_text()
        # pas de panneau ni de chargement hors pages de recettes
        hits.clear(); pg.goto(base + ('/fr/metiers/' if lang == 'fr' else '/en/professions/')); pg.wait_for_load_state('networkidle')
        r['overview_has_panel'] = pg.locator('.wk-craft').count(); check(r['overview_has_panel'] == 0, f'{lang}: panneau hors page de recettes'); check(not any('crafting-data' in h or 'wk-crafting' in h for h in hits), f'{lang}: calculateur chargé hors page de recettes')
        r['errors'] = errs; res[lang] = r
        real = [e for e in errs if not e.startswith('Failed to load resource: the server responded with a status of 404')]  # 404 attendu : police Cinzel servie par /community en production, absente du simple serveur de fichiers
        if real: problems.append((lang, real[:3]))
        ctx.close()
    # page de plans avancés : pas de panneau
    ctx = b.new_context(viewport={'width': 412, 'height': 915}, is_mobile=True); pg = ctx.new_page(); hits.clear()
    pg.goto(base + '/fr/metiers/recettes-et-plans-avances/'); pg.wait_for_load_state('networkidle'); check(pg.locator('.wk-craft').count() == 0 and not any('crafting-data' in h for h in hits), 'plans avancés : panneau chargé'); ctx.close()
    b.close()
res['404'] = sorted({h for h in hits if h.startswith('404:')}); print(json.dumps(res, ensure_ascii=False, indent=1)); print('PROBLEMES', problems); sys.exit(1 if problems else 0)
