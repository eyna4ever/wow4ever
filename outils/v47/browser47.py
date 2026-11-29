"""V47 MM2 : fumée navigateur du Générateur de leveling (Chrome sans tête, mobile 412x915, CSP de production). Sert wiki/ du dépôt. Aucun déploiement.
Sortie : captures mm2-fr.png / mm2-en.png dans /workspace/wowkipedia-v21-elite/v47-test/captures ; code de sortie 1 si un contrôle échoue."""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
REPO = Path(__file__).resolve().parents[2]; ROOT = str(REPO / 'wiki'); OUT = Path('/workspace/wowkipedia-v21-elite/v47-test/captures'); OUT.mkdir(parents=True, exist_ok=True)
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'"
D = json.loads((REPO / 'wiki/leveling-data.json').read_text('utf-8'))
hits = []
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self): self.send_header('Content-Security-Policy', CSP); super().end_headers()
    def log_message(self, fmt, *a):
        hits.append(self.path)
        if len(a) > 1 and str(a[1]) == '404': hits.append('404:' + self.path)
    def guess_type(self, p): return 'text/javascript' if p.endswith('.mjs') else super().guess_type(p)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8797), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:8797'; res = {}; problems = []
def check(cond, msg):
    if not cond: problems.append(msg)
PAGES = {'fr': '/fr/guides/generateur-de-leveling/', 'en': '/en/guides/leveling-builder/'}
orc = next(r for r in D['races'] if r['id'] == 'orc')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    for lang, url in PAGES.items():
        ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); errs = []; r = {}
        pg.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(base + url); pg.wait_for_selector('.wk-lvl-controls', timeout=8000)
        key = lambda k: pg.locator(f'.wk-lvl-controls button[data-key="{k}"]')
        # état initial : aucune valeur par défaut inventée ; le guide explique ce qui manque
        r['initial_pressed'] = pg.locator('.wk-lvl-controls [aria-pressed="true"]').all_inner_texts()
        r['wait_items'] = pg.locator('.wk-lvl-wait li').count(); check(r['wait_items'] == 5, f'{lang}: 5 éléments manquants attendus, {r["wait_items"]}')
        check(pg.locator('.wk-lvl-stage').count() == 0, f'{lang}: guide sans profil')
        # menu « Plus » : lien minimal
        r['nav_link'] = pg.locator('#wk-panel-plus a[data-wk-lvl]').get_attribute('href'); check(r['nav_link'] and r['nav_link'].endswith(url), f'{lang}: lien de menu {r["nav_link"]}')
        # faction -> race -> classe -> voie
        key('faction:horde').click()
        races = [x.get_attribute('data-key') for x in pg.locator('.wk-lvl-controls button[data-key^="race:"]').all()]
        r['horde_races'] = len(races); check(races and all(D['races'][[x['id'] for x in D['races']].index(k.split(':')[1])]['faction'] == 'horde' for k in races), f'{lang}: races hors Horde')
        key('race:orc').click()
        classes = sorted(x.get_attribute('data-key').split(':')[1] for x in pg.locator('.wk-lvl-controls button[data-key^="class:"]').all())
        check(classes == sorted(orc['classes']), f'{lang}: classes de l’orc {classes}')
        check(pg.locator('.wk-lvl-controls button[data-key="faction:horde"]').get_attribute('aria-pressed') == 'true', f'{lang}: faction perdue')
        key('class:warrior').click()
        specs = pg.locator('.wk-lvl-controls button[data-key^="spec:"]').count(); check(specs == 4, f'{lang}: 3 voies + « aucune » attendues, {specs}')
        wspec = next(c for c in D['classes'] if c['id'] == 'warrior')['specs'][0]['id']; key(f'spec:{wspec}').click()
        # niveaux : « à » désactivés tant que le niveau actuel n'est pas choisi puis ≤ niveau actuel
        key('from:20').click(); r['to_disabled'] = pg.locator('.wk-lvl-controls button[data-key^="to:"]:disabled').all_inner_texts(); check(r['to_disabled'] == ['10', '20'], f'{lang}: cibles désactivées {r["to_disabled"]}')
        key('to:40').click()
        # métiers (client V46) + groupe
        key('prof:alchemy').click(); key('prof:mining').click(); key('mode:group').click(); pg.wait_for_selector('.wk-lvl-stage')
        r['sumline'] = pg.locator('.wk-lvl-sumline').first.inner_text(); r['stages'] = pg.locator('.wk-lvl-stage').count()
        check(r['stages'] >= 1, f'{lang}: aucune étape'); check('20' in r['sumline'] and '40' in r['sumline'], f'{lang}: résumé {r["sumline"]}')
        r['remark'] = pg.locator('.wk-lvl-remark').all_inner_texts(); check(len(r['remark']) == 1, f'{lang}: remarque « zone de départ non indiquée »')
        r['dungeons'] = pg.locator('.wk-lvl-dungeon').count(); check(r['dungeons'] >= 1, f'{lang}: donjons de groupe attendus')
        r['profs'] = pg.locator('.wk-lvl-prof').count(); check(r['profs'] == 2, f'{lang}: 2 métiers attendus')
        hrefs = pg.locator('a.wk-lvl-link').evaluate_all('e=>e.map(a=>a.href)'); check(len(hrefs) == 4 and sum(h.endswith('#calculateur') for h in hrefs) == 2, f'{lang}: liens métiers {hrefs}')
        for h in hrefs:
            code = ctx.request.get(h.split('#')[0]).status; check(code == 200, f'{lang}: {h} -> {code}')
        gaps = pg.locator('[data-gap]').evaluate_all('e=>e.map(a=>a.dataset.gap)'); r['gaps'] = gaps
        check(sorted(gaps) == sorted(['gear', 'craftables', 'consumables', 'components', 'parallel', 'spec']), f'{lang}: lacunes {gaps}')
        check(pg.locator('.wk-lvl-wait').count() == 0, f'{lang}: message d’attente encore affiché')
        # quêtes : rendu paresseux dans <details>, case à cocher, progression
        r['rendered_before'] = pg.locator('.wk-lvl-quest').count(); check(r['rendered_before'] == 0, f'{lang}: quêtes rendues avant ouverture')
        pg.locator('.wk-lvl-details summary').first.click(); pg.wait_for_selector('.wk-lvl-quest')
        r['quests_first'] = pg.locator('.wk-lvl-quest').count(); check(0 < r['quests_first'] <= 40, f'{lang}: {r["quests_first"]} quêtes rendues')
        before = pg.locator('.wk-lvl-total').inner_text()
        qbox = pg.locator('.wk-lvl-quest input[type=checkbox]').first; qid = qbox.get_attribute('data-q'); qbox.check(); pg.wait_for_timeout(100)
        after = pg.locator('.wk-lvl-total').inner_text(); r['progress'] = [before, after]; check(before != after, f'{lang}: progression inchangée')
        pg.locator('.wk-lvl-stagecheck input').first.check()
        stored = json.loads(pg.evaluate("localStorage.getItem('wk-lvl-v1')")); check(int(qid) in stored['done']['q'] and stored['p']['class'] == 'warrior', f'{lang}: stockage {stored["p"]}')
        r['storage_keys'] = pg.evaluate("Object.keys(localStorage)"); check(r['storage_keys'] == ['wk-lvl-v1'], f'{lang}: clés {r["storage_keys"]}')
        # captures (état avec étape ouverte)
        pg.evaluate("window.scrollTo(0, document.querySelector('#wk-lvl-route').getBoundingClientRect().top + window.scrollY - 70)"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / f'mm2-{lang}.png'))
        pg.evaluate("document.querySelector('#generateur').scrollIntoView()"); pg.wait_for_timeout(200); pg.screenshot(path=str(OUT / f'mm2-{lang}-choix.png'))
        # persistance après rechargement
        pg.reload(); pg.wait_for_selector('.wk-lvl-stage', timeout=8000)
        check(pg.locator('.wk-lvl-controls button[data-key="class:warrior"]').get_attribute('aria-pressed') == 'true', f'{lang}: profil non restauré')
        check(pg.locator('.wk-lvl-stagecheck input').first.is_checked(), f'{lang}: étape non restaurée')
        pg.locator('.wk-lvl-details summary').first.click(); pg.wait_for_selector('.wk-lvl-quest'); check(pg.locator(f'input[data-q="{qid}"]').is_checked(), f'{lang}: quête non restaurée')
        r['restored_total'] = pg.locator('.wk-lvl-total').inner_text()
        # niveau précis par saisie
        pg.locator('#wk-lvl-to').fill('30'); pg.locator('#wk-lvl-to').dispatch_event('change'); pg.wait_for_timeout(150)
        check(pg.locator('.wk-lvl-sumline').first.inner_text().count('30') >= 1, f'{lang}: saisie de niveau')
        # solo : donjons masqués
        pg.locator('.wk-lvl-controls button[data-key="mode:solo"]').click(); check(pg.locator('.wk-lvl-dungeon').count() == 0, f'{lang}: donjons en solo')
        # tailles tactiles + débordement
        r['min_target_px'] = pg.evaluate("Math.min(...[...document.querySelectorAll('.wk-lvl button,.wk-lvl input:not([type=checkbox]),.wk-lvl a.wk-lvl-link,.wk-lvl summary,.wk-lvl label.wk-lvl-check')].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect().height))")
        check(r['min_target_px'] >= 36, f'{lang}: cible tactile {r["min_target_px"]}px')
        r['overflow_x'] = pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"); check(not r['overflow_x'], f'{lang}: débordement horizontal')
        r['panel_overflow'] = pg.evaluate("(()=>{const p=document.querySelector('.wk-lvl').getBoundingClientRect();return [...document.querySelectorAll('.wk-lvl *')].filter(e=>e.offsetParent&&e.getBoundingClientRect().right>p.right+1).length})()"); check(r['panel_overflow'] == 0, f'{lang}: éléments hors du panneau')
        # réinitialisation
        pg.locator('.wk-lvl-controls button[data-key="reset:profile"]').click(); check(pg.locator('.wk-lvl-wait').count() == 1 and not pg.locator('.wk-lvl-controls [aria-pressed="true"]:not([data-key^="orient"]):not([data-key^="mode"])').count(), f'{lang}: réinitialisation')
        # stockage corrompu : aucune erreur, profil vide
        pg.evaluate("localStorage.setItem('wk-lvl-v1','{\"v\":1,\"p\":{\"faction\":\"x\",\"race\":\"zzz\",\"from\":99,\"to\":\"a\",\"professions\":[\"nope\"]},\"done\":{\"q\":\"bad\"}}')"); pg.reload(); pg.wait_for_selector('.wk-lvl-controls'); check(pg.locator('.wk-lvl-wait').count() == 1, f'{lang}: stockage corrompu')
        # autres pages : pas de module de leveling, mais le lien de menu est là
        hits.clear(); pg.goto(base + ('/fr/guides/' if lang == 'fr' else '/en/guides/')); pg.wait_for_load_state('networkidle')
        check(not any('wk-leveling' in h or 'leveling-data' in h for h in hits), f'{lang}: module chargé hors page'); check(pg.locator('#wk-panel-plus a[data-wk-lvl]').count() == 1, f'{lang}: lien de menu absent')
        real = [e for e in errs if not e.startswith('Failed to load resource: the server responded with a status of 404')]  # 404 attendu : police servie par /community en production
        if real: problems.append((lang, real[:3]))
        r['errors'] = errs; res[lang] = r; ctx.close()
    b.close()
print(json.dumps(res, ensure_ascii=False, indent=1)); print('PROBLÈMES:', problems or 'aucun'); sys.exit(1 if problems else 0)
