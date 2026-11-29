#!/usr/bin/env python3
"""V48 MM2 — génère les deux pages du Simulateur de talents (FR + EN) à partir du gabarit d'une fiche « Bien débuter » (même méthode que V47 MM2).

Même en-tête, navigation et pied de page que les autres pages ; seuls le titre, le fil d'Ariane, le corps et la colonne de droite changent.
Aucune image ; pas de script ni de style en ligne ; noindex conservé. Usage : python3 outils/v48/make_pages_mm2.py [--check]
"""
import html, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'wiki'
TEMPLATES = {'fr': ROOT / 'fr/guides/choisir-son-prereglage-classique-ou-ameliore/index.html',
             'en': ROOT / 'en/guides/choosing-a-preset-classic-or-enhanced/index.html'}
PAGES = {'fr': ('fr/guides/simulateur-de-talents', 'choisir-son-prereglage-classique-ou-ameliore'),
         'en': ('en/guides/talent-builder', 'choosing-a-preset-classic-or-enhanced')}
UPDATED = '2026-11-29'
BOOK = '<svg class="v2-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 6c3-1 6-1 8 1 2-2 5-2 8-1v12c-3-1-6-1-8 1-2-2-5-2-8-1z"/><path d="M12 7v12"/></svg>'

L = {
    'fr': dict(
        title='Simulateur de talents', kicker='Bien débuter', crumb_home='Accueil', crumb_cat='Bien débuter', crumb_label='Fil d’Ariane', tabs_label='Sections de la page',
        desc='Choisis ta classe et ton niveau, répartis tes points dans les trois arbres de talents de World of Warcraft: Forever, lis l’effet de chaque talent et partage ton build par lien. Données du client du jeu ; ce qui n’y figure pas reste « non indiqué ».',
        tabs=[('en-bref', 'En bref'), ('simulateur', 'Simulateur'), ('sources', 'Sources')],
        brief='Choisis une classe et un niveau : les trois arbres s’affichent avec leurs talents. Touche un talent pour ajouter un point, appuie longuement (ou utilise le bouton −) pour en retirer un. Le simulateur vérifie les prérequis et les points requis par ligne, compte les points restants pour le niveau choisi, et permet de tout remettre à zéro, d’enregistrer des configurations dans ce navigateur et de partager un build par lien.',
        brief2='Arbres, rangs, prérequis et points par niveau viennent des fichiers du client du jeu (version 1.60.1.70862). Le texte de chaque effet vient du même client : quand une valeur ou le rang suivant n’y figure pas, la page écrit « non indiqué » au lieu de l’inventer. La règle « 5 points par ligne » n’est pas dans les fichiers : elle est marquée « à confirmer ». Builds recommandés (leveling, JcE, JcJ) : non indiqué.',
        note='Outil interactif : pas un article validé. Tes configurations restent dans ce navigateur (aucun compte, aucun envoi).',
        gen_title='Simulateur de talents', noscript='Le simulateur a besoin de JavaScript. Sans lui, voir les pages des classes du wiki.',
        src_title='Sources',
        src_text='Données de talents : fichiers du client World of Warcraft: Forever 1.60.1.70862, lus en lecture seule sur le réseau de distribution officiel Blizzard (classes, arbres, talents, prérequis, points par niveau, noms et descriptions en français et en anglais). Aucune donnée d’une autre version du jeu n’est transposée.',
        src_more='Règle des points par ligne et niveau maximal : à confirmer. Voir aussi la page <a href="../../../fr/sources-et-licences/">Sources et licences</a>.',
        rights='Contenu du jeu © Blizzard Entertainment (droits réservés). Ce wiki n’est pas affilié à Blizzard Entertainment.',
        info='En résumé', info_rows=[('Rubrique', '<a href="../../../fr/guides/">Bien débuter</a>'), ('Type', 'Outil interactif'), ('Statut', '<span class="status-pill">Outil · règles à confirmer</span>'),
                                   ('Mis à jour', f'<time datetime="{UPDATED}">29 novembre 2026</time>'), ('Version du jeu', 'World of Warcraft: Forever 1.60.1.70862'), ('Sources', '<a href="#sources">Données du client</a>')],
        toc='Sur cette page', related='Pages liées', more_cat='Toute la rubrique · Bien débuter',
        links=[('fr/classes/', 'Classes'), ('fr/guides/generateur-de-leveling/', 'Générateur de leveling'), ('fr/races/', 'Races'), ('fr/metiers/', 'Métiers')], cat='fr/guides/'),
    'en': dict(
        title='Talent builder', kicker='Getting started', crumb_home='Home', crumb_cat='Getting started', crumb_label='Breadcrumb', tabs_label='Page sections',
        desc='Pick your class and level, spend points in the three talent trees of World of Warcraft: Forever, read each talent’s effect and share your build by link. Data from the game client; anything missing stays “not specified”.',
        tabs=[('en-bref', 'In brief'), ('simulateur', 'Builder'), ('sources', 'Sources')],
        brief='Pick a class and a level: the three trees appear with their talents. Tap a talent to add a point, long-press (or use the − button) to remove one. The builder checks prerequisites and the points required per row, counts the points left for the chosen level, and lets you reset everything, save configurations in this browser and share a build by link.',
        brief2='Trees, ranks, prerequisites and points per level come from the game client files (version 1.60.1.70862). Each effect text comes from the same client: when a value or the next rank is not there, the page says “not specified” instead of inventing it. The “5 points per row” rule is not in the files: it is marked “to be confirmed”. Recommended builds (leveling, PvE, PvP): not specified.',
        note='Interactive tool: not a reviewed article. Your configurations stay in this browser (no account, nothing sent).',
        gen_title='Talent builder', noscript='The builder needs JavaScript. Without it, see the class pages of the wiki.',
        src_title='Sources',
        src_text='Talent data: files from the World of Warcraft: Forever client 1.60.1.70862, read-only from the official Blizzard distribution network (classes, trees, talents, prerequisites, points per level, names and descriptions in French and English). No data from another game version is carried over.',
        src_more='Points-per-row rule and maximum level: to be confirmed. See also the <a href="../../../en/sources-and-licences/">Sources and licences</a> page.',
        rights='Game content © Blizzard Entertainment (all rights reserved). This wiki is not affiliated with Blizzard Entertainment.',
        info='At a glance', info_rows=[('Section', '<a href="../../../en/guides/">Getting started</a>'), ('Type', 'Interactive tool'), ('Status', '<span class="status-pill">Tool · rules to be confirmed</span>'),
                                      ('Updated', f'<time datetime="{UPDATED}">29 November 2026</time>'), ('Game version', 'World of Warcraft: Forever 1.60.1.70862'), ('Sources', '<a href="#sources">Client data</a>')],
        toc='On this page', related='Related pages', more_cat='Whole section · Getting started',
        links=[('en/classes/', 'Classes'), ('en/guides/leveling-builder/', 'Leveling builder'), ('en/races/', 'Races'), ('en/professions/', 'Professions')], cat='en/guides/'),
}


def build(lang):
    t = L[lang]
    other = 'en' if lang == 'fr' else 'fr'
    src = TEMPLATES[lang].read_text(encoding='utf-8')
    tpl_other = f'{other}/guides/{PAGES[other][1]}/'
    page = src.replace(f'href="../../../{tpl_other}"', f'href="../../../{PAGES[other][0]}/"')
    assert page.count(f'../../../{PAGES[other][0]}/') == 2, 'alternate + lang switcher'
    esc = html.escape
    head_a = page.index('<title>'); head_b = page.index('<link rel="alternate"')
    page = page[:head_a] + f'<title>{esc(t["title"])} — Wowkipedia</title><meta name="description" content="{esc(t["desc"], quote=True)}">' + page[head_b:]
    a = page.index('<nav class="v2-crumbs"'); b = page.index('</article>') + len('</article>')
    article = (
        f'<nav class="v2-crumbs" aria-label="{t["crumb_label"]}"><ol><li><a href="../../../{lang}/">{t["crumb_home"]}</a></li><li><a href="../../../{t["cat"]}">{t["crumb_cat"]}</a></li><li><span aria-current="page">{esc(t["title"])}</span></li></ol></nav>'
        f'<header class="v39-pagehead"><p class="v2-kicker">{t["kicker"]}</p><h1 id="page-title" class="v39-h1">{esc(t["title"])}</h1></header>'
        f'<nav class="v39-tabs" aria-label="{t["tabs_label"]}"><ul>' + ''.join(f'<li><a href="#{i}">{esc(n)}</a></li>' for i, n in t['tabs']) + '</ul></nav>'
        f'<article class="v2-article" aria-labelledby="page-title">'
        f'<section class="article-section lead-box" id="en-bref" aria-labelledby="en-bref-title"><h2 id="en-bref-title">{esc(t["tabs"][0][1])}</h2><p>{esc(t["brief"])}</p><p>{esc(t["brief2"])}</p><p class="panel-note">{esc(t["note"])}</p></section>'
        f'<section class="article-section wk-tal" id="simulateur" aria-labelledby="simulateur-title"><h2 id="simulateur-title">{esc(t["gen_title"])}</h2><div id="wk-tal-root" data-lang="{lang}"><noscript><p>{esc(t["noscript"])}</p></noscript></div></section>'
        f'<section class="article-section sources-block" id="sources" aria-labelledby="sources-title"><h2 id="sources-title">{t["src_title"]}</h2><p class="rights-note">{esc(t["src_text"])}</p><p class="rights-note">{t["src_more"]}</p><p class="rights-note">{esc(t["rights"])}</p></section>'
        f'</article>')
    page = page[:a] + article + page[b:]
    a = page.index('<aside class="v2-rail">'); b = page.index('</aside>') + len('</aside>')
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
            if not out.exists() or out.read_text(encoding='utf-8') != content: print('DIFF', out); bad += 1
        else:
            out.parent.mkdir(parents=True, exist_ok=True); out.write_text(content, encoding='utf-8'); print('écrit', out.relative_to(ROOT.parent), len(content), 'octets')
    if check: print('OK' if not bad else 'ÉCART'); sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
