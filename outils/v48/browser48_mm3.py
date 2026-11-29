"""V48 MM3 : fumée navigateur du comparateur et de la césure des noms (Chrome sans tête, mobile 412x915, CSP de production).
Sert wiki/ du dépôt. Aucun déploiement. Sortie : captures mm3-fr-tree.png / mm3-fr-cmp.png dans /workspace/wowkipedia-v21-elite/v48-test/captures."""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
REPO = Path(__file__).resolve().parents[2]; ROOT = str(REPO / 'wiki'); OUT = Path('/workspace/wowkipedia-v21-elite/v48-test/captures'); OUT.mkdir(parents=True, exist_ok=True)
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'"
D = json.loads((REPO / 'wiki/talents-data.json').read_text('utf-8'))
hits, problems = [], []
def check(cond, msg):
    if not cond: problems.append(msg)
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self): self.send_header('Content-Security-Policy', CSP); super().end_headers()
    def log_message(self, fmt, *a):
        hits.append(self.path)
        if len(a) > 1 and str(a[1]) == '404': hits.append('404:' + self.path)
    def guess_type(self, p): return 'text/javascript' if p.endswith('.mjs') else super().guess_type(p)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8799), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:8799'
URL = '/fr/guides/simulateur-de-talents/'
FIRE, FROST, MAGE = 41, 61, 8
fire = sorted((t for t in D['talents'] if t['tree'] == FIRE), key=lambda t: (t['tier'], t['col']))
frost = sorted((t for t in D['talents'] if t['tree'] == FROST), key=lambda t: (t['tier'], t['col']))
row0 = [t for t in fire if t['tier'] == 0]
EMP = next(t for t in fire if t['name'] and t['name']['fr'] == 'Empressement')

def fill(pg, talents, budget):
    node = lambda i: pg.locator(f'.wk-tal-node[data-id="{i}"]')
    n = 0
    for t in talents:
        if t['tier'] > 4: continue
        for _ in range(t['max']):
            if n >= budget: return
            node(t['id']).click(); n += 1

SPLIT_JS = """() => {
  const bad = [];
  for (const el of document.querySelectorAll('.wk-tal-nm')) {
    const node = el.firstChild; if (!node || node.nodeType !== 3) continue;
    const text = node.data, range = document.createRange();
    const pos = [];
    for (let i = 0; i < text.length; i++) {
      range.setStart(node, i); range.setEnd(node, i + 1);
      const r = range.getClientRects()[0];
      pos.push({ ch: text[i], top: r && (r.width || r.height) ? r.top : null });
    }
    for (let i = 0; i < pos.length - 1; i++) {
      const a = pos[i], b = pos[i + 1];
      if (a.top == null || b.top == null) continue;
      if (Math.abs(a.top - b.top) < 2) continue;
      if (/\\s/.test(a.ch) || /\\s/.test(b.ch) || a.ch === '-' || a.ch === '\\u00ad' || a.ch === '‐') continue;
      bad.push({name: text, at: a.ch + '|' + b.ch});
    }
  }
  return bad;
}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    ctx = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') and '/community/static/fonts/' not in str(getattr(m, 'location', '') or '') else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base + URL); pg.wait_for_selector('.wk-tal-controls', timeout=8000)
    check(pg.locator('#wk-tal-cmp-t').count() == 1, 'section comparateur absente')
    pg.locator('button[data-key="class:8"]').click(); pg.wait_for_selector('.wk-tal-tree')
    # langue des tuiles
    langs = pg.locator('.wk-tal-nm').evaluate_all("e=>[...new Set(e.map(x=>x.getAttribute('lang')))]")
    check(langs == ['fr'], f'lang des noms {langs}')
    check(pg.locator('#wk-tal-root').get_attribute('lang') == 'fr', 'lang de la racine')
    # points dans l'arbre du Feu, Empressement au max
    fill(pg, fire, 20)
    rk = pg.locator(f'.wk-tal-node[data-id="{EMP["id"]}"] .wk-tal-rk').inner_text()
    check(rk == f'{EMP["max"]}/{EMP["max"]}', f'Empressement {rk}')
    splits = pg.evaluate(SPLIT_JS)
    check(not splits, f'césure au milieu d’un mot : {splits[:5]}')
    # capture de l'arbre (Empressement visible, panneau réduit en haut de l'arbre)
    pg.locator(f'.wk-tal-node[data-id="{EMP["id"]}"]').click()
    pg.evaluate("document.querySelector('.wk-tal-tree[data-tree=\"41\"]').scrollIntoView({block:'start'})")
    pg.wait_for_timeout(400)
    pg.evaluate('window.scrollBy(0, -80)')
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(OUT / 'mm3-fr-tree.png'))
    # enregistrer le build Feu, puis un build Givre
    pg.fill('#wk-tal-cfgname', 'Feu'); pg.locator('button[data-act="save"]').click()
    check(pg.locator('.wk-tal-saved li').count() == 1, 'config Feu')
    pg.locator('button[data-act="reset"]').click()
    fill(pg, frost, 20)
    pg.fill('#wk-tal-cfgname', 'Givre'); pg.locator('button[data-act="save"]').click()
    check(pg.locator('.wk-tal-saved li').count() == 2, 'config Givre')
    # comparateur : Feu (cfg 0) vs Givre (cfg 1)
    pg.locator('button[data-key="a:cfg:0"]').click(); pg.locator('button[data-key="b:cfg:1"]').click()
    pg.locator('button[data-act="compare"]').click(); pg.wait_for_selector('[data-cmp-out] .wk-tal-cmptrees')
    trees = pg.locator('.wk-tal-cmptrees li').evaluate_all("e=>e.map(li=>({id:li.dataset.tree,t:li.innerText}))")
    check(len(trees) == 3, f'3 arbres attendus, {trees}')
    by = {x['id']: x['t'] for x in trees}
    check('41' in by and '61' in by, f'arbres Feu/Givre {by}')
    # Feu doit avoir plus de points en A, Givre plus en B
    check('→' in by['41'] and '→' in by['61'], f'points par arbre {by}')
    diffs = pg.locator('.wk-tal-cmpdiff li').count()
    check(diffs > 0, 'aucune différence par talent')
    check(pg.locator('[data-cmp-same]').count() == 0, 'à tort identiques')
    text=pg.locator('.wk-tal-cmp-out').inner_text(); check('Feu' in text and 'Givre' in text and 'Arcanes' in text, f'libellés d’arbres {text[:200]!r}')
    # cible et empilement
    sides = pg.locator('.wk-tal-cmp-sides').evaluate("e=>{const s=getComputedStyle(e);return {dir:s.flexDirection,w:e.getBoundingClientRect().width}}")
    check(sides['dir'] == 'column', f'empilement {sides}')
    small = pg.evaluate("""[...document.querySelectorAll('#wk-tal-cmp-t, .wk-tal-cmp-side button, .wk-tal-cmp-url, button[data-act=compare]')].filter(e=>e.offsetParent||e.tagName==='INPUT').map(e=>{const b=e.getBoundingClientRect();return [e.className||e.id,Math.round(b.width),Math.round(b.height)]}).filter(x=>x[2]<36||(x[0].includes('btn')||x[0].includes('dfilter')||x[0].includes('url')||x[0]==='')&&x[1]<36&&x[2]<36)""")
    # plus strict : boutons et champs du comparateur
    small = pg.evaluate("""[...document.querySelectorAll('.wk-tal-card .wk-tal-cmp-sides button, .wk-tal-cmp-url, button[data-act=compare]')].filter(e=>e.offsetParent||e.tagName==='INPUT').map(e=>{const b=e.getBoundingClientRect();return {c:e.className,w:Math.round(b.width),h:Math.round(b.height)}}).filter(x=>x.h<36||x.w<36)""")
    check(not small, f'cibles trop petites {small[:4]}')
    # capture du comparateur : l’en-tête des résultats et les diffs restent visibles
    pg.evaluate("document.querySelector('.wk-tal-cmp-head').scrollIntoView({block:'start'})")
    pg.wait_for_timeout(300)
    pg.evaluate('window.scrollBy(0, -140)')
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(OUT / 'mm3-fr-cmp.png'))
    # identiques : Feu vs Feu
    pg.locator('button[data-key="a:cfg:0"]').click(); pg.locator('button[data-key="b:cfg:0"]').click()
    pg.locator('button[data-act="compare"]').click(); pg.wait_for_selector('[data-cmp-same]')
    check(pg.locator('[data-cmp-same]').count() == 1, 'Feu vs Feu devrait être identique')
    check(pg.locator('.wk-tal-cmpdiff li').count() == 0, 'diff à tort pour deux fois Feu')
    # lien de partage en B
    code = json.loads(pg.evaluate("localStorage.getItem('wk-tal-v1')"))['cfgs'][1]['code']  # Givre
    pg.locator('button[data-key="a:cfg:0"]').click()
    pg.fill('#wk-tal-cmp-url-b', base + URL + '?b=' + code + '&l=60')
    pg.locator('button[data-act="compare"]').click(); pg.wait_for_selector('.wk-tal-cmpdiff')
    check(pg.locator('.wk-tal-cmpdiff li').count() > 0, 'lien collé : pas de diff')
    # lien invalide
    pg.fill('#wk-tal-cmp-url-a', '1.99999.8.0.0.0'); pg.locator('button[data-act="compare"]').click()
    err = pg.locator('[data-cmp-err]').inner_text(); check(err, f'lien invalide sans message ({err!r})')
    # classes différentes : guerrier actuel vs Feu
    pg.locator('button[data-key="class:1"]').click(); pg.wait_for_selector('.wk-tal-tree')
    pg.fill('#wk-tal-cmp-url-a', ''); pg.fill('#wk-tal-cmp-url-b', '')
    pg.locator('button[data-key="a:current"]').click(); pg.locator('button[data-key="b:cfg:0"]').click()
    pg.locator('button[data-act="compare"]').click(); pg.wait_for_selector('[data-cmp-err]')
    check('classe' in pg.locator('[data-cmp-err]').inner_text().lower(), f'classes différentes : {pg.locator("[data-cmp-err]").inner_text()}')
    # mise en page globale
    sw = pg.evaluate('document.documentElement.scrollWidth'); check(sw <= 412, f'débordement horizontal {sw}')
    check(not [e for e in errs if '404' not in e or '/community/' not in e] or all('/community/' in e or 'cinzel' in e.lower() for e in errs) or not errs, f'console {errs[:4]}')
    # module EN : langue en
    pg2 = ctx.new_page(); pg2.goto(base + '/en/guides/talent-builder/'); pg2.wait_for_selector('.wk-tal-controls')
    pg2.locator('button[data-key="class:8"]').click(); pg2.wait_for_selector('.wk-tal-tree')
    check(pg2.locator('.wk-tal-nm').first.get_attribute('lang') == 'en', 'lang EN')
    splits_en = pg2.evaluate(SPLIT_JS); check(not splits_en, f'césure EN : {splits_en[:5]}')
    pg2.close(); ctx.close(); b.close()

bad404 = [h for h in hits if h.startswith('404:') and not h.startswith('404:/community/')]
check(not bad404, f'404 : {bad404}')
print('OK : aucun problème' if not problems else 'PROBLÈMES :\n' + '\n'.join(problems))
sys.exit(1 if problems else 0)
