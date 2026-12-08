#!/usr/bin/env python3
"""Étape 23 : jeton de cache unique 491e38 (alphanumérique) pour les fichiers modifiés
par les lots A, B et le correctif Atlas : wk-site.css, wk-header.js, wk-search-catalog.mjs,
wk-atlas.mjs, wk-atlas-zone-data.mjs, et l'index de recherche (SEARCH_V).
Remplace aussi les jetons provisoires à tirets (fiche01-*, atlas-zone-v1).
Idempotent. --check : n'écrit rien, code 1 s'il reste quelque chose à changer."""
import re, sys
from pathlib import Path

NEW = '491e38'
WIKI = Path(__file__).resolve().parents[2] / 'wiki'
PROVISOIRES = r'(?:fiche01-cache-v1|fiche01-atlas-v1|fiche01-resultats-v1|atlas-zone-v1)'
RULES = [
    (re.compile(r'(wk-site\.css\?v=)(?:491e37|' + PROVISOIRES + r')'), r'\g<1>' + NEW),
    (re.compile(r'(wk-header\.js\?v=)(?:491e37|' + PROVISOIRES + r')'), r'\g<1>' + NEW),
    (re.compile(r'(wk-search-catalog\.mjs\?v=)' + PROVISOIRES), r'\g<1>' + NEW),
    (re.compile(r'(wk-atlas\.mjs\?v=)(?:491e37|' + PROVISOIRES + r')'), r'\g<1>' + NEW),
    (re.compile(r'(wk-atlas-zone-data\.mjs\?v=)' + PROVISOIRES), r'\g<1>' + NEW),
    (re.compile(r"(const SEARCH_V = ')" + PROVISOIRES + "'"), r"\g<1>" + NEW + "'"),
    (re.compile(r"(const TOKEN = ')" + PROVISOIRES + "'"), r"\g<1>" + NEW + "'"),
]

def main():
    check = '--check' in sys.argv
    changed = 0
    for p in sorted(list(WIKI.rglob('*.html')) + list(WIKI.glob('*.js')) + list(WIKI.glob('*.mjs'))):
        t = p.read_text('utf-8')
        n = t
        for rx, rep in RULES:
            n = rx.sub(rep, n)
        if n != t:
            changed += 1
            if not check:
                p.write_text(n, 'utf-8')
    left = []
    for p in list(WIKI.rglob('*.html')) + list(WIKI.glob('*.js')) + list(WIKI.glob('*.mjs')):
        if re.search(PROVISOIRES, p.read_text('utf-8')):
            left.append(str(p.relative_to(WIKI)))
    print(f'fichiers {"à modifier" if check else "modifiés"} : {changed} ; jetons provisoires restants : {len(left) if not check else "-"}')
    if check and changed:
        sys.exit(1)
    if not check and left:
        print('RESTE', left[:5]); sys.exit(2)

if __name__ == '__main__':
    main()
