#!/usr/bin/env python3
"""V49 MM2 — génère les deux pages de l'Atlas mondial (FR + EN) à partir du gabarit d'une fiche « Bien débuter ».
Aucune image décorative ; pas de script ni de style en ligne ; noindex conservé.
Usage : python3 outils/v49/make_pages_mm2.py [--check]"""
import html, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'wiki'
TEMPLATES = {'fr': ROOT / 'fr/guides/choisir-son-prereglage-classique-ou-ameliore/index.html',
             'en': ROOT / 'en/guides/choosing-a-preset-classic-or-enhanced/index.html'}
PAGES = {'fr': ('fr/guides/atlas-mondial', 'choisir-son-prereglage-classique-ou-ameliore'),
         'en': ('en/guides/world-atlas', 'choosing-a-preset-classic-or-enhanced')}
UPDATED = '2026-11-29'
BOOK = '<svg class="v2-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 6c3-1 6-1 8 1 2-2 5-2 8-1v12c-3-1-6-1-8 1-2-2-5-2-8-1z"/><path d="M12 7v12"/></svg>'
CAT = json.loads((ROOT / 'atlas-data.json').read_text('utf-8'))
COV = CAT['coverage']['all']
EMPTY = [c['name'] for c in CAT['categories'] if CAT['counts']['by_category'].get(c['id'], 0) == 0]
EMPTY_FR = ', '.join(c['fr'] for c in EMPTY)
EMPTY_EN = ', '.join(c['en'] for c in EMPTY)

L = {
    'fr': dict(
        title='Atlas mondial', kicker='Bien débuter', crumb_home='Accueil', crumb_cat='Bien débuter', crumb_label='Fil d’Ariane', tabs_label='Sections de la page',
        desc='Parcours les zones de World of Warcraft: Forever sur une carte interactive : filtres par catégorie, recherche, et fiches des PNJ, créatures et ressources déjà documentés. Ce qui n’est pas dans les sources reste « non indiqué » ou « non documenté ».',
        tabs=[('en-bref', 'En bref'), ('atlas', 'Atlas'), ('sources', 'Sources')],
        brief='Choisis une zone, filtre par catégorie, cherche un nom en français ou en anglais, puis touche un repère pour lire sa fiche. La carte se charge zone par zone. Les catégories encore vides apparaissent comme « non documenté » : rien n’est inventé.',
        brief2='Les images de carte viennent des fichiers du client du jeu (version 1.60.1.70862). Les noms officiels de zones et de donjons aussi. Les positions des PNJ, créatures et objets viennent de données communautaires déjà importées : elles sont marquées « à confirmer en jeu ».',
        cov=(f'Couverture documentaire (jeu v49, client 1.60.1.70862) : {COV["n"]} marqueurs, {COV["pct_coords"]} % avec coordonnées, {COV["pct_fr_en"]} % avec nom français et anglais, {COV["confirmed"]} confirmés, {COV["estimated"]} à confirmer, {COV["unavailable"]} indisponible. '
             f'Catégories non documentées : {EMPTY_FR}.'),
        note='Outil interactif : pas un article validé. Le zoom, les filtres et la recherche restent dans ce navigateur (aucun compte, aucun envoi).',
        gen_title='Atlas mondial', noscript='L’atlas a besoin de JavaScript. Sans lui, voir les pages de zones du wiki.',
        src_title='Sources',
        src_text='Images de carte : fichiers du client World of Warcraft: Forever 1.60.1.70862, lus en lecture seule (carte de base et calques des zones explorées, assemblés à leur place officielle, sans autre retouche que le format et la compression). Noms officiels de zones, capitales et donjons : mêmes sources officielles. Positions et rôles des PNJ, créatures et objets : données communautaires déjà présentes dans le dépôt, à confirmer en jeu. Aucune donnée inventée, aucun nom de site tiers dans cette page.',
        src_more='Champs absents (sous-zone, apparition, beaucoup de noms français) : « non indiqué ». Voir aussi la page <a href="../../../fr/sources-et-licences/">Sources et licences</a>.',
        rights='Contenu du jeu © Blizzard Entertainment (droits réservés). Ce wiki n’est pas affilié à Blizzard Entertainment.',
        info='En résumé', info_rows=[('Rubrique', '<a href="../../../fr/guides/">Bien débuter</a>'), ('Type', 'Outil interactif'), ('Statut', '<span class="status-pill">Outil · données à confirmer</span>'),
                                   ('Mis à jour', f'<time datetime="{UPDATED}">29 novembre 2026</time>'), ('Version du jeu', 'World of Warcraft: Forever 1.60.1.70862'), ('Sources', '<a href="#sources">Client et données communautaires</a>')],
        toc='Sur cette page', related='Pages liées', more_cat='Toute la rubrique · Bien débuter',
        links=[('fr/zones/', 'Zones'), ('fr/guides/generateur-de-leveling/', 'Générateur de leveling'), ('fr/donjons-raids/', 'Donjons et raids'), ('fr/guides/simulateur-de-talents/', 'Simulateur de talents')], cat='fr/guides/'),
    'en': dict(
        title='World atlas', kicker='Getting started', crumb_home='Home', crumb_cat='Getting started', crumb_label='Breadcrumb', tabs_label='Page sections',
        desc='Browse World of Warcraft: Forever zones on an interactive map: category filters, search, and sheets for NPCs, creatures and resources already documented. Anything missing from the sources stays “not specified” or “not documented”.',
        tabs=[('en-bref', 'In brief'), ('atlas', 'Atlas'), ('sources', 'Sources')],
        brief='Pick a zone, filter by category, search a name in French or English, then tap a marker to read its sheet. The map loads one zone at a time. Categories still empty appear as “not documented”: nothing is invented.',
        brief2='Map images come from the game client files (version 1.60.1.70862). Official zone and dungeon names do too. Positions of NPCs, creatures and objects come from community data already imported: they are marked “to be confirmed in game”.',
        cov=(f'Documentary coverage (v49 dataset, client 1.60.1.70862): {COV["n"]} markers, {COV["pct_coords"]}% with coordinates, {COV["pct_fr_en"]}% with French and English names, {COV["confirmed"]} confirmed, {COV["estimated"]} to be confirmed, {COV["unavailable"]} unavailable. '
             f'Undocumented categories: {EMPTY_EN}.'),
        note='Interactive tool: not a reviewed article. Zoom, filters and search stay in this browser (no account, nothing sent).',
        gen_title='World atlas', noscript='The atlas needs JavaScript. Without it, see the zone pages of the wiki.',
        src_title='Sources',
        src_text='Map images: files from the World of Warcraft: Forever client 1.60.1.70862, read-only (base map and explored-zone layers, assembled in their official place, with no retouching other than format and compression). Official names of zones, capitals and dungeons: the same official sources. Positions and roles of NPCs, creatures and objects: community data already in the repository, to be confirmed in game. No invented data, no third-party site names on this page.',
        src_more='Missing fields (subzone, spawn, many French names): “not specified”. See also the <a href="../../../en/sources-and-licences/">Sources and licences</a> page.',
        rights='Game content © Blizzard Entertainment (all rights reserved). This wiki is not affiliated with Blizzard Entertainment.',
        info='At a glance', info_rows=[('Section', '<a href="../../../en/guides/">Getting started</a>'), ('Type', 'Interactive tool'), ('Status', '<span class="status-pill">Tool · data to be confirmed</span>'),
                                      ('Updated', f'<time datetime="{UPDATED}">29 November 2026</time>'), ('Game version', 'World of Warcraft: Forever 1.60.1.70862'), ('Sources', '<a href="#sources">Client and community data</a>')],
        toc='On this page', related='Related pages', more_cat='Whole section · Getting started',
        links=[('en/zones/', 'Zones'), ('en/guides/leveling-builder/', 'Leveling builder'), ('en/dungeons-raids/', 'Dungeons and raids'), ('en/guides/talent-builder/', 'Talent builder')], cat='en/guides/'),
}

HEAD_LINKS = ('<link rel="stylesheet" href="../../../wk-map.css?v=43">'
              '<link rel="stylesheet" href="../../../wk-atlas.css?v=49mm2">')


def build(lang):
    t = L[lang]
    other = 'en' if lang == 'fr' else 'fr'
    src = TEMPLATES[lang].read_text(encoding='utf-8')
    tpl_other = f'{other}/guides/{PAGES[other][1]}/'
    page = src.replace(f'href="../../../{tpl_other}"', f'href="../../../{PAGES[other][0]}/"')
    assert page.count(f'../../../{PAGES[other][0]}/') == 2, 'alternate + lang switcher'
    # keep the shared header cache-buster used by other guide pages; the hook is inside wk-header.js
    if '</head>' not in page:
        raise SystemExit('no head')
    page = page.replace('</head>', HEAD_LINKS + '</head>', 1)
    esc = html.escape
    head_a = page.index('<title>'); head_b = page.index('<link rel="alternate"')
    page = page[:head_a] + f'<title>{esc(t["title"])} — Wowkipedia</title><meta name="description" content="{esc(t["desc"], quote=True)}">' + page[head_b:]
    a = page.index('<nav class="v2-crumbs"'); b = page.index('</article>') + len('</article>')
    article = (
        f'<nav class="v2-crumbs" aria-label="{t["crumb_label"]}"><ol><li><a href="../../../{lang}/">{t["crumb_home"]}</a></li><li><a href="../../../{t["cat"]}">{t["crumb_cat"]}</a></li><li><span aria-current="page">{esc(t["title"])}</span></li></ol></nav>'
        f'<header class="v39-pagehead"><p class="v2-kicker">{t["kicker"]}</p><h1 id="page-title" class="v39-h1">{esc(t["title"])}</h1></header>'
        f'<nav class="v39-tabs" aria-label="{t["tabs_label"]}"><ul>' + ''.join(f'<li><a href="#{i}">{esc(n)}</a></li>' for i, n in t['tabs']) + '</ul></nav>'
        f'<article class="v2-article" aria-labelledby="page-title">'
        f'<section class="article-section lead-box" id="en-bref" aria-labelledby="en-bref-title"><h2 id="en-bref-title">{esc(t["tabs"][0][1])}</h2><p>{esc(t["brief"])}</p><p>{esc(t["brief2"])}</p><p>{esc(t["cov"])}</p><p class="panel-note">{esc(t["note"])}</p></section>'
        f'<section class="article-section wk-atlas" id="atlas" aria-labelledby="atlas-title"><h2 id="atlas-title">{esc(t["gen_title"])}</h2><div id="wk-atlas-root" data-lang="{lang}" lang="{lang}"><noscript><p>{esc(t["noscript"])}</p></noscript></div></section>'
        f'<section class="article-section sources-block" id="sources" aria-labelledby="sources-title"><h2 id="sources-title">{t["src_title"]}</h2><p class="rights-note">{esc(t["src_text"])}</p><p class="rights-note">{t["src_more"]}</p><p class="rights-note">{esc(t["rights"])}</p></section>'
        f'</article>')
    page = page[:a] + article + page[b:]
    a = page.index('<aside class="v2-rail">'); b = page.index('</aside>') + len('aside>') + 2 - 1
    # fix: '</aside>' length
    b = page.index('</aside>') + len('</aside>')
    rows = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in t['info_rows'])
    toc = ''.join(f'<li><a href="#{i}"><span>{esc(n)}</span></a></li>' for i, n in t['tabs'])
    rel = ''.join(f'<li><a href="../../../{u}">{BOOK}<span>{esc(n)}</span></a></li>' for u, n in t['links'])
    rail = (f'<aside class="v2-rail"><section class="v2-infocard v39-infobox" aria-labelledby="info-title"><p id="info-title" class="v39-box-title"><svg class="v2-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8h.01"/></svg>{t["info"]}</p><dl class="v2-info">{rows}</dl></section>'
            f'<nav class="v2-toc v39-toc" aria-labelledby="toc-title"><p id="toc-title" class="v39-box-title">{BOOK}{t["toc"]}</p><ol>{toc}</ol></nav>'
            f'<nav class="v2-related v39-related" aria-labelledby="related-title"><p id="related-title" class="v39-box-title">{BOOK}{t["related"]}</p><ul class="v39-linklist">{rel}</ul><a class="v39-more-link" href="../../../{t["cat"]}">{t["more_cat"]} <span aria-hidden="true">→</span></a></nav></aside>')
    page = page[:a] + rail + page[b:]
    side_a = page.index('<nav class="v39-side"')
    page = page[:side_a] + page[side_a:].replace(' aria-current="page"', '', 1)
    return page


def main():
    check = '--check' in sys.argv; bad = 0
    for lang in ('fr', 'en'):
        out = ROOT / PAGES[lang][0] / 'index.html'; content = build(lang)
        if check:
            if not out.exists() or out.read_text(encoding='utf-8') != content:
                print('DIFF', out); bad += 1
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(content, encoding='utf-8')
            print('écrit', out.relative_to(ROOT.parent), len(content), 'octets')
    if check:
        print('OK' if not bad else 'ÉCART'); sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
