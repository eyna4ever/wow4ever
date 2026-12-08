#!/usr/bin/env python3
"""Étape 22 : fusionne les feuilles du site en une seule wiki/wk-site.css.

Méthode prudente (le rendu doit rester identique) :
- concaténation dans l'ordre de cascade observé en production (le navigateur appliquait déjà cet ordre) ;
- feuilles du forum limitées au forum par :where(body.community) (spécificité inchangée) ;
- suppression des sélecteurs morts : classe ou id absent de tout HTML/JS/gabarit du dépôt ;
- suppression des déclarations écrasées par une déclaration identique (même sélecteur, même @media) plus loin ;
- variables :root définies une seule fois remontées dans la section 0.
Les anciennes feuilles restent dans le dépôt jusqu'à validation.
"""
import json, re, sys
from pathlib import Path
from collections import defaultdict
sys.path.insert(0, str(Path(__file__).parent))
import tinycss2
from cssmodel import parse_rules

REPO = Path(__file__).resolve().parents[2]
WIKI = REPO / 'wiki'
SOURCES = [  # (fichier, portée, titre de section)
    ('wiki/v2.css', None, 'Socle v2 : reset, mise en page, en-tête historique'),
    ('wiki/theme-wow.css', None, 'Thème WoW : police Cinzel, fonds'),
    ('wiki/wk-design.css', None, 'Système de design élite (étapes 1–21, dont la réserve d’en-tête 491e36)'),
    ('community/static/style.css', 'community', 'Forum : socle'),
    ('community/static/community.css', 'community', 'Forum : communauté'),
    ('community/static/forum-v2.css', 'community', 'Forum : v2'),
    ('community/static/wk-forum.css', 'community', 'Forum : habillage élite'),
    ('wiki/wk-loot.css', None, 'Tables de butin'),
    ('wiki/wk-map.css', None, 'Cartes de zone'),
    ('wiki/wk-atlas.css', 'wk-css-atlas', 'Atlas mondial'),
    ('wiki/wk-crafting.css', None, 'Outil artisanat'),
    ('wiki/wk-talents.css', None, 'Simulateur de talents'),
    ('wiki/wk-leveling.css', None, 'Générateur de leveling'),
    ('wiki/wk-tools.css', 'wk-css-tools', 'Habillage élite des outils et cartes'),
    ('wiki/wk-dashboard.css', 'is-home', 'Accueil (tableau de bord)'),
    ('wiki/wk-news.css', 'wk-css-news', 'Actualités'),
    ('wiki/wk-ency.css', 'wk-elite-ency', 'Index de l’encyclopédie'),
    ('wiki/wk-armory.css', 'wk-css-armory', 'Armurerie'),
    ('wiki/wk-fiche.css', 'wk-css-fiche', 'Fiches (objet, PNJ, zone)'),
    ('wiki/wk-search-positions.css', None, 'Recherche : positions'),
    ('wiki/wk-zone-bestiaire.css', None, 'Bestiaire de zone'),
    ('wiki/wk-nav-v13.css', None, 'Navigation v13 : bandeau, menus, rail'),
    ('wiki/wk-theme-global.css', None, 'Coquille et densités'),
]
FALLBACKY = re.compile(r'(-webkit-|-moz-|dvh|svh|lvh|dvw|color-mix|clamp\(|min\(|max\(|:has|@supports|env\()')

def corpus():
    toks = set(); text_parts = []
    for p in list(WIKI.rglob('*.html')):
        t = p.read_text('utf-8', 'ignore')
        for cls in re.findall(r'class="([^"]*)"', t):
            toks.update(cls.split())
        toks.update(re.findall(r'id="([^"]+)"', t))
    for p in list(WIKI.glob('*.js')) + list(WIKI.glob('*.mjs')) + list((REPO / 'community/templates').glob('*.html')) + [REPO / 'community/app.py']:
        text_parts.append(p.read_text('utf-8', 'ignore'))
    blob = '\n'.join(text_parts)
    toks.update(re.findall(r'[A-Za-z_][A-Za-z0-9_-]*', blob))
    dyn = set(re.findall(r'([A-Za-z0-9_-]{2,})(?:\{\{|\$\{|\{%|[\'"`]\s*\+)', blob))
    return toks, (blob, dyn)

def selector_alive(sel, toks, blobdyn):
    blob, dyn = blobdyn
    names = re.findall(r'[.#](-?[A-Za-z_][A-Za-z0-9_-]*)', re.sub(r'\[[^\]]*\]|url\([^)]*\)', '', sel))
    for n in names:
        if n in toks:
            continue
        # classes construites en JS (préfixe + variable) : on garde si le préfixe apparaît
        if any(n.startswith(d) and n != d for d in dyn):
            continue
        parts = n.split('-')
        if any(('-'.join(parts[:i]) + '-') in blob for i in range(len(parts) - 1, 0, -1) if len('-'.join(parts[:i])) >= 4):
            continue
        return False
    return True

def split_selectors(sel):
    out, depth, cur = [], 0, ''
    for ch in sel:
        if ch in '([': depth += 1
        if ch in ')]': depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur.strip()); cur = ''
        else:
            cur += ch
    out.append(cur.strip())
    return [s for s in out if s]

def scope_sel(s, scope):
    """Limite un sélecteur à une famille de pages sans changer sa spécificité (:where)."""
    if not scope:
        return s
    cond = scope if scope.startswith(':') else '.' + scope
    if not scope.startswith(':'):
        first = re.split(r'\s+|>|\+|~', s.strip(), maxsplit=1)[0]
        if re.search(r'\.' + re.escape(scope) + r'(?![\w-])', first):
            return s  # déjà limité à cette portée
    m = re.match(r'^(html|:root)(?![\w-])(.*)$', s)
    if m:
        return f'{m.group(1)}:where(:has(> body{cond})){m.group(2)}'
    m = re.match(r'^body(?![\w-])(.*)$', s)
    if m:
        return f'body:where({cond}){m.group(1)}'
    return f':where(body{cond}) {s}'

def build():
    toks, blob = corpus()
    stats = {'dead_selectors': 0, 'dead_rules': 0, 'overridden_decls': 0, 'hoisted_vars': 0, 'important_before': 0}
    items = []  # (section_index, rule)
    for si, (path, scope, _) in enumerate(SOURCES):
        text = (REPO / path).read_text('utf-8')
        stats['important_before'] += len(re.findall(r'!\s*important', text))
        for r in parse_rules(text):
            if 'sel' in r:
                sels = split_selectors(r['sel'])
                alive = [s for s in sels if selector_alive(s, toks, blob)]
                stats['dead_selectors'] += len(sels) - len(alive)
                if not alive:
                    stats['dead_rules'] += 1; continue
                r = dict(r, sel=', '.join(scope_sel(s, scope) for s in alive), decls=list(r['decls']))
            items.append([si, r])
    # déclarations écrasées plus loin par la même règle (même contexte, même sélecteur)
    last = {}
    for idx in range(len(items) - 1, -1, -1):
        r = items[idx][1]
        if 'sel' not in r: continue
        keep = []
        for p, v, imp in reversed(r['decls']):
            key = (r['ctx'], r['sel'], p)
            later = last.get(key)
            if later is not None and (later[1] or not imp) and not FALLBACKY.search(later[0] + ' ' + v) :
                stats['overridden_decls'] += 1; continue
            if later is None or (imp and not later[1]):
                last[key] = (v, imp)
            keep.append((p, v, imp))
        r['decls'] = list(reversed(keep))
    # variables :root uniques remontées en section 0
    var_count = defaultdict(int)
    for _, r in items:
        if 'sel' in r and re.fullmatch(r'(:root|html)(\s*,\s*(:root|html))?', r['sel']) is None and ':root' not in r['sel'] and not r['sel'].startswith('html'):
            continue
        if 'sel' in r:
            for p, _, _ in r['decls']:
                if p.startswith('--'): var_count[p] += 1
    tokens = []
    for _, r in items:
        if 'sel' in r and r['sel'] == ':root' and r['ctx'] == ():
            rest = []
            for d in r['decls']:
                if d[0].startswith('--') and var_count[d[0]] == 1 and not d[2]:
                    tokens.append(d); stats['hoisted_vars'] += 1
                else:
                    rest.append(d)
            r['decls'] = rest
    # sortie
    def decl_txt(ds):
        return ';'.join(f'{p}:{v}{" !important" if imp else ""}' for p, v, imp in ds)
    out = ['/* wk-site.css — feuille unique Wowkipedia (étape 22, jeton 491e37).',
           ' * Générée par outils/etape22/build_site_css.py depuis les anciennes feuilles (conservées jusqu’à validation).',
           ' * Sections : 0 jetons · 1–23 couches dans l’ordre de cascade de production · 24 corrections étape 22 (mobile d’abord). */']
    out.append('\n/* ===== 0. Jetons de design (variables) ===== */')
    out.append(':root{' + decl_txt(tokens) + '}')
    cur_sec = None
    for si, r in items:
        if si != cur_sec:
            cur_sec = si; out.append(f'\n/* ===== {si + 1}. {SOURCES[si][2]} — source : {SOURCES[si][0]} ===== */')
        if 'sel' in r:
            if not r['decls']: stats['dead_rules'] += 1; continue
            body = r['sel'] + '{' + decl_txt(r['decls']) + '}'
        else:
            body = r['raw']
        for c in reversed(r['ctx']):
            body = c + '{' + body + '}'
        out.append(body)
    fix = (Path(__file__).parent / 'corrections-etape22.css').read_text('utf-8')
    out.append(f'\n/* ===== {len(SOURCES) + 1}. Corrections étape 22 (mobile d’abord) — source : outils/etape22/corrections-etape22.css ===== */')
    out.append(fix)
    da = (Path(__file__).parent / 'da-maquettes.css').read_text('utf-8')
    out.append(f'\n/* ===== {len(SOURCES) + 2}. Direction artistique cible (maquettes 08/12/2026, mobile d’abord) — source : outils/etape22/da-maquettes.css ===== */')
    out.append(da)
    ide = (Path(__file__).parent / 'da-identique.css').read_text('utf-8')
    out.append(f'\n/* ===== {len(SOURCES) + 3}. Maquettes « identique » : en-tête, bandeau, accueil, pages (t564u/t565u) — source : outils/etape22/da-identique.css ===== */')
    out.append(ide)
    css = '\n'.join(out) + '\n'
    (WIKI / 'wk-site.css').write_text(css, 'utf-8')
    stats['bytes_after'] = len(css.encode())
    stats['bytes_before'] = sum((REPO / p).stat().st_size for p, _, _ in SOURCES)
    stats['important_after'] = len(re.findall(r'!\s*important', css))
    print(json.dumps(stats, ensure_ascii=False))
    return stats

if __name__ == '__main__':
    build()
