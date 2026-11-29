#!/usr/bin/env python3
"""V47 MM2 — génère les deux pages du Générateur de leveling (FR + EN) à partir du gabarit d'une fiche « Bien débuter ».

Même en-tête, même navigation, même pied de page que les autres pages ; seuls le titre, le fil d'Ariane, le corps de l'article et la colonne de droite changent.
Aucune image ; pas de script ni de style en ligne ; noindex conservé. Usage : python3 outils/v47/make_pages_mm2.py [--check]
"""
import html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'wiki'
TEMPLATES = {'fr': ROOT / 'fr/guides/choisir-son-prereglage-classique-ou-ameliore/index.html',
             'en': ROOT / 'en/guides/choosing-a-preset-classic-or-enhanced/index.html'}
PAGES = {'fr': ('fr/guides/generateur-de-leveling', 'choisir-son-prereglage-classique-ou-ameliore'),
         'en': ('en/guides/leveling-builder', 'choosing-a-preset-classic-or-enhanced')}
VERSION = '47mm2'
UPDATED = '2026-11-29'
BOOK = '<svg class="v2-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 6c3-1 6-1 8 1 2-2 5-2 8-1v12c-3-1-6-1-8 1-2-2-5-2-8-1z"/><path d="M12 7v12"/></svg>'

L = {
    'fr': dict(
        title='Générateur de leveling', kicker='Bien débuter', crumb_home='Accueil', crumb_cat='Bien débuter', crumb_label='Fil d’Ariane', tabs_label='Sections de la page',
        desc='Choisis ta faction, ta race, ta classe, tes niveaux et tes métiers : le générateur propose des zones, des quêtes et des donjons, avec un suivi de progression gardé dans ton navigateur. Règles déterministes, sans IA ; ce qui n’est pas sourcé reste « non indiqué ».',
        tabs=[('en-bref', 'En bref'), ('generateur', 'Générateur'), ('sources', 'Sources')],
        brief='Choisis ta faction, ta race, ta classe et tes niveaux (de départ et d’arrivée), puis tes métiers, ton orientation (PvE ou PvP) et ton mode (solo ou en groupe). Le générateur propose, niveau par niveau, la zone où il y a le plus de quêtes adaptées, les donjons de groupe qui recoupent tes niveaux et des liens vers les recettes et le calculateur de composants de chaque métier choisi.',
        brief2='Les classes disponibles par race, les trois voies de talents, le départ des Éolides et les niveaux des neuf nouveaux donjons viennent de sources officielles Blizzard. Les quêtes viennent d’une base tierce : elles restent « à confirmer ». Équipement par niveau, objets à fabriquer, potions et enchantements, zones de montée parallèle des métiers et conseils de voie : non indiqué.',
        note='Outil interactif : pas un article validé. Tes choix et ton suivi restent dans ce navigateur (aucun compte, aucun envoi).',
        gen_title='Générateur de leveling', noscript='Le générateur a besoin de JavaScript. Sans lui, voir les pages des zones, des donjons et des métiers du wiki.',
        src_title='Sources', pub='publié le', acc='consulté le',
        sources=[('https://news.blizzard.com/fr-fr/article/24304075/creez-le-heros-ou-lheroine-que-vous-voulez-devenir-dans-world-of-warcraft-forever', 'Créez le héros ou l’héroïne que vous voulez devenir dans World of Warcraft: Forever', 'fr', '2026-09-22', '22 septembre 2026', '2026-10-30', '30 octobre 2026'),
                 ('https://news.blizzard.com/fr-fr/article/24301455/decouvrez-les-nouveaux-donjons-de-world-of-warcraft-forever', 'Découvrez les nouveaux donjons de World of Warcraft: Forever', 'fr', '2026-10-20', '20 octobre 2026', '2026-11-09', '9 novembre 2026')],
        src_more='Métiers : données extraites du client du jeu. Quêtes : base de données tierce sous licence libre, statut « à confirmer » ; voir la page <a href="../../../fr/sources-et-licences/">Sources et licences</a>. Les titres de quêtes sont en anglais.',
        rights='Sources officielles Blizzard Entertainment (droits réservés). Ce wiki en propose une synthèse originale ; seules de courtes citations sont reproduites.',
        info='En résumé', info_rows=[('Rubrique', '<a href="../../../fr/guides/">Bien débuter</a>'), ('Type', 'Outil interactif'), ('Statut', '<span class="status-pill">Outil · quêtes à confirmer</span>'),
                                   ('Mis à jour', f'<time datetime="{UPDATED}">29 novembre 2026</time>'), ('Version du jeu', 'World of Warcraft: Forever'), ('Sources', '<a href="#sources">2 sources officielles</a> + données du client')],
        toc='Sur cette page', related='Pages liées', more_cat='Toute la rubrique · Bien débuter',
        links=[('fr/classes/', 'Classes'), ('fr/races/', 'Races'), ('fr/metiers/', 'Métiers'), ('fr/donjons-raids/', 'Donjons et raids'), ('fr/zones/', 'Zones')], cat='fr/guides/'),
    'en': dict(
        title='Leveling builder', kicker='Getting started', crumb_home='Home', crumb_cat='Getting started', crumb_label='Breadcrumb', tabs_label='Page sections',
        desc='Pick your faction, race, class, levels and professions: the builder suggests zones, quests and dungeons, with progress tracking kept in your browser. Deterministic rules, no AI; anything unsourced stays “not given”.',
        tabs=[('en-bref', 'In brief'), ('generateur', 'Builder'), ('sources', 'Sources')],
        brief='Pick your faction, race, class and levels (start and target), then your professions, your focus (PvE or PvP) and your play style (solo or in a group). Level by level, the builder suggests the zone with the most fitting quests, the group dungeons that overlap your levels, and links to the recipes and the component calculator of each profession you picked.',
        brief2='Classes available per race, the three talent paths, the Skyborne start and the levels of the nine new dungeons come from official Blizzard sources. Quests come from a third-party database: they stay “to be confirmed”. Gear per level, craftable items, potions and enchants, parallel profession-leveling zones and spec advice: not given.',
        note='Interactive tool: not a reviewed article. Your choices and tracking stay in this browser (no account, nothing sent).',
        gen_title='Leveling builder', noscript='The builder needs JavaScript. Without it, see the wiki pages for zones, dungeons and professions.',
        src_title='Sources', pub='published', acc='accessed',
        sources=[('https://news.blizzard.com/en-us/article/24304075/create-the-hero-you-want-to-be-in-world-of-warcraft-forever', 'Create the Hero You Want to Be in World of Warcraft: Forever', 'en', '2026-09-22', '22 September 2026', '2026-10-30', '30 October 2026'),
                 ('https://news.blizzard.com/en-us/article/24301455/explore-the-new-dungeons-of-world-of-warcraft-forever', 'Explore the New Dungeons of World of Warcraft: Forever', 'en', '2026-10-20', '20 October 2026', '2026-11-09', '9 November 2026')],
        src_more='Professions: data extracted from the game client. Quests: third-party database under a free licence, status “to be confirmed”; see the <a href="../../../en/sources-and-licences/">Sources and licences</a> page. Quest titles are in English.',
        rights='Official Blizzard Entertainment sources (all rights reserved). This wiki offers an original synthesis; only short quotes are reproduced.',
        info='At a glance', info_rows=[('Section', '<a href="../../../en/guides/">Getting started</a>'), ('Type', 'Interactive tool'), ('Status', '<span class="status-pill">Tool · quests to be confirmed</span>'),
                                      ('Updated', f'<time datetime="{UPDATED}">29 November 2026</time>'), ('Game version', 'World of Warcraft: Forever'), ('Sources', '<a href="#sources">2 official sources</a> + game-client data')],
        toc='On this page', related='Related pages', more_cat='Whole section · Getting started',
        links=[('en/classes/', 'Classes'), ('en/races/', 'Races'), ('en/professions/', 'Professions'), ('en/dungeons-raids/', 'Dungeons and raids'), ('en/zones/', 'Zones')], cat='en/guides/'),
}


def build(lang):
    t = L[lang]
    other = 'en' if lang == 'fr' else 'fr'
    src = TEMPLATES[lang].read_text(encoding='utf-8')
    slug_self = PAGES[lang][0]
    # remplace les références vers l'ancien gabarit (même langue : liens de la page ; autre langue : alternate / sélecteur de langue)
    tpl_self = f'{lang}/guides/{PAGES[lang][1]}/'
    tpl_other = f'{other}/guides/{PAGES[other][1]}/'
    page = src.replace(f'href="../../../{tpl_other}"', f'href="../../../{PAGES[other][0]}/"')
    assert page.count(f'../../../{PAGES[other][0]}/') == 2, 'alternate + lang switcher'
    esc = html.escape
    head_a = page.index('<title>')
    head_b = page.index('<link rel="alternate"')
    page = page[:head_a] + f'<title>{esc(t["title"])} — Wowkipedia</title><meta name="description" content="{esc(t["desc"], quote=True)}">' + page[head_b:]
    # corps : du fil d'Ariane à la fin de l'article
    a = page.index('<nav class="v2-crumbs"')
    b = page.index('</article>') + len('</article>')
    cites = ''.join(f'<sup class="cite"><a href="#source-{i}" aria-label="Source {i}">[{i}]</a></sup>' for i in (1, 2))
    srcs = ''.join(
        f'<li id="source-{i}"><span class="source-number">[{i}]</span> <span class="source-lines"><a href="{u}" rel="noopener noreferrer" hreflang="{lg}">{esc(ti)}</a> <span class="source-lang">({lg.upper()})</span> · {t["pub"]} <time datetime="{d1}">{h1}</time> · {t["acc"]} <time datetime="{d2}">{h2}</time></span></li>'
        for i, (u, ti, lg, d1, h1, d2, h2) in enumerate(t['sources'], 1))
    article = (
        f'<nav class="v2-crumbs" aria-label="{t["crumb_label"]}"><ol><li><a href="../../../{lang}/">{t["crumb_home"]}</a></li><li><a href="../../../{t["cat"]}">{t["crumb_cat"]}</a></li><li><span aria-current="page">{esc(t["title"])}</span></li></ol></nav>'
        f'<header class="v39-pagehead"><p class="v2-kicker">{t["kicker"]}</p><h1 id="page-title" class="v39-h1">{esc(t["title"])}</h1></header>'
        f'<nav class="v39-tabs" aria-label="{t["tabs_label"]}"><ul>' + ''.join(f'<li><a href="#{i}">{esc(n)}</a></li>' for i, n in t['tabs']) + '</ul></nav>'
        f'<article class="v2-article" aria-labelledby="page-title">'
        f'<section class="article-section lead-box" id="en-bref" aria-labelledby="en-bref-title"><h2 id="en-bref-title">{esc(t["tabs"][0][1])}</h2><p>{esc(t["brief"])}{cites}</p><p>{esc(t["brief2"])}</p><p class="panel-note">{esc(t["note"])}</p></section>'
        f'<section class="article-section wk-lvl" id="generateur" aria-labelledby="generateur-title"><h2 id="generateur-title">{esc(t["gen_title"])}</h2><div id="wk-lvl-root" data-lang="{lang}"><noscript><p>{esc(t["noscript"])}</p></noscript></div></section>'
        f'<section class="article-section sources-block" id="sources" aria-labelledby="sources-title"><h2 id="sources-title">{t["src_title"]}</h2><ol class="source-list">{srcs}</ol><p class="rights-note">{t["src_more"]}</p><p class="rights-note">{esc(t["rights"])}</p></section>'
        f'</article>')
    page = page[:a] + article + page[b:]
    # colonne de droite
    a = page.index('<aside class="v2-rail">')
    b = page.index('</aside>') + len('</aside>')
    rows = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in t['info_rows'])
    toc = ''.join(f'<li><a href="#{i}"><span>{esc(n)}</span></a></li>' for i, n in t['tabs'])
    rel = ''.join(f'<li><a href="../../../{u}">{BOOK}<span>{esc(n)}</span></a></li>' for u, n in t['links'])
    rail = (f'<aside class="v2-rail"><section class="v2-infocard v39-infobox" aria-labelledby="info-title"><p id="info-title" class="v39-box-title"><svg class="v2-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8h.01"/></svg>{t["info"]}</p><dl class="v2-info">{rows}</dl></section>'
            f'<nav class="v2-toc v39-toc" aria-labelledby="toc-title"><p id="toc-title" class="v39-box-title">{BOOK}{t["toc"]}</p><ol>{toc}</ol></nav>'
            f'<nav class="v2-related v39-related" aria-labelledby="related-title"><p id="related-title" class="v39-box-title">{BOOK}{t["related"]}</p><ul class="v39-linklist">{rel}</ul><a class="v39-more-link" href="../../../{t["cat"]}">{t["more_cat"]} <span aria-hidden="true">→</span></a></nav></aside>')
    page = page[:a] + rail + page[b:]
    # arbre latéral : l'ancienne fiche n'est plus la page courante
    side_a = page.index('<nav class="v39-side"')
    side = page[side_a:].replace(' aria-current="page"', '', 1)
    page = page[:side_a] + side
    # wk-header.js garde ?v=42c comme toutes les pages (contrôle du site) : le crochet V47 est dans le fichier lui-même.
    return page


def main():
    check = '--check' in sys.argv
    bad = 0
    for lang in ('fr', 'en'):
        out = ROOT / PAGES[lang][0] / 'index.html'
        content = build(lang)
        if check:
            if not out.exists() or out.read_text(encoding='utf-8') != content:
                print('DIFF', out); bad += 1
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(content, encoding='utf-8'); print('écrit', out.relative_to(ROOT.parent), len(content), 'octets')
    if check:
        print('OK' if not bad else 'ÉCART'); sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
