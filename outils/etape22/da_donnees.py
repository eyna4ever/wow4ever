#!/usr/bin/env python3
"""Étape 22 (t565u) : extrait des pages publiées les listes réelles utilisées par la cloche et l'accueil.
Sortie : wiki/data/da-actualites-{fr,en}.json, wiki/data/da-guides-{fr,en}.json. Aucune donnée inventée."""
import html, json, re
from pathlib import Path
WIKI = Path(__file__).resolve().parents[2] / 'wiki'
txt = lambda f: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', f))).strip()
def absu(href, page_dir):
    p = (page_dir / href).resolve().relative_to(WIKI).as_posix()
    return '/' + p.replace('index.html', '')
def news(lang, rub):
    d = WIKI / lang / rub
    s = (d / 'index.html').read_text('utf-8')
    out = []
    for m in re.finditer(r'<article class="wk-ds-news">(.*?)</article>', s, re.S):
        a = m.group(1)
        t = re.search(r'<time datetime="([^"]+)">([^<]+)</time>', a)
        l = re.search(r'<a class="wk-ds-news-title" href="([^"]+)">(.*?)</a>', a, re.S)
        cat = re.search(r'<span class="wk-ds-cat[^"]*">(.*?)</span>', a)
        summ = re.search(r'<div class="wk-ds-news-content">.*?<p>(.*?)</p>', a, re.S)
        if not (t and l): continue
        out.append({'d': t.group(1), 'dl': t.group(2), 't': txt(l.group(2)), 'u': absu(l.group(1), d),
                    'c': txt(cat.group(1)) if cat else '', 's': txt(summ.group(1)) if summ else ''})
    return out
def guides(lang):
    d = WIKI / lang / 'guides'
    s = (d / 'index.html').read_text('utf-8')
    out, seen = [], set()
    lead = re.search(r'<h2 id="lead-title" class="v2-lead-title">(.*?)</h2><p>(.*?)</p>.*?<a class="v2-btn[^"]*" href="([^"]+)"', s, re.S)
    if lead:
        u = absu(lead.group(3), d); seen.add(u)
        out.append({'t': txt(lead.group(1)), 's': txt(lead.group(2)), 'u': u, 'd': ''})
    for m in re.finditer(r'<tr data-ency-item="[^"]*"><th scope="row"><a href="([^"]+)">(.*?)</a></th><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>', s, re.S):
        u = absu(m.group(1), d)
        if u in seen: continue
        seen.add(u)
        dt = re.search(r'datetime="([^"]+)"', m.group(5))
        out.append({'t': txt(m.group(2)), 'k': txt(m.group(3)), 's': txt(m.group(4)), 'u': u, 'd': dt.group(1) if dt else ''})
    return out
(WIKI / 'data').mkdir(exist_ok=True)
for lang, rub in (('fr', 'actualites'), ('en', 'news')):
    n = news(lang, rub); g = guides(lang)
    (WIKI / 'data' / f'da-actualites-{lang}.json').write_text(json.dumps(n, ensure_ascii=False, separators=(',', ':')), 'utf-8')
    (WIKI / 'data' / f'da-guides-{lang}.json').write_text(json.dumps(g, ensure_ascii=False, separators=(',', ':')), 'utf-8')
    print(lang, 'actualités', len(n), 'guides', len(g), n[0]['t'] if n else '-', '|', g[0]['t'] if g else '-')
