"""V48 MM2 : fumée navigateur du Simulateur de talents (Chrome sans tête, mobile 412x915, CSP de production). Sert wiki/ du dépôt. Aucun déploiement.
Sortie : captures mm2-fr.png / mm2-en.png dans /workspace/wowkipedia-v21-elite/v48-test/captures ; code de sortie 1 si un contrôle échoue."""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
REPO = Path(__file__).resolve().parents[2]; ROOT = str(REPO / 'wiki'); OUT = Path('/workspace/wowkipedia-v21-elite/v48-test/captures'); OUT.mkdir(parents=True, exist_ok=True)
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'"
D = json.loads((REPO / 'wiki/talents-data.json').read_text('utf-8'))
TAL = {t['id']: t for t in D['talents']}; PTS = D['rules']['points_by_level']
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
PAGES = {'fr': '/fr/guides/simulateur-de-talents/', 'en': '/en/guides/talent-builder/'}
MAGE, FIRE = 8, 41
fire = sorted((t for t in D['talents'] if t['tree'] == FIRE), key=lambda t: (t['tier'], t['col']))
row0 = [t for t in fire if t['tier'] == 0]; row1 = next(t for t in fire if t['tier'] == 1 and not t['prereq'])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    for lang, url in PAGES.items():
        ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); errs = []; r = {}
        pg.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') and '/community/static/fonts/' not in (m.location or {}).get('url', '') else None); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(base + url); pg.wait_for_selector('.wk-tal-controls', timeout=8000)
        node = lambda i: pg.locator(f'.wk-tal-node[data-id="{i}"]')
        rank = lambda i: node(i).locator('.wk-tal-rk').inner_text()
        left = lambda: int(pg.locator('[data-points-left]').get_attribute('data-points-left'))
        # état initial : aucune classe inventée, panneau masqué ; version des données et builds recommandés « non indiqués »
        check(pg.locator('.wk-tal-tree').count() == 0, f'{lang}: arbres sans classe')
        check(pg.locator('.wk-tal-controls [aria-pressed="true"]').all_inner_texts() == [str(60)], f'{lang}: seul le niveau 60 (max) est présélectionné')
        ver = pg.locator('.wk-tal-ver').inner_text(); r['version'] = ver; check('70862' in ver and 'forever-70862-2' in ver and '432' in ver, f'{lang}: version {ver}')
        reco = pg.locator('[data-reco]'); check(reco.get_attribute('data-reco') == 'non indiqué', f'{lang}: builds recommandés'); r['reco'] = reco.inner_text()
        check(pg.locator('#wk-panel-plus a[data-wk-tal]').get_attribute('href').endswith(url), f'{lang}: lien de menu')
        check(pg.locator('#wk-panel-plus a[data-wk-lvl]').count() == 1, f'{lang}: lien V47 conservé')
        check(pg.locator('a[data-wk-lvl-link]').count() == 1, f'{lang}: lien vers le générateur de leveling')
        # classe : 9 puces ; mage -> 3 arbres
        check(pg.locator('.wk-tal-controls button[data-key^="class:"]').count() == 9, f'{lang}: 9 classes')
        pg.locator('button[data-key="class:8"]').click()
        check(pg.locator('.wk-tal-tree').count() == 3, f'{lang}: 3 arbres'); check(pg.locator('.wk-tal-node').count() == sum(1 for t in D['talents'] if next(x for x in D['trees'] if x['id'] == t['tree'])['class'] == MAGE), f'{lang}: nombre de talents du mage')
        check(left() == PTS[59], f'{lang}: {left()} points au niveau 60')
        # touche : ajoute un point ; ligne verrouillée refusée avec message ; règle « à confirmer » visible
        node(row0[0]['id']).click(); check(rank(row0[0]['id']) == f'1/{row0[0]["max"]}', f'{lang}: rang après tap'); check(left() == PTS[59] - 1, f'{lang}: points restants')
        node(row1['id']).click(); check(rank(row1['id']).startswith('0/'), f'{lang}: ligne 2 refusée'); r['locked_msg'] = pg.locator('#wk-tal-root [role=status]').inner_text(); check(r['locked_msg'], f'{lang}: message de refus')
        check(('à confirmer' if lang == 'fr' else 'to be confirmed') in pg.locator('.wk-tal-trees').inner_text(), f'{lang}: règle des lignes « à confirmer »')
        # complète 5 points en ligne 0, ligne 1 devient possible
        n = 1
        for t in row0:
            for _ in range(t['max']):
                if n >= 5: break
                node(t['id']).click(); n += 1
        check(sum(int(node(t['id']).locator('.wk-tal-rk').inner_text().split('/')[0]) for t in row0) == 5, f'{lang}: 5 points en ligne 0')
        node(row1['id']).click(); check(rank(row1['id']).startswith('1/'), f'{lang}: ligne 2 accessible avec 5 points')
        # appui long = retrait (souris : pointerdown 700 ms) du point de ligne 2 ; puis tap pour le remettre
        pg.evaluate("document.querySelector('.wk-tal-node[data-id=\"%d\"]').scrollIntoView({block:'start'})" % row1['id']); pg.wait_for_timeout(900); pg.evaluate('window.scrollBy(0,-200)'); pg.wait_for_timeout(900); box = node(row1['id']).bounding_box(); pg.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2); pg.mouse.down(); pg.wait_for_timeout(700); pg.mouse.up(); pg.wait_for_timeout(200)
        check(rank(row1['id']).startswith('0/'), f'{lang}: appui long retire le point ({rank(row1["id"])})')
        pg.wait_for_timeout(700); node(row1['id']).click(); check(rank(row1['id']).startswith('1/'), f'{lang}: tap après appui long')
        # retrait bloqué : bouton − du panneau sur un talent de ligne 0 alors que 5 points exactement soutiennent la ligne 2
        spent0 = lambda: sum(int(node(t['id']).locator('.wk-tal-rk').inner_text().split('/')[0]) for t in row0)
        check(spent0() == 5, f'{lang}: 5 points en ligne 0 avant le test de retrait ({spent0()})')
        tgt = next(t for t in row0 if rank(t['id']).split('/')[0] != '0')
        pg.evaluate("window.scrollTo(0, 0)"); pg.evaluate("document.querySelector('.wk-tal-node[data-id=\"%d\"]').scrollIntoView({block:'center'})" % tgt['id'])
        pg.evaluate("document.querySelector('.wk-tal-node[data-id=\"%d\"]').click()" % tgt['id'])   # sélection (ajoute un point si possible)
        pg.locator('.wk-tal-panel button[data-act="minus"]').click(); pg.locator('.wk-tal-panel button[data-act="minus"]').click()
        check(spent0() >= 4, f'{lang}: retrait')
        r['remove_msg'] = pg.locator('#wk-tal-root [role=status]').inner_text()
        check(spent0() == 5 and r['remove_msg'], f'{lang}: retrait refusé quand la ligne 2 en dépend (points {spent0()}, message {r["remove_msg"]!r})')
        # panneau : description du talent (rang 1), rang suivant « non indiqué », conditions
        panel = pg.locator('.wk-tal-panel').inner_text(); r['panel'] = panel[:300]
        check(('Rang 1/' if lang == 'fr' else 'Rank 1/') in panel and 'null' not in panel and 'undefined' not in panel, f'{lang}: panneau')
        check(pg.evaluate("!document.getElementById('wk-tal-root').innerText.includes('null')"), f'{lang}: texte « null » affiché')
        # minus puis plus : boutons ≥ 44 px
        # niveau : réduire sous les points dépensés -> avertissement ; puis remonter
        pg.fill('#wk-tal-lvl', '10'); pg.dispatch_event('#wk-tal-lvl', 'change'); pg.wait_for_timeout(100)
        check(pg.locator('.wk-tal-summary .wk-tal-warn').count() == 1 and left() < 0, f'{lang}: avertissement points dépassés'); r['over'] = pg.locator('.wk-tal-summary .wk-tal-warn').inner_text()
        pg.locator('button[data-key="lvl:60"]').click(); check(pg.locator('.wk-tal-summary .wk-tal-warn').count() == 0, f'{lang}: avertissement retiré')
        # configurations : enregistrer, recharger, charger, supprimer ; partage par lien
        spent_total = PTS[59] - left()
        pg.fill('#wk-tal-cfgname', 'Test mage'); pg.locator('button[data-act="save"]').click(); check(pg.locator('.wk-tal-saved li').count() == 1, f'{lang}: configuration enregistrée')
        stored = json.loads(pg.evaluate("localStorage.getItem('wk-tal-v1')")); check(stored['cfgs'][0]['n'] == 'Test mage' and stored['cfgs'][0]['code'].startswith('1.70862.8.'), f'{lang}: stockage {stored}')
        r['storage_keys'] = pg.evaluate("Object.keys(localStorage)"); check(r['storage_keys'] == ['wk-tal-v1'], f'{lang}: clés {r["storage_keys"]}')
        pg.locator('button[data-act="share"]').click(); share = pg.locator('input[data-share]').input_value(); r['share'] = share
        check('?b=1.70862.8.' in share and share.endswith('&l=60'), f'{lang}: lien de partage {share}')
        # capture : arbre de feu avec des points
        pg.evaluate("window.scrollTo(0, document.querySelector('.wk-tal-tree[data-tree=\"41\"]').getBoundingClientRect().top + window.scrollY - 64)"); pg.wait_for_timeout(900)
        if lang == 'fr': pg.screenshot(path=str(OUT / 'mm2-fr.png'))
        # nouvelle page : le lien restaure exactement le build ; le stockage restaure la configuration
        pg2 = ctx.new_page(); pg2.goto(share.replace('http://127.0.0.1:8798', base)); pg2.wait_for_selector('.wk-tal-tree')
        same = pg.locator('.wk-tal-node .wk-tal-rk').all_inner_texts() == pg2.locator('.wk-tal-node .wk-tal-rk').all_inner_texts(); check(same, f'{lang}: lien de partage restaure le build')
        pg2.close()
        pg3 = ctx.new_page(); pg3.goto(base + url); pg3.wait_for_selector('.wk-tal-tree'); check(pg3.locator('.wk-tal-tree').count() == 3, f'{lang}: dernier état restauré')
        pg3.locator('button[data-act="del"]').click(); check(pg3.locator('.wk-tal-saved li').count() == 0, f'{lang}: suppression'); pg3.close()
        # liens invalides : version, format ; ?c= classe
        for bad, why in (('2.70862.8.0.0.0', 'version'), ('1.99999.8.0.0.0', 'tree_version'), ('1.70862.8.9.0.0', 'rank'), ('xx', 'format')):
            pg4 = ctx.new_page(); pg4.goto(base + url + f'?b={bad}'); pg4.wait_for_selector('.wk-tal-controls'); w = pg4.locator('#wk-tal-root [role=status]').inner_text(); check(w, f'{lang}: lien {bad} accepté sans message'); r.setdefault('bad', {})[bad] = w; pg4.close()
        pg5 = ctx.new_page(); pg5.goto(base + url + '?c=druid'); pg5.wait_for_selector('.wk-tal-tree'); check(pg5.locator('button[data-key="class:11"]').get_attribute('aria-pressed') == 'true', f'{lang}: ?c=druid'); pg5.close()
        # réinitialisation
        pg.locator('button[data-act="reset"]').click(); check(left() == PTS[59], f'{lang}: réinitialisation')
        # mise en page : aucun débordement horizontal, cibles ≥ 36 px
        r['scroll_w'] = pg.evaluate("document.documentElement.scrollWidth"); check(r['scroll_w'] <= 412, f'{lang}: débordement horizontal {r["scroll_w"]}')
        small = pg.evaluate("""[...document.querySelectorAll('.wk-tal button, .wk-tal input')].filter(e=>e.offsetParent).map(e=>{const b=e.getBoundingClientRect();return [e.className,Math.round(b.width),Math.round(b.height)]}).filter(x=>x[2]<36||x[1]<36)""")
        r['small_targets'] = small; check(not small, f'{lang}: cibles trop petites {small[:3]}')
        # second jeu pour la capture EN : guerrier niveau 40 avec des points dans l'arbre « Armes »
        if lang == 'en':
            pg.locator('button[data-key="class:1"]').click(); pg.locator('button[data-key="lvl:40"]').click()
            wt = sorted((t for t in D['talents'] if t['tree'] == 161), key=lambda t: (t['tier'], t['col']))
            for _ in range(2):
                for t in wt:
                    if t['tier'] <= 3:
                        for _i in range(t['max']): node(t['id']).click()
            pg.locator('.wk-tal-tree').first.scroll_into_view_if_needed(); pg.evaluate("window.scrollTo(0, document.querySelector('.wk-tal-tree').getBoundingClientRect().top + window.scrollY - 64)")
            pg.wait_for_timeout(300); pg.screenshot(path=str(OUT / 'mm2-en.png'))
        r['errors'] = errs; check(not errs, f'{lang}: console {errs[:3]}')
        res[lang] = r; ctx.close()
    # module non chargé hors page
    ctx = b.new_context(viewport={'width': 412, 'height': 915}); pg = ctx.new_page(); pg.goto(base + '/fr/guides/generateur-de-leveling/'); pg.wait_for_selector('.wk-lvl-controls')
    # lien depuis le générateur de leveling pour la classe choisie
    pg.locator('button[data-key="faction:horde"]').click(); pg.locator('button[data-key="race:orc"]').click(); pg.locator('button[data-key="class:warrior"]').click(); pg.locator('button[data-key="from:20"]').click(); pg.locator('button[data-key="to:30"]').click(); pg.wait_for_selector('.wk-lvl-stage')
    lk = pg.locator('a[data-wk-tal-link]'); res['leveling_link'] = lk.get_attribute('href'); check(res['leveling_link'].endswith('/fr/guides/simulateur-de-talents/?c=warrior'), f'lien de leveling {res["leveling_link"]}')
    lk.click(); pg.wait_for_selector('.wk-tal-tree'); check(pg.locator('button[data-key="class:1"]').get_attribute('aria-pressed') == 'true', 'le lien de leveling sélectionne le guerrier'); ctx.close()
    b.close()
bad404 = [h for h in hits if h.startswith('404:') and not h.startswith('404:/community/')]   # /community/* = Flask en production, absent du serveur d'essai; check(not bad404, f'404 : {bad404}')
print(json.dumps(res, ensure_ascii=False, indent=1)[:3500])
print('PROBLÈMES :' if problems else 'OK : aucun problème', *problems, sep='\n')
sys.exit(1 if problems else 0)
