#!/usr/bin/env python3
"""V46 MM2 (t441u) : correction factuelle minimale de la section « calculateur » de la page d'ensemble des métiers.
L'ancien texte affirmait qu'aucun calculateur n'était proposé : faux depuis le calculateur des pages de recettes (données du client).
Remplace, avec contrôle strict du nombre d'occurrences, le titre et le paragraphe dans : les 2 pages HTML, search-detail-fr/en.json,
search-index.json (texte de recherche replié, 2 passages) et l'instantané pipeline/data/entries-runtime-v43e.json. Idempotent : refuse si l'ancien texte est absent."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
OLD = {'fr': ('Pourquoi pas de calculateur de matériaux ?', 'Blizzard n’a publié ni la liste des recettes ni les quantités de composants de Forever. Un calculateur fondé sur des données extraites du client ou d’une base tierce serait « à confirmer » et pourrait induire en erreur : il n’est donc pas proposé tant qu’aucune source officielle ne détaille les recettes.'),
       'en': ('Why no material calculator?', 'Blizzard has published neither the recipe list nor the material quantities for Forever. A calculator built on client-extracted or third-party data would be “unconfirmed” and could mislead, so none is offered until an official source details recipes.')}
NEW = {'fr': ('Calculateur de composants', 'Blizzard n’a publié ni la liste complète des recettes ni les quantités de composants de Forever.',
              'Les pages de recettes de chaque métier proposent un calculateur de composants fondé sur les fichiers du jeu (client 1.60.1.70862) : les quantités viennent de ces fichiers, pas d’une publication officielle de Blizzard. L’origine d’une recette reste « non indiqué » quand elle n’est pas connue.'),
       'en': ('Component calculator', 'Blizzard has published neither the complete recipe list nor the material quantities for Forever.',
              'The recipe pages of each profession offer a component calculator built on the game files (client 1.60.1.70862): the quantities come from those files, not from an official Blizzard publication. A recipe’s origin stays “not stated” when it is not known.')}
PAGES = {'fr': 'wiki/fr/metiers/metiers-principaux-secondaires/index.html', 'en': 'wiki/en/professions/professions-primary-secondary/index.html'}
CITE = '<sup class="cite"><a href="#source-1" aria-label="Source 1">[1]</a></sup>'
FOLD = {'fr': [('n’a publie ni liste des quantites composants forever. un calculateur fonde donnees extraites client d’une base tierce serait confirmer pourrait induire en erreur il n’est donc pas propose tant qu’aucune source officielle ne detaille recettes.',
                'n’a publie ni liste complete des quantites composants forever. pages recettes chaque metier proposent un calculateur composants fonde fichiers jeu (client 1.60.1.70862) : viennent ces fichiers, pas d’une publication officielle blizzard. l’origine d’une recette reste indique quand elle n’est connue.')],
        'en': [('has published neither recipe list nor material quantities for forever. calculator built on client-extracted third-party data would be “unconfirmed” could mislead, so none offered until an official source details recipes.',
                'has published neither complete recipe list nor material quantities for forever. recipe pages of each profession offer a component calculator built on game files (client 1.60.1.70862): quantities come from those files, not an official blizzard publication. recipe’s origin stays “not stated” when it is known.'),
               ('why no calculator?', 'component calculator')]}


def sub(text, old, new, label, count=1):
    n = text.count(old)
    if n != count: sys.exit(f'REFUS {label}: {n} occurrence(s) de l’ancien texte (attendu {count}) — déjà corrigé ?')
    return text.replace(old, new)


for lang in ('fr', 'en'):
    ot, op = OLD[lang]; nt, np1, np2 = NEW[lang]
    path = ROOT / PAGES[lang]; h = path.read_text('utf-8')
    h = sub(h, f'<h2 id="calculateur-title">{ot}</h2><p>{op}{CITE}</p>', f'<h2 id="calculateur-title">{nt}</h2><p>{np1}{CITE}</p><p>{np2}</p>', f'{lang} section')
    h = sub(h, f'<a href="#calculateur">{ot}</a>', f'<a href="#calculateur">{nt}</a>', f'{lang} onglet')
    h = sub(h, f'<a href="#calculateur"><span>{ot}</span></a>', f'<a href="#calculateur"><span>{nt}</span></a>', f'{lang} menu')
    path.write_text(h, 'utf-8')
    dp = ROOT / f'wiki/search-detail-{lang}.json'; t = dp.read_text('utf-8')
    dp.write_text(sub(t, f'["{ot}",17,', f'["{nt}",17,', f'detail {lang}'), 'utf-8')
ip = ROOT / 'wiki/search-index.json'; t = ip.read_text('utf-8')
for lang in ('fr', 'en'):
    for old, new in FOLD[lang]: t = sub(t, old, new, f'index {lang} {old[:20]}')
ip.write_text(t, 'utf-8')
rp = ROOT / 'pipeline/data/entries-runtime-v43e.json'; d = json.loads(rp.read_text('utf-8'))
entry = next(e for e in d if e['id'] == 'forever-professions-overview'); sec = next(s for s in entry['article']['sections'] if s['id'] == 'calculateur')
assert sec['title'] == {'fr': OLD['fr'][0], 'en': OLD['en'][0]} and len(sec['blocks']) == 1 and sec['blocks'][0]['fr'] == OLD['fr'][1] and sec['blocks'][0]['en'] == OLD['en'][1], 'runtime inattendu'
src = sec['blocks'][0]['src']
sec['title'] = {'fr': NEW['fr'][0], 'en': NEW['en'][0]}
sec['blocks'] = [{'type': 'p', 'fr': NEW['fr'][1], 'en': NEW['en'][1], 'src': src}, {'type': 'p', 'fr': NEW['fr'][2], 'en': NEW['en'][2]}]
rp.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n', 'utf-8')
print('OK : page d’ensemble FR/EN, search-detail FR/EN, search-index, runtime v43e corrigés')
