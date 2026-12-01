#!/bin/bash
# V49.1 elite-positions — positions forever-db (GPL-3.0) uniquement, sur la base elite-06.
# Jeton header/atlas ?v=491e16. Design et catalogue JSON restent en 491e07.
# Ne déploie PAS la refonte (étapes 02–07). Aucun pion communautaire.
# Base attendue : la release elite-06 en ligne (jeton 491e07), détectée via le symlink current.
# W491_EXPECT_OLD peut forcer/vérifier l'id exact (ex. releases/YYYYMMDDTHHMMSS).
# Ne touche pas Caddyfile, CSP, forum, Raveforge. Existence de l'env uniquement : jamais lu.
# W491_TEST=1 : dry-run. W491_RETRY=1 si un rollback est déjà là.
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
NAME=wow4ever-wiki-v491-elite-positions.tar.gz
SUM=e9240999b5a8554a492eec9d1b939e40fe03d83da95e914747846fb93058744d
V491FP=779f9bbc44a7407c2a32aa8c52e3e62eba7c9d61869a511c302f022a5330fd22
URL="${W491_URL:-}"
CF="${W491_CADDYFILE:-$R/etc/caddy/Caddyfile}"
ENVF=$R/etc/wow4ever-community.env
DB=$R/var/lib/wow4ever-community/community.sqlite3
APP=$R/srv/wow4ever-app
BK=$R/root/wow4ever-backup-v491-elite-positions-$TS
RBS=$R/root/wow4ever-rollback-v491-elite-positions.sh
SVC=wow4ever-community.service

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
if grep -q "SEARCH_V = '491e16'" "$HDR" || grep -q 'wk-header.js?v=491e16' "$IDX"; then
  die "elite-positions (jeton 491e16) déjà présent dans $OLD : rien modifié."
fi
if ! grep -q "SEARCH_V = '491e07'" "$HDR" || ! grep -q 'wk-header.js?v=491e07' "$IDX"; then
  die "la release en ligne est $OLD mais ce n'est pas elite-06 (jeton 491e07 attendu dans wk-header.js / fr/index.html). Attendre qu'elite-06 soit en ligne. Rien modifié."
fi
# Refonte non approuvée : refuser si la base en ligne n'est plus elite-06.
if grep -q 'wk-design.css?v=491e08' "$IDX" || grep -q 'wk-density.js' "$IDX"; then
  die "la release en ligne ($OLD) semble contenir la refonte (491e08 / wk-density) : ce paquet positions-seules ne doit pas s'appliquer dessus. Rien modifié."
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
    die "$RBS existe déjà (ELITE-POSITIONS déjà tentée ?) : rien modifié. Pour relancer : W491_RETRY=1."
  fi
fi
[ -n "${W491_TEST:-}" ] || [ -f "$DB" ] || die "base $DB introuvable : rien modifié."
say "   base détectée via current : $OLD (elite-06, jeton 491e07). Retour arrière vers cette release. Rien modifié pour l'instant."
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
  [ -n "$URL" ] || die "archive absente de $TMP et W491_URL non défini."
  curl -fsSL --retry 6 --retry-all-errors --retry-delay 3 -o "$TMP" "$URL" || die "téléchargement impossible ($URL)."
  echo "$SUM  $TMP" | sha256sum -c - >/dev/null 2>&1 || die "SHA-256 de l'archive incorrect."
fi
LIST=$(tar -tzf "$TMP")
# A-Z autorisé uniquement pour LICENSE-DATA.txt (crédit GPL). Pas de .. ni de chemin absolu.
grep -vqE '^(wiki/[A-Za-z0-9./_-]+|tests/wiki-baseline\.json)$' <<<"$LIST" && die "archive : fichier inattendu."
grep -qE '(^/|(^|/)\.\.(/|$))' <<<"$LIST" && die "archive : chemin dangereux."
TV=$(tar -tvzf "$TMP"); ! grep -qvE '^-' <<<"$TV" || die "archive : lien, dossier ou fichier spécial."
[ "$(wc -l <<<"$LIST")" = 6360 ] || die "archive : 6360 fichiers attendus (obtenu $(wc -l <<<"$LIST"))."

say "3/7 Sauvegardes ($BK) — vérifiée restaurable avant toute application"
mkdir -p "$BK"; chmod 700 "$BK"
tar -C "$OLDREL" --exclude=./.venv --exclude='__pycache__' -czf "$BK/release-$OLD_TS.tar.gz" .
echo "$OLD" > "$BK/current.target"
echo "elite-06" > "$BK/base.label"
echo "491e07" > "$BK/base.token"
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
# Vérification restaurable : extraire deux fichiers témoins dans un répertoire jetable.
CHK=$BK/restore-check
rm -rf "$CHK"; mkdir -p "$CHK"
tar -C "$CHK" -xzf "$BK/release-$OLD_TS.tar.gz" ./community/app.py ./wiki/wk-header.js ./wiki/fr/index.html || die "sauvegarde : extraction témoin impossible."
[ -s "$CHK/community/app.py" ] && [ -s "$CHK/wiki/wk-header.js" ] && [ -s "$CHK/wiki/fr/index.html" ] || die "sauvegarde : fichiers témoins vides."
grep -q 'wk-header.js?v=491e07' "$CHK/wiki/fr/index.html" || die "sauvegarde : jeton elite-06 absent du témoin restauré."
rm -rf "$CHK"
say "   sauvegarde restaurable vérifiée (gzip -t, liste, extraction témoin app.py + header + accueil 491e07)."

say "4/7 Nouvelle release (copie de $OLD + ELITE-POSITIONS)"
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
python3 - "$NEWREL" "$V491FP" <<'PYFP' || die "la nouvelle release n'a pas l'empreinte wiki ELITE-POSITIONS attendue."
import hashlib,json,sys
from pathlib import Path
new,fp=Path(sys.argv[1]),sys.argv[2]
H=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
b=json.loads((new/'tests/wiki-baseline.json').read_text('utf-8'))
assert b['tarball_sha256']==fp, b['tarball_sha256']
w=new/'wiki'
files={str(p.relative_to(w)) for p in w.rglob('*') if p.is_file()}
assert files==set(b['files']), sorted(files^set(b['files']))[:8]
bad=[k for k in sorted(files) if H(w/k)!=b['files'][k]]
assert not bad, bad[:8]
fp2=hashlib.sha256(('\n'.join(f'{k}\t{b["files"][k]}' for k in sorted(files))+'\n').encode()).hexdigest()
assert fp2==fp, fp2
html=[f for f in files if f.endswith('.html')]
assert len(html)==6301, len(html)
assert (w/'sitemap.xml').is_file() and (w/'robots.txt').is_file(), 'sitemap/robots missing'
for rel in ('fr/encyclopedie/index.html','en/encyclopedia/index.html','fr/index.html','en/index.html'):
    t=(w/rel).read_text('utf-8')
    assert 'wk-header.js?v=491e16' in t and 'wk-design.css?v=491e07' in t, rel
    assert '491e08' not in t and 'wk-density.js' not in t, rel
src=(w/'fr/sources-et-licences/index.html').read_text('utf-8')
assert 'name="robots" content="noindex,nofollow"' in src
assert 'foreverfraddons/forever-db' in src
assert 'Positions de l’Atlas (forever-db)' in src
assert 'wk-design.css?v=491e07' in src
en=(w/'en/sources-and-licences/index.html').read_text('utf-8')
assert 'name="robots" content="noindex,nofollow"' in en
assert 'foreverfraddons/forever-db' in en
home=(w/'fr/index.html').read_text('utf-8')
assert 'wk-count">1032' in home and 'wk-count">1899' in home
hdr=(w/'wk-header.js').read_text('utf-8')
assert "searchAsset('search-index.json')" in hdr
assert "searchAsset(`search-detail-${lang}.json`)" in hdr
assert "searchAsset('search-relations.json')" in hdr
assert "searchAsset('search-synonyms.json')" in hdr
assert 'onSearchResultClick' in hdr and 'cbox.addEventListener' in hdr
assert '!onAtlas' in hdr
assert "wk-atlas.mjs?v=491e16" in hdr
assert 'position non documentée' in hdr
assert 'midFromIndexId' in hdr and 'retargetToAtlas' in hdr
assert "wk-search-positions.css?v=491e16" in hdr
assert '<style' not in hdr
assert "SEARCH_V = '491e07'" in hdr
assert '491e08' not in hdr
cat=(w/'wk-search-catalog.mjs').read_text('utf-8')
assert "const TOKEN = '491e07'" in cat
assert "url.searchParams.set('v', TOKEN)" in cat
assert 'ATLAS_FOCUS_TYPES' in cat and 'buildAtlasHref' in cat
atlas=(w/'wk-atlas.mjs').read_text('utf-8')
assert "const VER = '491e16'" in atlas
assert 'showFocusFallback' in atlas
assert 'applySearchFocus' in atlas
assert 'positions-forever-491e16/index.json' in atlas
assert "Source : forever-db (GPL-3.0)." in atlas
assert 'positions-491e15' not in atlas
assert "params.get('m')" in atlas
assert "wk-map.js?v=491e07" in atlas
assert 'function setPossibleArea' in atlas and "tileDir = lang === 'fr'" in atlas
assert not (w/'assets/atlas/positions-491e15.json').is_file()
assert (w/'assets/atlas/positions-forever-491e16/index.json').is_file()
assert (w/'assets/atlas/positions-forever-491e16/LICENSE-DATA.txt').is_file()
assert (w/'assets/atlas/positions-forever-491e16/positions-forever-db.json.gz').is_file()
assert (w/'assets/carte/1454/fr/r1-c1.webp').is_file()
assert (w/'assets/carte/1411/fr/r1-c1.webp').is_file()
mp=(w/'wk-map.js').read_text('utf-8')
assert 'function pinName(' in mp and 'function pinNameEn(' in mp
assert 'Never invent a translation' in mp
import json as _json
ga=_json.loads((w/'assets/search/v49/ga.json').read_text('utf-8'))
gamon=next(r for r in ga['e'] if r[0]=='npc:6466')
assert 'fr/guides/atlas-mondial/?' in gamon[7] and 'z=orgrimmar' in gamon[7] and 'm=npc%3A6466' in gamon[7], gamon[7]
assert 'id="npc-6466"' in (w/'fr/zones/orgrimmar/index.html').read_text('utf-8')
print('ok')
PYFP
[ -n "${W491_TEST:-}" ] || chown -R root:root "$NEWREL"
chmod -R u=rwX,go=rX "$NEWREL"

say "5/7 Script de retour arrière"
cat > "$RBS" <<RB
# Retour arrière V49.1 elite-positions -> release $OLD (elite-06, jeton 491e07). Caddyfile et schéma non modifiés.
# Sauvegarde : $BK
set -euo pipefail
[ -d $APP/$OLD/wiki ] && [ -f $APP/$OLD/community/app.py ] || { echo "ERREUR: $APP/$OLD absent ou incomplet"; exit 1; }
ln -sfn $OLD $APP/current.rb && mv -Tf $APP/current.rb $APP/current
if [ -z "\${W491_TEST:-}" ]; then systemctl restart $SVC; fi
echo WOW4EVER_ROLLBACK_V491_ELITE_POSITIONS_DONE
RB
chmod 700 "$RBS"
cp -a "$RBS" "$BK/wow4ever-rollback-v491-elite-positions.sh"

say "6/7 Bascule du lien current"
if [ -z "${W491_TEST:-}" ]; then
  ln -sfn "releases/$TS" "$APP/current.new" && mv -Tf "$APP/current.new" "$APP/current"
  systemctl restart "$SVC"
  say "   current -> releases/$TS"
else
  say "   W491_TEST=1 : pas de bascule ni de redémarrage (nouvelle release préparée dans $NEWREL)"
fi

say "7/7 Terminé"
echo V491_ELITE_POSITIONS_READY
say "Sauvegardes : $BK"
say "Retour arrière : bash $RBS  (-> $OLD, elite-06, jeton 491e07)"
say "Caddyfile, CSP, forum, Raveforge : inchangés."
