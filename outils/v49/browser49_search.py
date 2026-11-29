"""V49 : fumée 412x915, CSP de production — recherche « Gamon ». Capture search-gamon.png."""
import functools, http.server, sys, threading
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

srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8849), functools.partial(H, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:8849'

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-gpu', '--no-sandbox'])
        ctx = browser.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
        # ignore 404 for optional fonts like previous smokes
        pg = ctx.new_page()
        pg.goto(base + '/fr/', wait_until='networkidle', timeout=15000)
        opener = pg.locator('[data-wk-search-open]')
        check(opener.count() >= 1, 'pas de bouton recherche')
        opener.first.click()
        pg.wait_for_selector('#wk-search-input', timeout=5000)
        pg.locator('#wk-search-input').fill('Gamon')
        pg.wait_for_function(
            "() => [...document.querySelectorAll('.wk-cresults a.wk-result,[data-wk-id]')].some(a => (a.dataset.wkId==='npc:6466') || /Gamon/.test(a.innerText))",
            timeout=8000,
        )
        # result visible
        result = pg.locator('.wk-cresults a.wk-result, a[data-wk-id="npc:6466"]')
        check(result.count() >= 1, 'aucun résultat Gamon')
        text = result.first.inner_text()
        check('Gamon' in text, f'titre absent: {text!r}')
        check('PNJ' in text or 'NPC' in text, f'type absent: {text!r}')
        check('Orgrimmar' in text, f'zone absente: {text!r}')
        href = result.first.get_attribute('href') or ''
        check('atlas-mondial' in href and 'orgrimmar' in href and 'Gamon' in href, f'lien atlas {href}')
        check('à confirmer' in text, f'statut estimé absent: {text!r}')
        # no 404 on catalog
        bad = [h for h in hits if h.startswith('404:') and 'search' in h]
        check(not bad, f'404 catalogue {bad}')
        OUT.joinpath('search-gamon.png').parent.mkdir(parents=True, exist_ok=True)
        pg.screenshot(path=str(OUT / 'search-gamon.png'), full_page=False)
        browser.close()
    srv.shutdown()
    if problems:
        print('FAIL', *problems, sep='\n- ')
        sys.exit(1)
    print('OK 412px Gamon', text.replace('\n', ' / '), 'href=', href)
    print('capture', OUT / 'search-gamon.png')

if __name__ == '__main__':
    main()
