#!/usr/bin/env python3
"""Étape 22, lot 1 (t564u) : bandeau titre de la maquette 00 sous l'en-tête, sur toutes les pages du wiki.
Idempotent (marqueurs e22-band). Aucun script ni style inline. Titres = h1 réel de la page ;
sous-titres = textes de rubrique. Le formulaire role=search est repris par wk-header.js (recherche instantanée),
et sans JS il envoie vers « Tout le wiki » (?q=)."""
import html, re, sys
from pathlib import Path
WIKI = Path(__file__).resolve().parents[2] / 'wiki'
B0, B1 = '<!-- e22-band:debut -->', '<!-- e22-band:fin -->'
SUB = {
    'fr': {'accueil': 'Votre encyclopédie complète et vos outils essentiels pour World of Warcraft Forever : données, cartes, butins, guides et bien plus encore.',
           'ency': 'Toute la connaissance de World of Warcraft Forever.',
           'atlas': 'Explorez le monde, ses zones et ses points d’intérêt.',
           'outils': 'Les outils de Wowkipedia pour World of Warcraft Forever.',
           'guides': 'Des guides détaillés pour vous accompagner dans toutes vos aventures.',
           'news': 'Toute l’actualité de Wowkipedia : nouveautés, mises à jour et articles.',
           'bestiaire': 'Consultez les créatures et PNJ documentés de World of Warcraft Forever, zone par zone.',
           'article': 'Toute l’encyclopédie Wowkipedia, un article de référence.',
           'recherche': 'Retrouvez une zone, une créature, un PNJ, un objet ou une quête.',
           'hub-outils': 'Une suite d’outils pratiques pour explorer, planifier et optimiser votre aventure.',
           'worldloot': 'Recherchez des objets et filtrez leurs sources dans tout le monde.',
           'professions': 'Toutes les professions, leurs recettes et leurs composants.',
           'farm': 'Explorez des routes de farm selon la ressource.',
           'favoris': 'Les fiches marquées d’une étoile, gardées dans ce navigateur.',
           '': 'Wowkipedia, l’encyclopédie de World of Warcraft Forever.'},
    'en': {'accueil': 'Your complete encyclopedia and essential tools for World of Warcraft Forever: data, maps, loot, guides and much more.',
           'ency': 'All the knowledge of World of Warcraft Forever.',
           'atlas': 'Explore the world, its zones and points of interest.',
           'outils': 'Wowkipedia tools for World of Warcraft Forever.',
           'guides': 'Detailed guides to help you through all your adventures.',
           'news': 'All Wowkipedia news: what’s new, updates and articles.',
           'bestiaire': 'Browse the documented creatures and NPCs of World of Warcraft Forever, zone by zone.',
           'article': 'The whole Wowkipedia encyclopedia, a reference article.',
           'recherche': 'Find a zone, a creature, an NPC, an item or a quest.',
           'hub-outils': 'A suite of handy tools to explore, plan and optimise your adventure.',
           'worldloot': 'Search items and filter their sources across the world.',
           'professions': 'Every profession, its recipes and its reagents.',
           'farm': 'Explore farm routes by resource.',
           'favoris': 'Pages marked with a star, kept in this browser.',
           '': 'Wowkipedia, the World of Warcraft Forever encyclopedia.'},
}
PH = {'fr': 'Rechercher une zone, une créature, un PNJ, un objet, une quête…',
      'en': 'Search for a zone, a creature, an NPC, an item, a quest…'}
BTN = {'fr': 'Rechercher', 'en': 'Search'}
LOCAL = {  # lot 5 : la barre du bandeau filtre l'outil de la page (sans JS : ?q= sur la même page)
    'worldloot': {'fr': 'Rechercher un objet…', 'en': 'Search an item…'},
    'professions': {'fr': 'Rechercher une recette ou un composant…', 'en': 'Search a recipe or a reagent…'},
    'farm': {'fr': 'Rechercher une ressource ou une zone…', 'en': 'Search a resource or a zone…'},
}
EM = {'Butin mondial': 'Butin <span class="wk-da-band-em">mondial</span>', 'Routes de farm': 'Routes de <span class="wk-da-band-em">farm</span>',
      'World loot': 'World <span class="wk-da-band-em">loot</span>', 'Farm routes': 'Farm <span class="wk-da-band-em">routes</span>'}
LAB = {'fr': 'Rechercher dans le wiki', 'en': 'Search the wiki'}
SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>'

def section(rel):
    p = '/' + rel.replace('index.html', '')
    if re.search(r'^/(fr/outils|en/tools)/$', p): return 'hub-outils'
    if re.search(r'^/(fr/butin-mondial|en/world-loot)/$', p): return 'worldloot'
    if re.search(r'^/(fr/metiers|en/professions)/$', p): return 'professions'
    if re.search(r'^/(fr/routes-de-farm|en/farm-routes)/$', p): return 'farm'
    if re.search(r'^/(fr/favoris|en/favourites)/$', p): return 'favoris'
    if re.search(r'/guides/(atlas-mondial|world-atlas)/', p): return 'atlas'
    if re.search(r'/guides/(simulateur-de-talents|talent-builder|generateur-de-leveling|leveling-builder)/', p): return 'outils'
    if re.search(r'/(actualites|news)/', p): return 'news'
    if re.search(r'/guides/', p): return 'guides'
    if re.search(r'^/(fr/creatures/bestiaire|en/creatures/bestiary)/$', p): return 'bestiaire'
    if re.fullmatch(r'/(fr/|en/)?', p): return 'accueil'
    if re.search(r'^/(fr|en)/wiki/$', p): return 'recherche'
    return 'ency'

def text_of(fragment):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', fragment))).strip()

def band(s, rel):
    hm = re.search(r'<header class="wk-header[^"]*"[^>]*data-lang="(fr|en)"', s)
    lang = hm.group(1) if hm else 'fr'
    brand = re.search(r'class="wk-brand v24-brand" href="([^"]*)"', s)
    base = brand.group(1) if brand else ('/' + lang + '/')
    sec = section(rel)
    home = 'is-home' in (re.search(r'<body class="([^"]*)"', s) or [None, ''])[1]
    if home:
        title = ('Explorez <span class="wk-da-band-em">World of Warcraft Forever</span>' if lang == 'fr'
                 else 'Explore <span class="wk-da-band-em">World of Warcraft Forever</span>')
        tag = 'h1 id="hero-title"'
        endtag = 'h1'
        aria = ''
    else:
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        title = html.escape(text_of(h1.group(1)) if h1 else 'Wowkipedia', quote=False)
        if rel in ('fr/guides/index.html', 'en/guides/index.html'): title = 'Guides'  # maquette 12
        if sec == 'professions': title = 'Professions'  # maquette 08
        if sec in ('news', 'guides') and re.search(r'/(actualites|news|guides)/[^/]+/index\.html$', '/' + rel):
            title, sec = 'Article', 'article'  # maquette 16
        tag, endtag, aria = 'p', 'p', ' aria-hidden="true"'
    plain = text_of(title)
    if not home and plain in EM: title = EM[plain]
    long_cls = ' is-long' if len(text_of(title)) > 34 else ''
    sub = SUB[lang][sec]
    if home:
        search = '<div class="wk-da-band-search" data-wk-da-home-search></div>'
    elif sec in LOCAL:
        search = (f'<form class="wk-da-band-search" role="search" action="./" method="get" data-wk-da-local>'
                  f'<label for="wk-da-q" class="visually-hidden">{LOCAL[sec][lang]}</label>{SVG}'
                  f'<input id="wk-da-q" name="q" type="search" maxlength="120" autocomplete="off" placeholder="{LOCAL[sec][lang]}">'
                  f'<button type="submit" class="wk-da-band-btn">{BTN[lang]}</button></form>')
    else:
        search = (f'<form class="wk-da-band-search" role="search" action="{base}wiki/" method="get">'
                  f'<label for="wk-da-q" class="visually-hidden">{LAB[lang]}</label>{SVG}'
                  f'<input id="wk-da-q" name="q" type="search" maxlength="120" autocomplete="off" placeholder="{PH[lang]}">'
                  f'<button type="submit" class="wk-da-band-btn">{BTN[lang]}</button></form>')
    return (f'{B0}\n<div class="wk-da-band" data-wk-da-band data-wk-da-section="{sec}">'
            f'<div class="wk-da-band-in"><{tag} class="wk-da-band-title{long_cls}"{aria}>{title}</{endtag}>'
            f'<p class="wk-da-band-sub">{sub}</p><span class="wk-da-band-orn" aria-hidden="true"></span>'
            f'{search}</div></div>\n{B1}\n')

def apply(path):
    s = path.read_text(encoding='utf-8')
    if 'data-wk-header' not in s: return False
    rel = path.resolve().relative_to(WIKI).as_posix()
    home = re.search(r'<body class="[^"]*\bis-home\b', s) is not None
    if home and B0 in s:  # accueil : bandeau déjà posé (h1 et recherche déplacés) ; seulement l'en-tête
        s2 = head_da(s)
        if s2 != s: path.write_text(s2, encoding='utf-8'); return True
        return False
    s0 = s
    s = re.sub(re.escape(B0) + r'.*?' + re.escape(B1) + r'\n?', '', s, flags=re.S)
    h = s.find('data-wk-header')
    e = s.find('</header>', h)
    if e < 0: return False
    e += len('</header>')
    b = band(s, rel)
    s = s[:e] + '\n' + b.rstrip('\n') + s[e:] if not s[e:].startswith('\n') else s[:e] + '\n' + b.rstrip('\n') + s[e:]
    # bouton « Rechercher » dans le formulaire de recherche instantanée (visible seulement dans le bandeau d'accueil)
    if 'wk-da-band-btn wk-da-inline-btn' not in s:
        s = s.replace('<button type="button" class="wk-icon wk-search-close" data-wk-search-close>',
                      f'<button type="submit" class="wk-da-band-btn wk-da-inline-btn">{BTN["en" if "data-lang=\"en\"" in s else "fr"]}</button>'
                      '<button type="button" class="wk-icon wk-search-close" data-wk-search-close>', 1)
    if home:
        m = re.search(r'<div class="wk-home-search" id="wk-home-search" data-wk-search-mount>.*?</p></div>', s, re.S)
        h1 = re.search(r'<h1 id="hero-title" class="wk-home-line">.*?</h1>\n?', s, re.S)
        if m and h1:
            mount = m.group(0)
            s = s.replace(mount, '', 1)
            s = s.replace(h1.group(0), '', 1)
            s = s.replace('<div class="wk-da-band-search" data-wk-da-home-search></div>',
                          '<div class="wk-da-band-search" data-wk-da-home-search>' + mount + '</div>', 1)
    s = head_da(s)
    if s != s0:
        path.write_text(s, encoding='utf-8')
        return True
    return False

def head_da(s):
    # en-tête DA statique (pas de flash avant le module) : classe is-da et logo W de la maquette
    s = s.replace('<header class="wk-header v2-header v39-header" data-wk-header', '<header class="wk-header v2-header v39-header is-da" data-wk-header', 1)
    if 'wk-da-logo' not in s:
        s = re.sub(r'(<a class="wk-brand v24-brand" href="[^"]*">)', r'\1<span class="wk-logo wk-da-logo" aria-hidden="true"></span>', s, count=1)
    return s

if __name__ == '__main__':
    files = [Path(a) for a in sys.argv[1:]] or sorted(WIKI.rglob('*.html'))
    n = sum(apply(f) for f in files)
    print('pages modifiées', n)
