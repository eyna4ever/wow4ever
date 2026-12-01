#!/bin/bash
# V49.1 elite-refonte — paquet COMPLET de la refonte (étapes 02–12) sur la base
# actuellement en production : elite-06 + positions forever-db (jeton header 491e16,
# design 491e07, commit feature/elite-positions-prod 8074762a1).
# Après application : header/design 491e21, densités, forum thématisé, outils, armurerie
# (drapeau éteint), données Atlas forever-db conservées (VER 491e16).
# W491_SANS_ECUSSONS=1 : désactive l'injection panorama/écussons/logo-w (droits à vérifier).
# Défaut : art actuel conservé (ELITE_HEADER_ART = true). Ne pas trancher sans Oui.
# W491_EXPECT_OLD peut forcer/vérifier l'id exact de release (ex. releases/YYYYMMDDTHHMMSS).
# Ne touche pas Caddyfile, CSP, Raveforge, sitemap, robots.
# L'existence de l'env est vérifiée : le fichier n'est jamais lu.
# W491_TEST=1 : dry-run (sauvegarde + nouvelle release, pas de bascule ni de restart).
# W491_RETRY=1 si un rollback est déjà là.
# NE PAS télécharger depuis GitHub : ce paquet n'est pas uploadé. Placer l'archive dans $W491_ROOT/root/.
set -euo pipefail
say(){ printf '%s\n' "$*"; }
die(){
  say "ERREUR: $*"
  if [ -n "${NEWREL:-}" ] && [ -d "$NEWREL" ] && [ -n "${APP:-}" ]; then
    cur=$(readlink "$APP/current" 2>/dev/null || true)
    if [ "$cur" != "releases/$(basename "$NEWREL")" ]; then
      rm -rf "$NEWREL"
      say "   répertoire temporaire $NEWREL supprimé (site en ligne inchangé)."
    fi
  fi
  exit 1
}
NEWREL=
R="${W491_ROOT:-}"
TS=$(date +%Y%m%dT%H%M%S)
NAME=wow4ever-wiki-v491-elite-refonte.tar.gz
SUM=e062f56af7b48c50b748d63d85c15be0bfb9d0a07497200b7dcf1cdd16eb8682
V491FP=b516f1f3fafab8340b33a0e7655e1b246480c530411fdd798ea6fe3961685015
V491FP_SANS=a04cc318d74a7a31cac6d9cb26ab2e75ad2ed23be4b644ee6a928e76fd0c11d8
URL="${W491_URL:-}"
CF="${W491_CADDYFILE:-$R/etc/caddy/Caddyfile}"
ENVF=$R/etc/wow4ever-community.env
DB=$R/var/lib/wow4ever-community/community.sqlite3
APP=$R/srv/wow4ever-app
BK=$R/root/wow4ever-backup-v491-elite-refonte-$TS
RBS=$R/root/wow4ever-rollback-v491-elite-refonte.sh
SVC=wow4ever-community.service
ART_FLAG=true
EXPECT_FP=$V491FP
if [ -n "${W491_SANS_ECUSSONS:-}" ]; then
  ART_FLAG=false
  EXPECT_FP=$V491FP_SANS
fi

mkdir -p "$R/root"; umask 022

say "1/7 Vérifications"
[ -n "${W491_TEST:-}" ] || [ "$(id -u)" = 0 ] || die "à lancer en root."
for c in python3 curl tar sha256sum find gzip; do command -v "$c" >/dev/null || die "$c introuvable."; done
[ -f "$CF" ] && [ -f "$ENVF" ] || die "$CF ou $ENVF introuvable."   # existence seulement : .env jamais lu
[ -L "$APP/current" ] || die "$APP/current n'est pas un lien symbolique."
OLD=$(readlink "$APP/current"); OLDREL=$(cd "$APP" && cd "$OLD" && pwd -P)
case "$OLD" in releases/*) ;; *) die "cible inattendue pour current : $OLD";; esac
[ -f "$OLDREL/community/app.py" ] && [ -d "$OLDREL/wiki" ] || die "release actuelle incomplète ($OLD)."
HDR="$OLDREL/wiki/wk-header.js"
IDX="$OLDREL/wiki/fr/index.html"
[ -f "$HDR" ] && [ -f "$IDX" ] || die "wiki de $OLD incomplet."
if grep -q 'wk-header.js?v=491e21' "$IDX" && grep -q 'wk-design.css?v=491e21' "$IDX"; then
  die "la refonte (jetons 491e21) est déjà présente dans $OLD : rien modifié."
fi
if ! grep -q 'wk-header.js?v=491e16' "$IDX"; then
  die "la release en ligne est $OLD mais le jeton header 491e16 (prod actuelle, positions forever-db) est absent de fr/index.html. Ce paquet s'applique uniquement sur elite-06 + positions 491e16. Rien modifié."
fi
if ! grep -q 'wk-design.css?v=491e07' "$IDX"; then
  die "la release en ligne ($OLD) n'a pas wk-design.css?v=491e07 (base elite-06 attendue). Rien modifié."
fi
if ! grep -q 'midFromIndexId' "$HDR" || ! [ -f "$OLDREL/wiki/assets/atlas/positions-forever-491e16/index.json" ]; then
  die "positions forever-db 491e16 absentes de $OLD : ce paquet attend la prod actuelle (positions déjà en ligne). Rien modifié."
fi
if grep -q 'wk-density.js' "$IDX"; then
  die "la release en ligne ($OLD) contient déjà wk-density.js : base inattendue. Rien modifié."
fi
if [ -n "${W491_EXPECT_OLD:-}" ] && [ "$OLD" != "$W491_EXPECT_OLD" ]; then
  die "la release en ligne est $OLD (W491_EXPECT_OLD=$W491_EXPECT_OLD) : rien modifié."
fi
OLD_TS=${OLD#releases/}
if [ -e "$RBS" ]; then
  if [ -n "${W491_RETRY:-}" ]; then
    mv "$RBS" "$RBS.avant-$TS"
    say "   W491_RETRY=1 : $RBS déplacé vers $RBS.avant-$TS (current toujours $OLD)."
  else
    die "$RBS existe déjà (ELITE-REFONTE déjà tentée ?) : rien modifié. Pour relancer : W491_RETRY=1."
  fi
fi
[ -n "${W491_TEST:-}" ] || [ -f "$DB" ] || die "base $DB introuvable : rien modifié."
say "   base détectée via current : $OLD (elite-06 + positions 491e16). Retour arrière vers cette release. Rien modifié pour l'instant."
if [ -n "${W491_SANS_ECUSSONS:-}" ]; then
  say "   W491_SANS_ECUSSONS=1 : l'art d'en-tête (écussons/panorama/logo-w) sera désactivé après extraction."
fi
if [ -n "${W491_RETRY:-}" ]; then
  for d in "$APP/releases/"[0-9]*; do
    [ -d "$d" ] || continue
    base=$(basename "$d")
    case "$base" in *.incomplet-*) continue;; esac
    [ "releases/$base" = "$OLD" ] && continue
    [ "releases/$base" = "$(readlink "$APP/current")" ] && continue
    [ "$base" \> "$OLD_TS" ] || continue
    mv "$d" "$d.incomplet-$TS"
    say "   leftover releases/$base renamed to $base.incomplet-$TS"
  done
fi

say "2/7 Archive + SHA-256"
TMP=$R/root/$NAME
if [ -f "$TMP" ] && echo "$SUM  $TMP" | sha256sum -c - >/dev/null 2>&1; then say "   archive déjà présente, empreinte conforme"
else
  [ -n "$URL" ] || die "archive absente de $TMP et W491_URL non défini. Ce paquet n'est pas sur la release GitHub : copier l'archive en $TMP."
  curl -fsSL --retry 6 --retry-all-errors --retry-delay 3 -o "$TMP" "$URL" || die "téléchargement impossible ($URL)."
  echo "$SUM  $TMP" | sha256sum -c - >/dev/null 2>&1 || die "SHA-256 de l'archive incorrect."
fi
LIST=$(tar -tzf "$TMP")
# A-Z autorisé (LICENSE-DATA déjà en prod ; chemins wiki, tests/baseline, community templates/static/app.py).
grep -vqE '^(wiki/[A-Za-z0-9./_-]+|tests/wiki-baseline\.json|community/app\.py|community/static/[A-Za-z0-9./_-]+|community/templates/[A-Za-z0-9./_-]+)$' <<<"$LIST" && die "archive : fichier inattendu."
grep -qE '(^/|(^|/)\.\.(/|$))' <<<"$LIST" && die "archive : chemin dangereux."
TV=$(tar -tvzf "$TMP"); ! grep -qvE '^-' <<<"$TV" || die "archive : lien, dossier ou fichier spécial."
[ "$(wc -l <<<"$LIST")" = 6343 ] || die "archive : 6343 fichiers attendus (obtenu $(wc -l <<<"$LIST"))."

say "3/7 Sauvegardes ($BK) — vérifiée restaurable avant toute application"
mkdir -p "$BK"; chmod 700 "$BK"
tar -C "$OLDREL" --exclude=./.venv --exclude='__pycache__' -czf "$BK/release-$OLD_TS.tar.gz" .
echo "$OLD" > "$BK/current.target"
echo "elite-06+positions-491e16" > "$BK/base.label"
echo "491e16" > "$BK/base.token"
cp -a "$CF" "$BK/Caddyfile"
if [ -z "${W491_TEST:-}" ]; then
  python3 - "$DB" "$BK/community.sqlite3" <<'PYSQL' || die "sauvegarde de la base impossible."
import sqlite3,sys
src=sqlite3.connect(f'file:{sys.argv[1]}?mode=ro',uri=True); dst=sqlite3.connect(sys.argv[2])
src.backup(dst); dst.close(); src.close()
PYSQL
  chmod 600 "$BK/community.sqlite3"
fi
BKLIST=$(tar -tzf "$BK/release-$OLD_TS.tar.gz") || die "sauvegarde de la release illisible."
grep -qx './community/app.py' <<<"$BKLIST" && grep -qx './wiki/index.html' <<<"$BKLIST" || die "sauvegarde de la release incomplète."
gzip -t "$BK/release-$OLD_TS.tar.gz" || die "sauvegarde : gzip -t a échoué."
CHK=$BK/restore-check
rm -rf "$CHK"; mkdir -p "$CHK"
tar -C "$CHK" -xzf "$BK/release-$OLD_TS.tar.gz" ./community/app.py ./wiki/wk-header.js ./wiki/fr/index.html || die "sauvegarde : extraction témoin impossible."
[ -s "$CHK/community/app.py" ] && [ -s "$CHK/wiki/wk-header.js" ] && [ -s "$CHK/wiki/fr/index.html" ] || die "sauvegarde : fichiers témoins vides."
grep -q 'wk-header.js?v=491e16' "$CHK/wiki/fr/index.html" || die "sauvegarde : jeton positions 491e16 absent du témoin restauré."
rm -rf "$CHK"
say "   sauvegarde restaurable vérifiée (gzip -t, liste, extraction témoin app.py + header + accueil 491e16)."

say "4/7 Nouvelle release (copie de $OLD + ELITE-REFONTE)"
NEWREL=$APP/releases/$TS
if [ -e "$NEWREL" ]; then
  mv "$NEWREL" "$NEWREL.incomplet-$TS"
  say "   $NEWREL existait déjà, renommé en $NEWREL.incomplet-$TS"
fi
mkdir -p "$NEWREL"
cp -a "$OLDREL"/. "$NEWREL/"
rm -rf "$NEWREL/.venv"
if [ -e "$OLDREL/.venv" ]; then ln -s "$OLDREL/.venv" "$NEWREL/.venv"; fi
tar -xzf "$TMP" -C "$NEWREL" --no-same-owner
if [ -n "${W491_SANS_ECUSSONS:-}" ]; then
  python3 - "$NEWREL/wiki/wk-header.js" <<'PYART' || die "impossible d'appliquer ELITE_HEADER_ART = false."
from pathlib import Path
import sys
p=Path(sys.argv[1])
t=p.read_text(encoding='utf-8')
old="const ELITE_HEADER_ART = true;"
new="const ELITE_HEADER_ART = false;"
if old not in t:
    raise SystemExit('constante ELITE_HEADER_ART = true introuvable')
p.write_text(t.replace(old,new,1), encoding='utf-8')
PYART
  say "   drapeau d'art : ELITE_HEADER_ART = false"
fi
python3 - "$NEWREL" "$EXPECT_FP" "$ART_FLAG" <<'PYFP' || die "la nouvelle release n'a pas l'empreinte wiki ELITE-REFONTE attendue."
import hashlib,json,sys
from pathlib import Path
new,fp,art=Path(sys.argv[1]),sys.argv[2],sys.argv[3]
H=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
b=json.loads((new/'tests/wiki-baseline.json').read_text('utf-8'))
# Si sans écussons, le baseline embarqué décrit l'art activé : on substitue le hash du header.
files_expected=dict(b['files'])
hdr=new/'wiki/wk-header.js'
if art=='false':
    files_expected['wk-header.js']=H(hdr)
    lines='\n'.join(f'{k}\t{files_expected[k]}' for k in sorted(files_expected))+'\n'
    fp_calc=hashlib.sha256(lines.encode()).hexdigest()
    assert fp_calc==fp, fp_calc
else:
    assert b['tarball_sha256']==fp, b['tarball_sha256']
    files_expected=b['files']
    fp_calc=fp
w=new/'wiki'
files={str(p.relative_to(w)) for p in w.rglob('*') if p.is_file()}
assert files==set(files_expected), sorted(files^set(files_expected))[:8]
bad=[k for k in sorted(files) if H(w/k)!=files_expected[k]]
assert not bad, bad[:8]
fp2=hashlib.sha256(('\n'.join(f'{k}\t{files_expected[k]}' for k in sorted(files))+'\n').encode()).hexdigest()
assert fp2==fp, fp2
html=[f for f in files if f.endswith('.html')]
assert len(html)==6304, len(html)
assert (w/'sitemap.xml').is_file() and (w/'robots.txt').is_file(), 'sitemap/robots missing'
for rel in ('fr/encyclopedie/index.html','en/encyclopedia/index.html','fr/index.html','en/index.html'):
    t=(w/rel).read_text('utf-8')
    assert 'wk-header.js?v=491e21' in t and 'wk-design.css?v=491e21' in t, rel
home_t=(w/'fr/index.html').read_text('utf-8')
assert 'wk-density.js' in home_t
src=(w/'fr/sources-et-licences/index.html').read_text('utf-8')
assert 'name="robots" content="noindex,nofollow"' in src
assert 'foreverfraddons/forever-db' in src
assert 'Positions de l’Atlas (forever-db)' in src
en=(w/'en/sources-and-licences/index.html').read_text('utf-8')
assert 'name="robots" content="noindex,nofollow"' in en
assert 'foreverfraddons/forever-db' in en
home=(w/'fr/index.html').read_text('utf-8')
assert 'wk-count">1032' in home and 'wk-count">1899' in home
hdr_t=hdr.read_text('utf-8')
assert f'const ELITE_HEADER_ART = {art}' in hdr_t
assert "searchAsset('search-index.json')" in hdr_t
assert "searchAsset(`search-detail-${lang}.json`)" in hdr_t
assert 'onSearchResultClick' in hdr_t and 'cbox.addEventListener' in hdr_t
assert "wk-atlas.mjs?v=491e21" in hdr_t
assert 'position non documentée' in hdr_t
assert 'midFromIndexId' in hdr_t and 'retargetToAtlas' in hdr_t
assert "wk-search-positions.css?v=491e16" in hdr_t
assert '<style' not in hdr_t
assert "SEARCH_V = '491e08'" in hdr_t
cat=(w/'wk-search-catalog.mjs').read_text('utf-8')
assert "const TOKEN = '491e07'" in cat
assert 'ATLAS_FOCUS_TYPES' in cat and 'buildAtlasHref' in cat
atlas=(w/'wk-atlas.mjs').read_text('utf-8')
assert "const VER = '491e16'" in atlas
assert 'applySearchFocus' in atlas
assert 'positions-forever-491e16/index.json' in atlas
assert "Source : forever-db (GPL-3.0)." in atlas
assert 'positions-491e15' not in atlas
assert "wk-map.js?v=491e21" in atlas
assert not (w/'assets/atlas/positions-491e15.json').is_file()
assert (w/'assets/atlas/positions-forever-491e16/index.json').is_file()
assert (w/'assets/atlas/positions-forever-491e16/LICENSE-DATA.txt').is_file()
assert (w/'assets/carte/1454/fr/r1-c1.webp').is_file()
arm=(w/'fr/guides/armurerie/index.html').read_text('utf-8')
assert 'noindex,nofollow' in arm
flag=json.loads((w/'wk-armory-flag.json').read_text('utf-8'))
assert flag.get('enabled') is False
sm=(w/'sitemap.xml').read_text('utf-8')
assert '/fr/guides/armurerie/' not in sm and '/en/guides/armory/' not in sm
app=(new/'community/app.py').read_text('utf-8')
assert "'wk-elite-shell.js'" in app and "'wk-search-positions.css'" in app
assert (new/'community/static/wk-forum.css').is_file()
print('ok')
PYFP
[ -n "${W491_TEST:-}" ] || chown -R root:root "$NEWREL"
chmod -R u=rwX,go=rX "$NEWREL"

say "5/7 Script de retour arrière"
cat > "$RBS" <<RB
# Retour arrière V49.1 elite-refonte -> release $OLD (elite-06 + positions 491e16). Caddyfile et schéma non modifiés.
# Sauvegarde : $BK
set -euo pipefail
[ -d $APP/$OLD/wiki ] && [ -f $APP/$OLD/community/app.py ] || { echo "ERREUR: $APP/$OLD absent ou incomplet"; exit 1; }
ln -sfn $OLD $APP/current.rb && mv -Tf $APP/current.rb $APP/current
if [ -z "\${W491_TEST:-}" ]; then systemctl restart $SVC; fi
echo WOW4EVER_ROLLBACK_V491_ELITE_REFONTE_DONE
RB
chmod 700 "$RBS"
cp -a "$RBS" "$BK/wow4ever-rollback-v491-elite-refonte.sh"

say "6/7 Bascule du lien current"
if [ -z "${W491_TEST:-}" ]; then
  ln -sfn "releases/$TS" "$APP/current.new" && mv -Tf "$APP/current.new" "$APP/current"
  systemctl restart "$SVC"
  say "   current -> releases/$TS"
else
  say "   W491_TEST=1 : pas de bascule ni de redémarrage (nouvelle release préparée dans $NEWREL)"
fi

say "7/7 Terminé"
echo V491_ELITE_REFONTE_READY
say "Sauvegardes : $BK"
say "Retour arrière : bash $RBS  (-> $OLD, elite-06 + positions 491e16)"
say "Caddyfile, CSP, Raveforge, sitemap, robots : inchangés."
if [ -n "${W491_SANS_ECUSSONS:-}" ]; then
  say "Art d'en-tête : désactivé (W491_SANS_ECUSSONS=1)."
else
  say "Art d'en-tête : actif (défaut). Pour le désactiver, relancer avec W491_SANS_ECUSSONS=1 (après Oui de Mathieu)."
fi
