#!/usr/bin/env python3
"""Étape 22 : une seule feuille wk-site.css?v=491e37 par page ; les chargeurs JS de CSS s'effacent devant elle.
Idempotent. Les anciennes feuilles restent dans le dépôt (retour arrière : git revert)."""
import re
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; W = REPO / 'wiki'
TOK = '491e37'
OLD = r'(?:v2|theme-wow|wk-design|wk-loot|wk-map|wk-ency|wk-tools|wk-dashboard|wk-news|wk-atlas|wk-armory|wk-theme-global|wk-fiche|wk-nav-v13|wk-search-positions|wk-zone-bestiaire|wk-crafting|wk-talents|wk-leveling)'
LINK = re.compile(r'<link rel="stylesheet" href="((?:\.\./|\./)*)' + OLD + r'\.css(?:\?v=[^"]*)?">\n?')
GUARD = "document.querySelector('link[href*=\"wk-site.css\"]')"
def sub1(text, old, new, path):
    if new in text: return text
    assert old in text, (path, old)
    return text.replace(old, new)
def pages():
    n = 0
    for p in W.rglob('*.html'):
        t = p.read_text('utf-8'); o = t
        links = list(LINK.finditer(t))
        if links and 'wk-site.css' not in t:
            pre = links[0].group(1)
            first = links[0].start()
            t = LINK.sub('', t)
            t = t[:first] + f'<link rel="stylesheet" href="{pre}wk-site.css?v={TOK}">' + ('\n' if o[links[0].end()-1] == '\n' else '') + t[first:]
        t = re.sub(r'wk-header\.js\?v=491e36', f'wk-header.js?v={TOK}', t)
        t = re.sub(r'wk-map\.js\?v=491e\w+', f'wk-map.js?v={TOK}', t)
        t = re.sub(r'wk-elite-shell\.js\?v=491e\w+', f'wk-elite-shell.js?v={TOK}', t)
        if t != o: p.write_text(t, 'utf-8'); n += 1
    return n
def base():
    p = REPO / 'community/templates/base.html'; t = p.read_text('utf-8')
    if 'wk-site.css' not in t:
        t = re.sub(r'<link rel="stylesheet" href="/v2\.css[^"]*">\n(?:<link rel="stylesheet" href="[^"]+\.css[^"]*">\n)+',
                   f'<link rel="stylesheet" href="/wk-site.css?v={TOK}">\n', t, count=1)
    t = t.replace('wk-header.js?v=491e36', f'wk-header.js?v={TOK}')
    p.write_text(t, 'utf-8')
    a = REPO / 'community/app.py'; s = a.read_text('utf-8')
    s = sub1(s, "'theme-wow.css','wk-design.css',", "'theme-wow.css','wk-design.css','wk-site.css',", a)
    a.write_text(s, 'utf-8')
def js():
    f = W / 'wk-header.js'; t = f.read_text('utf-8')
    t = sub1(t, '  if (document.getElementById("wk-ency-css") || document.querySelector(\'link[href*="wk-ency.css"]\')) return;',
             '  if (document.getElementById("wk-ency-css") || document.querySelector(\'link[href*="wk-ency.css"]\') || ' + GUARD + ') return;  /* étape 22 : feuille unique */', f)
    t = sub1(t, '  if (!need) return;\n  const link = document.createElement("link");\n  link.id = "wk-fiche-css";',
             '  if (!need) return;\n  if (' + GUARD + ') { document.body.classList.add("wk-css-fiche"); return; }  /* étape 22 : feuille unique, portée fiche */\n  const link = document.createElement("link");\n  link.id = "wk-fiche-css";', f)
    t = sub1(t, "    if (document.querySelector('link[href*=\"wk-search-positions.css\"]')) return;",
             "    if (document.querySelector('link[href*=\"wk-search-positions.css\"]') || " + GUARD + ") return;  /* étape 22 */", f)
    for mod in ['wk-crafting.mjs?v=46mm3', 'wk-leveling.mjs?v=48mm2', 'wk-talents.mjs?v=48mm3', 'wk-nav-v13.js?v=491e35', 'wk-zone-bestiaire.js?v=491e30', 'wk-atlas.mjs?v=491e35']:
        t = t.replace(mod, mod.split('?')[0] + '?v=' + TOK)
    f.write_text(t, 'utf-8')
    f = W / 'wk-nav-v13.js'; t = f.read_text('utf-8')
    t = sub1(t, "  if (document.querySelector('link[href*=\"wk-nav-v13.css\"]')) return;",
             "  if (document.querySelector('link[href*=\"wk-nav-v13.css\"]') || " + GUARD + ") return;  /* étape 22 */", f)
    f.write_text(t, 'utf-8')
    f = W / 'wk-zone-bestiaire.js'; t = f.read_text('utf-8')
    t = sub1(t, "  if (!document.querySelector(`link[href=\"${href}\"]`) && !document.querySelector('link[href*=\"wk-zone-bestiaire.css\"]')) {",
             "  if (!document.querySelector(`link[href=\"${href}\"]`) && !document.querySelector('link[href*=\"wk-zone-bestiaire.css\"]') && !" + GUARD + ") {  /* étape 22 */", f)
    f.write_text(t, 'utf-8')
    f = W / 'wk-map.js'; t = f.read_text('utf-8')
    t = sub1(t, "  if (document.querySelector('link[href*=\"wk-tools.css\"]')) return;",
             "  if (" + GUARD + ") { if (document.body) document.body.classList.add('wk-css-tools'); return; }  /* étape 22 : feuille unique, portée outils */\n  if (document.querySelector('link[href*=\"wk-tools.css\"]')) return;", f)
    f.write_text(t, 'utf-8')
    f = W / 'wk-atlas.mjs'; t = f.read_text('utf-8')
    t = t.replace("import { el } from './wk-map.js?v=491e21';", f"import {{ el }} from './wk-map.js?v={TOK}';"); f.write_text(t, 'utf-8')
    f = W / 'wk-elite-shell.js'; t = f.read_text('utf-8')
    t = sub1(t, "  if (!document.querySelector('link[href*=\"wk-theme-global.css\"]')) {",
             "  if (!document.querySelector('link[href*=\"wk-theme-global.css\"]') && !" + GUARD + ") {  /* étape 22 */", f)
    f.write_text(t, 'utf-8')
    for name, lines in [('wk-leveling.mjs', ['wk-leveling.css?v=491e32', 'wk-tools.css?v=491e21']), ('wk-talents.mjs', ['wk-talents.css?v=491e32', 'wk-tools.css?v=491e21'])]:
        f = W / name; t = f.read_text('utf-8')
        for css in lines:
            old = f"  document.head.append(h('link', {{rel: 'stylesheet', href: new URL('{css}', import.meta.url).href}}));"
            new = (f"  if ({GUARD}) document.body.classList.add('wk-css-tools'); else document.head.append(h('link', {{rel: 'stylesheet', href: new URL('{css}', import.meta.url).href}}));  /* étape 22 */"
                   if 'wk-tools' in css else f"  if (!{GUARD}) document.head.append(h('link', {{rel: 'stylesheet', href: new URL('{css}', import.meta.url).href}}));  /* étape 22 */")
            t = sub1(t, old, new, f)
        f.write_text(t, 'utf-8')
    f = W / 'wk-crafting.mjs'; t = f.read_text('utf-8')
    t = sub1(t, "  const css = h('link', {rel: 'stylesheet', href: new URL('wk-crafting.css?v=491e32', import.meta.url).href}); document.head.append(css);",
             "  const css = h('link', {rel: 'stylesheet', href: new URL('wk-crafting.css?v=491e32', import.meta.url).href}); if (!" + GUARD + ") document.head.append(css);  /* étape 22 */", f)
    t = sub1(t, "  document.head.append(h('link', {rel: 'stylesheet', href: new URL('wk-tools.css?v=491e21', import.meta.url).href}));",
             "  if (" + GUARD + ") document.body.classList.add('wk-css-tools'); else document.head.append(h('link', {rel: 'stylesheet', href: new URL('wk-tools.css?v=491e21', import.meta.url).href}));  /* étape 22 */", f)
    f.write_text(t, 'utf-8')
MARKERS = {  # pages qui chargeaient une feuille propre : classe de portée sur <body>
    'wk-css-news': ['en/news/index.html', 'fr/actualites/index.html'],
    'wk-css-armory': ['en/guides/armory/index.html', 'fr/guides/armurerie/index.html'],
    'wk-css-atlas': ['en/guides/world-atlas/index.html', 'fr/guides/atlas-mondial/index.html'],
    'wk-css-tools': ['fr/guides/atlas-mondial/index.html', 'fr/guides/simulateur-de-talents/index.html', 'fr/guides/generateur-de-leveling/index.html',
                     'en/guides/talent-builder/index.html', 'en/guides/world-atlas/index.html', 'en/guides/leveling-builder/index.html'],
}
def markers():
    for cls, files in MARKERS.items():
        for f in files:
            p = W / f; t = p.read_text('utf-8')
            m = re.search(r'<body class="([^"]*)"', t)
            if cls not in m.group(1).split():
                t = t[:m.start(1)] + m.group(1) + ' ' + cls + t[m.end(1):]
                p.write_text(t, 'utf-8')
if __name__ == '__main__':
    js(); base(); print('pages modifiées', pages()); markers()
