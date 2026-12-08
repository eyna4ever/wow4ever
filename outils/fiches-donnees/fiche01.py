#!/usr/bin/env python3
"""Publie les noms FR de FICHE-01 sans changer les identifiants ni les URL."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import html
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urljoin, urlsplit


WIKI = Path(__file__).resolve().parents[2] / 'wiki'
SHEETS = 'fr/creatures'
ATLAS = 'assets/atlas/positions-forever-491e16'
ATLAS_NAMES = 'assets/atlas/fiche01-noms-fr.json'
SEARCH = 'assets/search'
PRIORITY = (5837, 1179)
H1 = re.compile(r'<h1\b[^>]*>(.*?)</h1>', re.DOTALL)
NPC = re.compile(r'^(?:npc|creature):(\d+)$')
SLUG = re.compile(r'^/fr/creatures/[^/]+-(\d+)/(?:index\.html)?$')
TOKEN = re.compile(r'<!--.*?-->|<script\b[^>]*>.*?</script\s*>|<[^>]+>|[^<]+', re.I | re.S)
ATTR = re.compile(r'''(\s)([\w:-]+)=(?P<quote>["'])(.*?)(?P=quote)''', re.S)
ZONE_NPC = re.compile(r'^/fr/zones/[^/]+/(?:index\.html)?$')
NPC_ANCHOR = re.compile(r'^npc-(\d+)$')
LABELS = {'title', 'alt', 'aria-label', 'data-name', 'data-title'}
FOLD = str.maketrans({'œ': 'oe', 'æ': 'ae', 'ß': 'ss', 'ø': 'o', 'ł': 'l', 'đ': 'd'})


@dataclass(frozen=True)
class Creature:
    page: Path
    english: str
    names: dict[str, set[str]]

    @property
    def french(self):
        return next(iter(self.names))

    @property
    def url(self):
        return '/' + self.page.parent.relative_to(WIKI).as_posix() + '/'


def load(path):
    return json.loads(path.read_bytes())


def encode(data, *, indent=None):
    options = {'indent': indent} if indent is not None else {'separators': (',', ':')}
    return json.dumps(data, ensure_ascii=False, **options) + '\n'


def source_names():
    result = defaultdict(lambda: defaultdict(set))
    for path in sorted(WIKI.glob('data/zones/*-bestiaire.json')):
        for npc in load(path)['npcs']:
            if name := (npc.get('name') or {}).get('fr'):
                result[int(npc['id'])][name.strip()].add(path.relative_to(WIKI).as_posix())
    for path in sorted((WIKI / ATLAS).glob('[0-9]*.json')):
        for key, npc in load(path)['entities'].items():
            match = NPC.fullmatch(key)
            if match and (name := (npc.get('name') or {}).get('fr')):
                result[int(match[1])][name.strip()].add(path.relative_to(WIKI).as_posix())
    return result


def heading(page):
    return html.unescape(H1.search(page.read_text(encoding='utf-8'))[1]).strip()


def inventory():
    names = source_names()
    same, eligible, conflicts = 0, {}, {}
    for page in sorted((WIKI / SHEETS).glob('*/index.html')):
        english_page = WIKI / 'en/creatures' / page.parent.name / page.name
        if not english_page.is_file():
            continue
        french, english = heading(page), heading(english_page)
        same += french == english
        match = SLUG.fullmatch('/' + page.parent.relative_to(WIKI).as_posix() + '/')
        if not match:
            continue
        npc_id = int(match[1])
        variants = {name: refs for name, refs in names[npc_id].items() if name and name != english}
        creature = Creature(page, english, variants)
        # Accept the translated heading too, so selecting the same IDs is idempotent.
        if len(variants) == 1 and french in {english, creature.french}:
            if npc_id in eligible:
                raise ValueError(f'Plusieurs fiches pour le PNJ {npc_id}')
            eligible[npc_id] = creature
        elif len(variants) > 1 and french == english:
            conflicts[npc_id] = creature
    return same, eligible, conflicts


def substitute(text, old, french, replacement):
    alternatives = sorted({old, french}, key=len, reverse=True)
    pattern = r'(?<!\w)(?:' + '|'.join(map(re.escape, alternatives)) + r')(?!\w)'
    return re.sub(pattern, lambda match: replacement if match[0] == old else match[0], text)


def replace_name(text, creature):
    return substitute(text, creature.english, creature.french, creature.french)


def replace_escaped(text, creature):
    decoded = html.unescape(text)
    if replace_name(decoded, creature) == decoded:
        return text
    old_spellings = (creature.english, html.escape(creature.english),
                     html.escape(creature.english, quote=False),
                     html.escape(creature.english).replace('&#x27;', '&#39;'),
                     html.escape(creature.english).replace('&#x27;', '&apos;'))
    escaped = html.escape(creature.french)
    for spelling in dict.fromkeys(old_spellings):
        text = substitute(text, spelling, escaped, escaped)
    return text


def attributes(tag):
    return {match[2].lower(): html.unescape(match[4]) for match in ATTR.finditer(tag)}


def change_label_attributes(tag, creature, labels=LABELS):
    def replace(match):
        if match[2].lower() not in labels:
            return match[0]
        return match[1] + match[2] + '=' + match[3] + replace_escaped(match[4], creature) + match[3]
    return ATTR.sub(replace, tag)


def translate_sheet(source, creature):
    def token(match):
        part = match[0]
        lower = part.lower()
        if lower.startswith('<!--'):
            return part
        if lower.startswith('<script'):
            opening, _, final = part.partition('>')
            if attributes(opening).get('type') != 'application/ld+json':
                return part
            closing = final.lower().rfind('</script')
            data = json.loads(final[:closing])

            def localize(value):
                if isinstance(value, dict):
                    return {k: replace_name(v, creature) if k in {'name', 'headline', 'description'}
                            and isinstance(v, str) else localize(v) for k, v in value.items()}
                if isinstance(value, list):
                    return [localize(v) for v in value]
                return value

            updated = localize(data)
            if data == updated:
                return part
            return opening + '>' + encode(updated).strip().replace('<', '\\u003c') + final[closing:]
        if lower.startswith('<meta'):
            key = attributes(part).get('property') or attributes(part).get('name')
            if key in {'description', 'og:title', 'og:description', 'og:image:alt', 'twitter:title', 'twitter:description'}:
                return change_label_attributes(part, creature, {'content'})
        return change_label_attributes(part, creature) if part.startswith('<') else replace_escaped(part, creature)
    return TOKEN.sub(token, source)


def target_id(href, base='/', *, zone_anchor=False):
    target = urlsplit(urljoin(base, href))
    if target.netloc not in {'', 'wowkipedia.com', 'www.wowkipedia.com'}:
        return None
    if match := SLUG.fullmatch(target.path):
        return int(match[1])
    if zone_anchor and ZONE_NPC.fullmatch(target.path) and (match := NPC_ANCHOR.fullmatch(target.fragment)):
        return int(match[1])
    return None


def translate_links(path, source, creatures):
    base = '/' + path.relative_to(WIKI).as_posix()

    def translated(opening, content, closing, creature):
        if creature is None:
            return opening + content + closing
        return change_label_attributes(opening, creature) + TOKEN.sub(
            lambda token: token[0] if token[0].startswith('<') else replace_escaped(token[0], creature), content
        ) + closing

    def anchor(match):
        opening, content, closing = match.groups()
        href = attributes(opening).get('href', '')
        npc_id = target_id(href, base, zone_anchor=True)
        return translated(opening, content, closing, creatures.get(npc_id))

    def row(match):
        opening, _, content, closing = match.groups()
        marker = NPC_ANCHOR.fullmatch(attributes(opening).get('id', ''))
        return translated(opening, content, closing, creatures.get(int(marker[1])) if marker else None)

    source = re.sub(r'(<a\b[^>]*>)(.*?)(</a\s*>)', anchor, source, flags=re.I | re.S)
    if base.startswith('/fr/zones/'):
        pattern = r'(<(li|tr)\b[^>]*\bid=["\']npc-\d+["\'][^>]*>)(.*?)(</\2\s*>)'
        source = re.sub(pattern, row, source, flags=re.I | re.S)
    return source



def chunk_key(name):
    folded = unicodedata.normalize('NFD', name.lower().translate(FOLD))
    folded = ''.join(char for char in folded if unicodedata.category(char) != 'Mn')
    folded = re.sub(r'[^\w+%]+|_+', ' ', folded).replace(' ', '')
    compact = re.sub(r'[^a-z0-9]+', '_', folded).strip('_')
    return compact[:2].ljust(2, '_') if compact else ''


def update_catalog(creatures, proposed):
    manifest_path = WIKI / SEARCH / 'catalog-v49.json'
    manifest = load(manifest_path)
    directory = WIKI / manifest['prefix']
    old = {key: load(directory / f'{key}.json') for key in manifest['chunks']}
    rows = {key: [] for key in old}
    additions = defaultdict(dict)
    linked = set()
    for key, chunk in old.items():
        for row in chunk['e']:
            match = NPC.fullmatch(row[0])
            npc_id = int(match[1]) if match else None
            creature = creatures.get(npc_id)
            if creature is None:
                rows[key].append(row)
                continue
            linked.add(npc_id)
            translated = [*row[:2], creature.french, *row[3:]]
            keys = {chunk_key(row[3]), chunk_key(creature.french)} - {''}
            if key in keys:
                rows[key].append(translated)
            for other in keys - {key}:
                additions[other][tuple(translated)] = translated
    for key, new in additions.items():
        existing = rows.setdefault(key, [])
        recorded = {tuple(row) for row in existing}
        existing.extend(row for identity, row in new.items() if identity not in recorded)
    for key, entries in sorted(rows.items()):
        if key in old and entries == old[key]['e']:
            continue
        entries.sort(key=lambda row: (row[3].lower(), row[0]))
        path = directory / f'{key}.json'
        content = encode({'v': manifest['version'], 'k': key, 'e': entries})
        proposed[path] = content
        payload = content.encode('utf-8')
        manifest['chunks'][key] = {'h': hashlib.sha256(payload).hexdigest()[:16], 'n': len(entries), 'b': len(payload)}
    missing = creatures.keys() - linked
    if missing:
        raise ValueError(f'Identifiants absents du catalogue v49 : {sorted(missing)}')
    manifest['chunks'] = dict(sorted(manifest['chunks'].items()))
    proposed[manifest_path] = encode(manifest, indent=1)


def update_indexes(creatures, proposed):
    path = WIKI / 'search-index.json'
    data = load(path)
    for entry in data['entries']:
        npc_id = target_id(entry.get('url', {}).get('fr', ''))
        if creature := creatures.get(npc_id):
            entry['title']['fr'] = creature.french
            if description := entry.get('description', {}).get('fr'):
                entry['description']['fr'] = replace_name(description, creature)
            text = entry.get('searchText')
            if isinstance(text, str):
                entry['searchText'] = {'en': text, 'fr': f'{creature.french} {text}'}
            elif isinstance(text, dict) and not text.get('fr', '').startswith(creature.french + ' '):
                text['fr'] = f"{creature.french} {text.get('fr', '')}".strip()
    proposed[path] = encode(data).rstrip('\n')

    path = WIKI / 'search-detail-fr.json'
    data = load(path)
    pages = [creatures.get(target_id(page[0], '/')) for page in data['pages']]
    for page, creature in zip(data['pages'], pages):
        if creature:
            page[1] = replace_name(page[1], creature)
    for row in data['r']:
        creature = pages[row[2]]
        if not creature and (match := re.fullmatch(r'npc-(\d+)', row[3])):
            creature = creatures.get(int(match[1]))
        if creature:
            row[0] = replace_name(row[0], creature)
    proposed[path] = encode(data).rstrip('\n')

    path = WIKI / 'search-synonyms.json'
    data = load(path)
    for group in data['groups']:
        match = re.fullmatch(r'forever-npc-(\d+)', group['from'])
        if match and (creature := creatures.get(int(match[1]))):
            folded = unicodedata.normalize('NFD', creature.french.lower().translate(FOLD))
            folded = ''.join(char for char in folded if unicodedata.category(char) != 'Mn')
            term = re.sub(r'[^\w]+', ' ', folded).strip()
            if term not in group['terms']:
                group['terms'].append(term)
    proposed[path] = encode(data)


def update_atlas_names(creatures, proposed):
    # Keep positioning and provenance untouched. Future lots extend this label index.
    path = WIKI / ATLAS_NAMES
    names = load(path) if path.exists() else {}
    names.update({f'npc:{npc_id}': creature.french for npc_id, creature in creatures.items()})
    proposed[path] = encode(dict(sorted(names.items(), key=lambda pair: int(pair[0].split(':')[1]))))


def plan(creatures):
    proposed = {}
    for creature in creatures.values():
        source = creature.page.read_text(encoding='utf-8')
        proposed[creature.page] = translate_sheet(source, creature)
    for page in (WIKI / 'fr').rglob('index.html'):
        source = proposed.get(page)
        if source is None:
            source = page.read_text(encoding='utf-8')
        if '/creatures/' in source or 'npc-' in source:
            updated = translate_links(page, source, creatures)
            if updated != source:
                proposed[page] = updated
    update_catalog(creatures, proposed)
    update_atlas_names(creatures, proposed)
    update_indexes(creatures, proposed)
    return {path: value for path, value in proposed.items()
            if not path.exists() or path.read_bytes() != value.encode('utf-8')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--ids', nargs='+', type=int, help='Identifiants publiés dans ce lot')
    choice.add_argument('--premiers', type=int, help='Préparer les premiers candidats par identifiant')
    parser.add_argument('--check', action='store_true', help='Calcule les changements sans écrire')
    args = parser.parse_args()
    same, eligible, conflicts = inventory()
    pending = {key for key, creature in eligible.items() if heading(creature.page) == creature.english}
    order = [key for key in PRIORITY if key in pending] + sorted(pending - set(PRIORITY))
    ids = args.ids if args.ids is not None else order[:args.premiers]
    if args.premiers is not None and not args.check:
        parser.error('utiliser --ids pour appliquer un lot stable')
    invalid = set(ids) - eligible.keys()
    if invalid:
        parser.error(f'identifiants hors périmètre : {sorted(invalid)}')
    selected = {npc_id: eligible[npc_id] for npc_id in ids}
    changes = plan(selected)
    if not args.check:
        for path, content in changes.items():
            path.write_text(content, encoding='utf-8')
    print(json.dumps({
        'fr_egale_en': same, 'candidats_sans_conflit': len(pending),
        'exclusions': {k: {n: sorted(refs) for n, refs in v.names.items()} for k, v in conflicts.items()},
        'lot': [{'id': k, 'en': v.english, 'fr': v.french, 'url': v.url,
                 'sources': sorted(v.names[v.french])} for k, v in selected.items()],
        'fichiers': sorted(path.relative_to(WIKI).as_posix() for path in changes),
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
