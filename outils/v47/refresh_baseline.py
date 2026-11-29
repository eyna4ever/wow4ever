#!/usr/bin/env python3
"""Recalcule tests/wiki-baseline.json (empreinte = SHA-256 du manifeste trié « chemin\\tsha256\\n » des fichiers wiki/) et l'empreinte écrite dans tests/test_community.py."""
import hashlib, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; W = ROOT / 'wiki'
files = {str(p.relative_to(W)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(W.rglob('*')) if p.is_file()}
fp = hashlib.sha256(('\n'.join(f'{k}\t{files[k]}' for k in sorted(files)) + '\n').encode()).hexdigest()
b = json.loads((ROOT / 'tests/wiki-baseline.json').read_text())
old = b['tarball_sha256']
note = sys.argv[1] if len(sys.argv) > 1 else ''
if note and not b['source'].startswith(note): b['source'] = note + ' Précédent : ' + b['source']
b['tarball_sha256'], b['files'] = fp, files
(ROOT / 'tests/wiki-baseline.json').write_text(json.dumps(b, ensure_ascii=False, indent=1) + '\n')
t = (ROOT / 'tests/test_community.py').read_text()
t, n = re.subn(r"self\.assertEqual\(baseline\['tarball_sha256'\],'[0-9a-f]{64}'\)[^\n]*", f"self.assertEqual(baseline['tarball_sha256'],'{fp}')  # v47 MM1 ; précédent = {old}", t)
assert n == 1
(ROOT / 'tests/test_community.py').write_text(t)
print(len(files), 'fichiers', fp)
