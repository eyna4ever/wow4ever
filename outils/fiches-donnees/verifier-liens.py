#!/usr/bin/env python3
"""Vérifie les ressources et pages internes publiées dans wiki/."""

from collections import Counter
from functools import lru_cache
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET


WIKI = Path(__file__).resolve().parents[2] / 'wiki'
HOSTS = {'', 'wowkipedia.com', 'www.wowkipedia.com'}
APP = {'community', 'account', 'auth', 'notifications', 'moderation', 'privacy', 'healthz'}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
        self.alternates = []
        self.lang = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'html':
            self.lang = attrs.get('lang')
        if name := attrs.get('id'):
            self.ids.add(name)
        if tag == 'a' and (name := attrs.get('name')):
            self.ids.add(name)
        for attr in ('href', 'src', 'data-loot-file'):
            if value := attrs.get(attr):
                self.links.append((attr, value))
        if (value := attrs.get('srcset')) and not value.strip().startswith('data:'):
            for candidate in re.split(r',\s*', value):
                if parts := candidate.split():
                    self.links.append(('srcset', parts[0]))
        if tag == 'link' and attrs.get('rel') == 'alternate' and attrs.get('hreflang') in {'fr', 'en'}:
            self.alternates.append((attrs['hreflang'], attrs.get('href', '')))


@lru_cache(maxsize=None)
def resolve(base, reference):
    url = urlsplit(urljoin(base, reference))
    if url.scheme not in {'', 'http', 'https'} or url.netloc not in HOSTS:
        return None
    path = unquote(url.path).strip('/')
    if path.split('/')[0] in APP:
        return None
    return path, unquote(url.fragment)


@lru_cache(maxsize=None)
def published(path):
    target = WIKI / path
    if target.is_dir():
        target /= 'index.html'
    if target.is_file() and target.resolve().is_relative_to(WIKI):
        return target.relative_to(WIKI).as_posix()
    return None


def main():
    pages = {}
    counts = Counter()
    errors = []
    missing_reciprocals = []
    zone_anchors = []
    for path in sorted(WIKI.rglob('*.html')):
        relative = path.relative_to(WIKI).as_posix()
        page = Page()
        page.feed(path.read_text(encoding='utf-8'))
        pages[relative] = (page.ids, page.lang, page.alternates)
        for attr, reference in page.links:
            target = resolve('/' + relative, reference)
            if not target:
                continue
            name, anchor = target
            if reference.startswith('#'):
                continue
            counts[attr] += 1
            destination = published(name)
            if not destination:
                errors.append(f'{relative} [{attr}] {reference}')
            elif attr == 'href' and anchor and re.match(r'^(fr|en)/zones/', destination):
                zone_anchors.append((relative, destination, anchor))
        resolve.cache_clear()
    catalog = json.loads((WIKI / 'assets/search/catalog-v49.json').read_bytes())
    for key in catalog['chunks']:
        shard = f'{catalog["prefix"]}{key}.json'
        payload = json.loads((WIKI / shard).read_bytes())
        for row in payload['e']:
            if not row[7]:
                continue
            target = resolve('/', row[7])
            if not target:
                continue
            name, anchor = target
            counts['catalogue'] += 1
            destination = published(name)
            if not destination:
                errors.append(f'{shard} [{row[0]}] {row[7]}')
            elif anchor and re.match(r'^(fr|en)/zones/', destination):
                zone_anchors.append((shard, destination, anchor))
    for relative, destination, anchor in zone_anchors:
        counts['zone_anchor'] += 1
        if destination not in pages or anchor not in pages[destination][0]:
            errors.append(f'{relative} [ancre] {destination}#{anchor}')
    for relative, (_, language, alternates) in pages.items():
        for lang, href in alternates:
            counts['hreflang'] += 1
            target = resolve('/' + relative, href)
            alternate = published(target[0]) if target else None
            if alternate not in pages or pages[alternate][1] != lang:
                errors.append(f'{relative} [hreflang={lang}] {href}')
            elif language in {'fr', 'en'} and (language, relative) not in {
                (back_lang, published(back[0]))
                for back_lang, back_href in pages[alternate][2]
                if (back := resolve('/' + alternate, back_href))
            }:
                missing_reciprocals.append(f'{relative} [hreflang retour] {href}')
    sitemap = ET.parse(WIKI / 'sitemap.xml')
    for entry in sitemap.findall('.//{*}loc'):
        counts['sitemap'] += 1
        target = resolve('/', entry.text or '')
        if not target or not published(target[0]):
            errors.append(f'sitemap.xml {entry.text}')
    primary = sum(counts[key] for key in ('href', 'src', 'srcset'))
    print(f'{len(pages)} pages, {primary} liens internes href/src/srcset, '
          f'{counts["data-loot-file"]} fichiers de butin, {counts["hreflang"]} hreflang, '
          f'{counts["sitemap"]} URL du sitemap, {counts["catalogue"]} cibles du catalogue, '
          f'{counts["zone_anchor"]} ancres de zone, '
          f'{len(errors)} liens cassés, {len(missing_reciprocals)} hreflang non réciproques.')
    for error in errors + missing_reciprocals:
        print(error)
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
