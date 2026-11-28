#!/usr/bin/env python3
"""v45 (2026-11-28) : prépare v45-test/v45-deploy (archive delta v43e -> v45 + update-v45.sh dérivé de update-v43e.sh + rollback + d45.sh + nc/w.sh).
Exige la v43e en ligne (wiki 835af0fd…, reconnue par empreintes, nom de release non figé) et y revient en cas d'échec. Aucun déploiement."""
import hashlib, json, re, shutil, tarfile, io, gzip, time
from pathlib import Path
R = Path('/workspace/wowkipedia-v21-elite'); A = R / 'v43e-test/tree'; B = R / 'v45-test/tree'; D = R / 'v45-test/v45-deploy'; NC = R / 'v45-test/nc'
S = R / 'v43e-test/v43e-deploy/update-v43e.sh'
H = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
L = lambda r: {str(p.relative_to(r)) for p in r.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
fa, fb = L(A), L(B)
NEWF = ['wiki/search-relations.json', 'wiki/search-synonyms.json']
assert fb - fa == set(NEWF) and fa <= fb
ch = sorted(k for k in fa if H(A / k) != H(B / k))
EXPECT = ['community/app.py', 'tests/test_community.py', 'tests/wiki-baseline.json', 'wiki/ui-core.mjs', 'wiki/v2.css', 'wiki/wk-header.js']
assert ch == EXPECT, ch
pack = sorted(ch + NEWF)
assert len(pack) == 8
if D.exists(): shutil.rmtree(D)
D.mkdir(parents=True)
arc = D / 'wow4ever-wiki-v45.tar.gz'; MT = int(time.time()); raw = io.BytesIO()
with tarfile.open(fileobj=raw, mode='w', format=tarfile.GNU_FORMAT) as t:
    for k in pack:
        data = (B / k).read_bytes(); ti = tarfile.TarInfo(k); ti.size = len(data); ti.mode = 0o644; ti.mtime = MT; ti.uid = ti.gid = 0; ti.uname = ti.gname = 'root'
        t.addfile(ti, io.BytesIO(data))
with open(arc, 'wb') as f:
    with gzip.GzipFile(fileobj=f, mode='wb', mtime=0, filename='') as g: g.write(raw.getvalue())
SUM = H(arc)
V43E = json.loads((A / 'tests/wiki-baseline.json').read_text())['tarball_sha256']; assert V43E == '835af0fd99af661d9b81b93021bba231df4fe2f15e926e9e6fdfe893e2ae3a71'
V45 = json.loads((B / 'tests/wiki-baseline.json').read_text())['tarball_sha256']
APP0 = H(A / 'community/app.py'); assert APP0 == 'd159df252913b0c569c644e1dfccaddfadb4e3ec2ba468a1f097cc38dc1bbda9'
APP1 = H(B / 'community/app.py')
CSS0, JS0, UI0 = (H(A / f'wiki/{n}') for n in ('v2.css', 'wk-header.js', 'ui-core.mjs'))
CSS1, JS1, UI1, SYN1, REL1 = (H(B / f'wiki/{n}') for n in ('v2.css', 'wk-header.js', 'ui-core.mjs', 'search-synonyms.json', 'search-relations.json'))
assert (CSS0, JS0, UI0) == ('0ca08088faae203de08fc9ced2c21d4f8c5333d4210789c0a3c45d56668c1630', '0003a3490c92d0c4ec6b8bd9298658181c9640de0e7c5741159af1550be9a414', '4416a7dd51928e5267b3118312246b238bf27a2086c99e92322500deb1a73f67')
s = S.read_text()
def rp(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (c, n, a[:140]); s = s.replace(a, b)
# 1) renommages génériques : v43e (ancien paquet) -> v45 ; v43d (base de la v43e) -> v43e (base en ligne)
for x, y in (('W43E_', 'W45_'), ('wow4ever-wiki-v43e', 'wow4ever-wiki-v45'), ('wow4ever-v43e-', 'wow4ever-v45-'), ('rollback-v43e', 'rollback-v45'),
             ('ROLLBACK_V43E', 'ROLLBACK_V45'), ('UPDATE_V43E', 'UPDATE_V45'), ('V43ETAR', 'V45TAR'), ('V43DTAR_', 'V43ETAR_'), ('APP43E', 'APP45')):
    assert x in s, x; s = s.replace(x, y)
s = re.sub(r'\bv43e\b', 'v45', s); s = re.sub(r'\bv43d\b', 'v43e', s)
# 2) en-tête
head_end = s.index('set -eEuo pipefail')
s = '''#!/bin/bash
# update-v45.sh : Wowkipedia v43e -> v45 (préparé le 28 novembre 2026, Europe/Paris), sur le « Déploie directement » de Mathieu (t439u).
#   V45 « recherche intelligente » (branche search/v45-mm3, bba2d54) : fautes de frappe, classement par pertinence, synonymes FR/EN et abréviations (HV, BFD, AV, PNJ…),
#   puces de catégorie, « Fiches liées » issues des relations publiées. Fichiers : wiki/ui-core.mjs, wiki/wk-header.js, wiki/v2.css (modifiés),
#   wiki/search-synonyms.json et wiki/search-relations.json (ajoutés), community/app.py (liste blanche : +2 noms), tests/. Pages HTML, index de recherche, CSP,
#   Caddyfile, images, données : inchangés. 477 pages (aucune ajoutée) ; page Discord inchangée.
# A lancer en root : bash update-v45.sh   (journal détaillé dans /root/wow4ever-v45-*.log)
# Exige la v43e en ligne (reconnue par l'empreinte de ses 1940 fichiers : wiki 835af0fd99af661d9b81b93021bba231df4fe2f15e926e9e6fdfe893e2ae3a71) ; le nom du dossier de release n'est pas figé.
# Retour arrière automatique en cas d'échec ; manuel : bash /root/wow4ever-rollback-v45.sh (-> la release v43e en ligne avant la mise à jour).
# Archive : /root/wow4ever-wiki-v45.tar.gz si présente avec la bonne empreinte, sinon téléchargement depuis $W45_URL.
''' + s[head_end:]
rp('SUM=772116d097f0f12ab6e42e21dd76f7151f6cdd290760b2b23ca3987927fa7ab2', f'SUM={SUM}')
rp('V43ETAR_=5875d6be00b3d058195bd8000f0ea194b323ab5dfb78e8bb7eb91858421e8dd4', f'V43ETAR_={V43E}')
rp('V45TAR=835af0fd99af661d9b81b93021bba231df4fe2f15e926e9e6fdfe893e2ae3a71', f'V45TAR={V45}')
rp('APPSUM=d159df252913b0c569c644e1dfccaddfadb4e3ec2ba468a1f097cc38dc1bbda9', f'APPSUM={APP0}')
rp('APP45=d159df252913b0c569c644e1dfccaddfadb4e3ec2ba468a1f097cc38dc1bbda9', f'APP45={APP1}\nCSS45={CSS1}\nJS45={JS1}\nUI45={UI1}\nSYN45={SYN1}\nREL45={REL1}')
rp('RBLIST="43d 43b', 'RBLIST="43e 43d 43b')
rp('JS_PLACEHOLDER', '', 0) if False else None
# 3) archive : liste blanche élargie à community/app.py, 8 fichiers
rp("""grep -vqE '^(wiki/[a-z0-9./_-]+|tests/(test_community\\.py|wiki-baseline\\.json))$' <<<"$LIST" """.rstrip(),
   """grep -vqE '^(wiki/[a-z0-9./_-]+|community/app\\.py|tests/(test_community\\.py|wiki-baseline\\.json))$' <<<"$LIST" """.rstrip())
rp('[ "$(wc -l <<<"$LIST")" = 84 ] || die "archive : 84 fichiers attendus."', '[ "$(wc -l <<<"$LIST")" = 8 ] || die "archive : 8 fichiers attendus."')
rp('say "4/7 Nouvelle release (copie de $OLD + lot du 25 novembre et passe de célébration v45)"', 'say "4/7 Nouvelle release (copie de $OLD + recherche intelligente v45)"')
# 4) vérification de la nouvelle release (bloc python)
a = s.index('''python3 - "$NEWREL" "$OLDREL" "$V45TAR"'''); b = s.index('''say "   v45 : article Correctifs Forever''')
b_end = s.index('\n', b) + 1
block = r'''python3 - "$NEWREL" "$OLDREL" "$V45TAR" "$CHANGED" "$V43BCSS" "$V43BJS" "$V43BUI" "$APPSUM" "$CSS45" "$JS45" "$UI45" "$APP45" "$SYN45" "$REL45" <<'PY' || die "la nouvelle release ne diffère pas de la v43e par les seuls fichiers v45 attendus."
import hashlib,json,re,sys
from pathlib import Path
new,old,v45=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]
changed=set(sys.argv[4].split()); css0,js0,ui0,app0,css1,js1,ui1,app1,syn1,rel1=sys.argv[5:15]
H=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
L=lambda r: {str(p.relative_to(r)) for p in r.rglob('*') if p.is_file() and '__pycache__' not in p.parts and '.venv' not in p.parts}
NEW={'wiki/search-synonyms.json','wiki/search-relations.json'}
fn,fo=L(new),L(old)
assert fn==fo|NEW, sorted(fn^(fo|NEW))[:10]
diff={k for k in fo if H(old/k)!=H(new/k)}
assert diff|NEW==changed, (sorted(diff-changed)[:5], sorted(changed-diff-NEW)[:5])
OK={'wiki/ui-core.mjs','wiki/wk-header.js','wiki/v2.css','community/app.py','tests/test_community.py','tests/wiki-baseline.json'}
assert diff==OK, sorted(diff^OK)   # aucune page HTML, aucun index de recherche, rien d'autre
assert H(old/'wiki/v2.css')==css0 and H(old/'wiki/wk-header.js')==js0 and H(old/'wiki/ui-core.mjs')==ui0 and H(old/'community/app.py')==app0
assert H(new/'wiki/v2.css')==css1 and H(new/'wiki/wk-header.js')==js1 and H(new/'wiki/ui-core.mjs')==ui1 and H(new/'community/app.py')==app1
assert H(new/'wiki/search-synonyms.json')==syn1 and H(new/'wiki/search-relations.json')==rel1
for k in ('community/schema.sql','community/selfcheck.py','community/proxy.py','community/static/forum-v2.css','community/templates/base.html','community/templates/_v2_header.html','community/templates/_v2_footer.html','wiki/wk-map.js','wiki/wk-map.css','wiki/theme-wow.css','wiki/theme.js','wiki/search-index.json','wiki/search-detail-fr.json','wiki/search-detail-en.json'):
    if (old/k).is_file():
        assert H(new/k)==H(old/k), k
b=json.loads((new/'tests/wiki-baseline.json').read_text('utf-8')); assert b['tarball_sha256']==v45
w=new/'wiki'; files={str(p.relative_to(w)) for p in w.rglob('*') if p.is_file()}
assert files==set(b['files']), sorted(files^set(b['files']))[:5]
bad=[k for k in sorted(files) if H(w/k)!=b['files'][k]]; assert not bad, bad[:5]
fp=hashlib.sha256(('\n'.join(f'{k}\t{b["files"][k]}' for k in sorted(files))+'\n').encode()).hexdigest(); assert fp==v45, fp
html=[f for f in files if f.endswith('.html')]
assert len(html)==477 and not any('sitemap' in f for f in files)
for f in sorted(html):
    n=(w/f).read_text('utf-8')
    assert 'name="robots" content="noindex' in n, f
    assert not re.search(r'<script(?![^>]*(\bsrc="|type="application/json"))[^>]*>|<style|\sstyle="',n), f
for f in ('fr/actualites/le-discord-officiel-wow-portal-room-accueille-les-joueurs-forever/index.html','en/news/official-wow-portal-room-discord-welcomes-forever-players/index.html'):
    assert H(new/'wiki'/f)==H(old/'wiki'/f), f  # page Discord inchangée
for l in ('fr','en'):
    d=json.loads((w/f'search-detail-{l}.json').read_text('utf-8')); assert d['lang']==l and len(d['pages'])==221 and len(d['r'])>15000
si=json.loads((w/'search-index.json').read_text('utf-8')); ids={e['id'] for e in si['entries']}; assert len(ids)==221
syn=json.loads((w/'search-synonyms.json').read_text('utf-8')); assert syn['v']==1 and len(syn['groups'])==227
rel=json.loads((w/'search-relations.json').read_text('utf-8')); assert rel['v']==1 and len(rel['relations'])==208 and sum(len(x) for x in rel['relations'].values())==974
assert all(k in ids and all(t in ids for t in v) for k,v in rel['relations'].items())
jsn=(w/'wk-header.js').read_text('utf-8'); assert 'ui-core.mjs?v=45mm3' in jsn and 'search-relations.json' in jsn and 'search-synonyms.json' in jsn and 'ui-core.mjs?v=42c' not in jsn
print('pages_html_modifiees',len([k for k in diff if k.endswith('.html')]),'nouveaux_fichiers',len(NEW))
PY
say "   v45 : recherche intelligente (fautes de frappe, pertinence, synonymes FR/EN, puces de catégorie, fiches liées) : ui-core.mjs, wk-header.js, v2.css modifiés ; search-synonyms.json et search-relations.json ajoutés ; liste blanche de community/app.py +2 noms ; aucune page HTML ni index de recherche modifié ; CSP, Caddyfile, images inchangés"
'''
s = s[:a] + block + s[b_end:]
# 5) rollback : texte
rp("# N'écrase aucun rollback-v43e.sh, rollback-v43b.sh,", "# N'écrase aucun rollback-v43e.sh, rollback-v43d.sh, rollback-v43b.sh,")
rp('Caddyfile et schéma non modifiés par la v45.', 'Caddyfile et schéma non modifiés par la v45 (l\'application revient aussi à celle de la v43e avec la release).')
# 6) contrôles après bascule
rp('''for p in /search-detail-fr.json /search-detail-en.json /search-index.json /ui-core.mjs /wk-header.js; do''',
   '''for p in /search-detail-fr.json /search-detail-en.json /search-index.json /search-synonyms.json /search-relations.json /ui-core.mjs /wk-header.js; do''')
rp('''[ "$(code /search-detail-de.json $HOST)" = 404 ] || die "/search-detail-de.json devrait répondre 404."''',
   '''[ "$(code /search-detail-de.json $HOST)" = 404 ] || die "/search-detail-de.json devrait répondre 404."
[ "$(code /search-other.json $HOST)" = 404 ] || die "/search-other.json devrait répondre 404."
aux_ok /search-synonyms.json synonyms || die "search-synonyms.json illisible (JSON, version ou 227 groupes)."
aux_ok /search-relations.json relations || die "search-relations.json illisible (JSON, version, 208 fiches ou 974 liens)."
for p in /search-synonyms.json /search-relations.json; do hdr "$p" | grep -qi '^content-type: application/json' || die "$p n'est pas servi en application/json."; done''')
rp('''for p in '/wk-header.js?v=42c' '/ui-core.mjs?v=42c' '/v2.css?v=42c' ''', '''for p in '/wk-header.js?v=42c' '/ui-core.mjs?v=42c' '/ui-core.mjs?v=45mm3' '/v2.css?v=42c' ''')
rp('''HJ=$(get '/wk-header.js?v=42c'); grep -qF 'wk-search-inline' <<<"$HJ" && grep -qF "ui-core.mjs?v=42c" <<<"$HJ" || die "wk-header.js servi n'est pas celui de la v43e (inchangé en v45)."''',
   '''HJ=$(get '/wk-header.js?v=42c'); grep -qF 'wk-search-inline' <<<"$HJ" && grep -qF "ui-core.mjs?v=45mm3" <<<"$HJ" && grep -qF 'search-relations.json' <<<"$HJ" && grep -qF 'search-synonyms.json' <<<"$HJ" && ! grep -qF "ui-core.mjs?v=42c" <<<"$HJ" || die "wk-header.js servi n'est pas celui de la v45 (marqueur ui-core.mjs?v=45mm3)."
HU=$(get '/ui-core.mjs?v=45mm3'); grep -qF 'export function relatedSuggestions' <<<"$HU" && grep -qF 'export function attachRelations' <<<"$HU" && grep -qF 'export function foldSearch' <<<"$HU" || die "ui-core.mjs servi n'est pas celui de la v45."''')
rp('''HC=$(get '/v2.css?v=42c'); grep -qF '.wk-search-inline' <<<"$HC" || die "v2.css servie n'est pas celle de la v43e (inchangée en v45)."''',
   '''HC=$(get '/v2.css?v=42c'); grep -qF '.wk-search-inline' <<<"$HC" && grep -qF '.wk-related-chip' <<<"$HC" || die "v2.css servie n'est pas celle de la v45 (.wk-related-chip)."''')
rp('die "Durotar FR : carte ou quêtes v45 absentes."', 'die "Durotar FR : carte ou quêtes absentes."')
rp('die "Durotar EN : carte v45 absente."', 'die "Durotar EN : carte absente."')
# fonction aux_ok, après json_ok
rp('map_ok(){', r'''aux_ok(){
  local f="$R/root/wow4ever-v45-check-$2.json" n
  for n in $(seq 1 10); do
    if curl -fsS --compressed -m 60 "${RES[@]}" -o "$f" "$(U "$1")" && python3 - "$f" "$2" <<'PY'
import json,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
assert d.get('v')==1
if sys.argv[2]=='synonyms': assert len(d.get('groups',[]))==227
else: assert len(d.get('relations',{}))==208 and sum(len(x) for x in d['relations'].values())==974
PY
    then rm -f "$f"; return 0; fi
    sleep 2
  done
  rm -f "$f"; return 1
}
map_ok(){''')
print([l[:120] for l in s.split(chr(10)) if 'v43d' in l]); assert '1940' in s
(D / 'update-v45.sh').write_text(s)
# rollback autonome : le script le génère lui-même ; copie de référence
rb = s[s.index('cat > "$RBS" <<RB') :]
rb = rb[: rb.index('\nRB\n')]
U = 'https://github.com/eyna4ever/wow4ever/releases/download/deploy-v5-20261030'
UPD = H(D / 'update-v45.sh')
(D / 'rollback-v45.sh').write_text('''#!/bin/bash
# Référence : /root/wow4ever-rollback-v45.sh est généré PAR update-v45.sh (avec le nom exact de la release v43e en ligne). Ce fichier n'est qu'un modèle.
# Retour arrière v45 -> v43e : bash /root/wow4ever-rollback-v45.sh  (attendu : WOW4EVER_ROLLBACK_V45_DONE).
set -euo pipefail
OLD=releases/20261128T203241   # release v43e en ligne (à confirmer dans /root/wow4ever-v45-backup-*/current.target)
APP=/srv/wow4ever-app
[ -d $APP/$OLD/wiki ] && [ -f $APP/$OLD/community/selfcheck.py ] || { echo "ERREUR: $APP/$OLD absent ou incomplet"; exit 1; }
ln -sfn $OLD $APP/current.rb && mv -Tf $APP/current.rb $APP/current
systemctl restart wow4ever-community.service
echo WOW4EVER_ROLLBACK_V45_DONE
''')
(D / 'd45.sh').write_text(f"""# Commandes serveur v45 (28/11/2026) — base v43e en ligne (wiki {V43E[:12]}…). « Déploie directement » : Mathieu, t439u.
cd /root
curl -fsSLo u45.sh {U}/update-v45.sh
sha256sum u45.sh   # attendu : {UPD}
W45_URL={U}/wow4ever-wiki-v45.tar.gz bash u45.sh </dev/null >u45.log 2>&1; echo CODE $?
tail -n 15 u45.log
# attendu : update-v45.sh {UPD} ; archive {SUM} (vérifiée par le script)
# Succès : WOW4EVER_UPDATE_V45_DONE · Retour arrière manuel vers la v43e : bash /root/wow4ever-rollback-v45.sh (-> WOW4EVER_ROLLBACK_V45_DONE)
""")
(D / 'LIRE-MOI.txt').write_text(f"""Wowkipedia v45 — recherche intelligente (V45 MM1–MM3, branche search/v45-mm3 bba2d54) (28/11/2026, Europe/Paris).
Archive : {arc.name} sha256 {SUM} ({len(pack)} fichiers : 3 wiki modifiés (ui-core.mjs, wk-header.js, v2.css), 2 wiki ajoutés (search-synonyms.json, search-relations.json), community/app.py (liste blanche +2 noms), 2 tests ; 0 page HTML).
Empreinte wiki v45 : {V45} (base v43e : {V43E}). Application : {APP0} -> {APP1}.
Commandes : d45.sh. Retour arrière : bash /root/wow4ever-rollback-v45.sh (-> release v43e d'avant la mise à jour).
""")
json.dump({'archive_sha256': SUM, 'archive_bytes': arc.stat().st_size, 'update_v45_sh_sha256': UPD, 'wiki_v45': V45, 'wiki_v43e': V43E, 'files': pack,
           'new_files': NEWF, 'html_changed': 0, 'tar_mtime': MT, 'app_v43e': APP0, 'app_v45': APP1, 'sums': {'css': CSS1, 'js': JS1, 'ui': UI1, 'syn': SYN1, 'rel': REL1}},
          open(D / 'empreintes.json', 'w'), indent=1)
NC.mkdir(parents=True, exist_ok=True)
w = f'''#!/bin/bash
# v45 wrapper: close port, fetch, verify, run
ufw delete allow 8738 >/dev/null 2>&1 && echo "PORT 8738 FERME" || echo "PORT 8738: suppression regle echouee"
cd /root || exit 1
B={U}
curl -fsSLo /root/u45.sh "$B/update-v45.sh" || {{ echo "DL ECHEC"; exit 2; }}
S=$(sha256sum /root/u45.sh | cut -d' ' -f1)
if [ "$S" != "{UPD}" ]; then echo "SHA KO $S"; exit 3; fi
echo "SHA OK"
W45_URL="$B/wow4ever-wiki-v45.tar.gz" bash /root/u45.sh </dev/null >/root/u45.log 2>&1
C=$?
echo "CODE $C"
tail -n 12 /root/u45.log
echo FIN_V45
'''
(NC / 'w.sh').write_text(w)
shutil.copy2(R / 'v43e-test/nc/send.py', NC / 'send.py')
(D / 'SHA256SUMS').write_text(''.join(f'{H(D / n)}  {n}\n' for n in (arc.name, 'update-v45.sh', 'rollback-v45.sh', 'd45.sh', 'LIRE-MOI.txt', 'empreintes.json')))
print(json.dumps({'archive': SUM, 'size': arc.stat().st_size, 'files': pack, 'v45': V45, 'update': UPD, 'w.sh': H(NC / 'w.sh'), 'app1': APP1}, indent=1))
