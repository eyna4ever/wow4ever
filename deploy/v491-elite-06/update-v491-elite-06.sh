#!/bin/bash
# V49.1 elite-06 — noms français officiels/existants sur l'Atlas et les cartes de zone FR (jeton ?v=491e07).
# Base attendue : la release elite-05 en ligne (jeton 491e06), détectée via le symlink current.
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
NAME=wow4ever-wiki-v491-elite-06.tar.gz
SUM=332f47d24d4b39853a1565c991b233ebb16d94fee2428073c44d5126e15930f7
V491FP=d88eb2f2d8084a316fe806416196b6f000572ff45b4d4415e0eda038b66d1b46
URL="${W491_URL:-}"
CF="${W491_CADDYFILE:-$R/etc/caddy/Caddyfile}"
ENVF=$R/etc/wow4ever-community.env
DB=$R/var/lib/wow4ever-community/community.sqlite3
APP=$R/srv/wow4ever-app
BK=$R/root/wow4ever-backup-v491-elite-06-$TS
RBS=$R/root/wow4ever-rollback-v491-elite-06.sh
SVC=wow4ever-community.service

mkdir -p "$R/root"; umask 022

say "1/7 Vérifications"
[ -n "${W491_TEST:-}" ] || [ "$(id -u)" = 0 ] || die "à lancer en root."
for c in python3 curl tar sha256sum find; do command -v "$c" >/dev/null || die "$c introuvable."; done
[ -f "$CF" ] && [ -f "$ENVF" ] || die "$CF ou $ENVF introuvable."   # existence seulement : .env jamais lu
[ -L "$APP/current" ] || die "$APP/current n'est pas un lien symbolique."
OLD=$(readlink "$APP/current"); OLDREL=$(cd "$APP" && cd "$OLD" && pwd -P)
case "$OLD" in releases/*) ;; *) die "cible inattendue pour current : $OLD";; esac
[ -f "$OLDREL/community/app.py" ] && [ -d "$OLDREL/wiki" ] || die "release actuelle incomplète ($OLD)."
HDR="$OLDREL/wiki/wk-header.js"
IDX="$OLDREL/wiki/fr/index.html"
[ -f "$HDR" ] && [ -f "$IDX" ] || die "wiki de $OLD incomplet."
if grep -q "SEARCH_V = '491e07'" "$HDR" || grep -q 'wk-header.js?v=491e07' "$IDX"; then
  die "elite-06 (jeton 491e07) déjà présent dans $OLD : rien modifié."
fi
if ! grep -q "SEARCH_V = '491e06'" "$HDR" || ! grep -q 'wk-header.js?v=491e06' "$IDX"; then
  die "la release en ligne est $OLD mais ce n'est pas elite-05 (jeton 491e06 attendu dans wk-header.js / fr/index.html). Attendre qu'elite-05 soit en ligne. Rien modifié."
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
    die "$RBS existe déjà (ELITE06 déjà tentée ?) : rien modifié. Pour relancer : W491_RETRY=1."
  fi
fi
[ -n "${W491_TEST:-}" ] || [ -f "$DB" ] || die "base $DB introuvable : rien modifié."
say "   base détectée via current : $OLD (elite-05, jeton 491e06). Retour arrière vers cette release. Rien modifié pour l'instant."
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
grep -vqE '^(wiki/[a-z0-9./_-]+|tests/wiki-baseline\.json)$' <<<"$LIST" && die "archive : fichier inattendu."
grep -qE '(^/|(^|/)\.\.(/|$))' <<<"$LIST" && die "archive : chemin dangereux."
TV=$(tar -tvzf "$TMP"); ! grep -qvE '^-' <<<"$TV" || die "archive : lien, dossier ou fichier spécial."
[ "$(wc -l <<<"$LIST")" = 7323 ] || die "archive : 7323 fichiers attendus (obtenu $(wc -l <<<"$LIST"))."

say "3/7 Sauvegardes ($BK)"
mkdir -p "$BK"; chmod 700 "$BK"
tar -C "$OLDREL" --exclude=./.venv --exclude='__pycache__' -czf "$BK/release-$OLD_TS.tar.gz" .
echo "$OLD" > "$BK/current.target"
echo "elite-05" > "$BK/base.label"
echo "491e06" > "$BK/base.token"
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

say "4/7 Nouvelle release (copie de $OLD + ELITE06)"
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
python3 - "$NEWREL" "$V491FP" <<'PYFP' || die "la nouvelle release n'a pas l'empreinte wiki ELITE06 attendue."
import hashlib,json,sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse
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
    assert 'wk-header.js?v=491e07' in t and 'wk-design.css?v=491e07' in t, rel
    assert '491e06' not in t, rel
src=(w/'fr/sources-et-licences/index.html').read_text('utf-8')
assert 'name="robots" content="noindex,nofollow"' in src
home=(w/'fr/index.html').read_text('utf-8')
assert 'wk-count">1032' in home and 'wk-count">1899' in home
hdr=(w/'wk-header.js').read_text('utf-8')
assert "searchAsset('search-index.json')" in hdr
assert "searchAsset(`search-detail-${lang}.json`)" in hdr
assert "searchAsset('search-relations.json')" in hdr
assert "searchAsset('search-synonyms.json')" in hdr
assert 'onSearchResultClick' in hdr and 'cbox.addEventListener' in hdr
assert '!onAtlas' in hdr
assert "wk-atlas.mjs?v=491e07" in hdr
assert 'position non documentée' in hdr
cat=(w/'wk-search-catalog.mjs').read_text('utf-8')
assert "const TOKEN = '491e07'" in cat
assert "url.searchParams.set('v', TOKEN)" in cat
assert 'function npcHref' in cat
atlas=(w/'wk-atlas.mjs').read_text('utf-8')
assert "const VER = '491e07'" in atlas
assert 'showFocusFallback' in atlas
assert "params.get('m')" in atlas
assert "wk-map.js?v=491e07" in atlas
mp=(w/'wk-map.js').read_text('utf-8')
assert 'function pinName(' in mp and 'function pinNameEn(' in mp
assert 'Never invent a translation' in mp
import json as _json
ga=_json.loads((w/'assets/search/v49/ga.json').read_text('utf-8'))
gamon=next(r for r in ga['e'] if r[0]=='npc:6466')
assert 'fr/guides/atlas-mondial/?' in gamon[7] and 'z=orgrimmar' in gamon[7] and 'm=npc%3A6466' in gamon[7], gamon[7]
assert 'id="npc-6466"' in (w/'fr/zones/orgrimmar/index.html').read_text('utf-8')
search=_json.loads((w/'assets/atlas/search-v49.json').read_text('utf-8'))
by={m['id']: m['n'] for m in search['markers']}
assert by['object:1738']['fr']=='Documents du Syndicat'
zkey=next(k for k in by if k.endswith('les-tarides') or (by[k].get('en')=='The Barrens'))
assert by[zkey]['fr']=='Les Tarides'
pins=_json.loads((w/'assets/carte/1416/donnees.json').read_text('utf-8'))
hits=[p for p in pins['pins'] if p.get('n')=='Syndicate Documents']
assert hits and all(p.get('n_fr')=='Documents du Syndicat' for p in hits)
css=(w/'wk-map.css').read_text('utf-8')
assert '.wk-map-possible' in css and 'rgba(40,200,90,.35)' in css
assert 'function setPossibleArea' in atlas and "tileDir = lang === 'fr'" in atlas
assert (w/'assets/carte/1454/fr/r1-c1.webp').is_file()
assert (w/'assets/carte/1411/fr/r1-c1.webp').is_file()
print('ok')
print('ok')
PYFP
[ -n "${W491_TEST:-}" ] || chown -R root:root "$NEWREL"
chmod -R u=rwX,go=rX "$NEWREL"

say "5/7 Script de retour arrière"
cat > "$RBS" <<RB
# Retour arrière V49.1 elite-06 -> release $OLD (elite-05, jeton 491e06). Caddyfile et schéma non modifiés.
# Sauvegarde : $BK
set -euo pipefail
[ -d $APP/$OLD/wiki ] && [ -f $APP/$OLD/community/app.py ] || { echo "ERREUR: $APP/$OLD absent ou incomplet"; exit 1; }
ln -sfn $OLD $APP/current.rb && mv -Tf $APP/current.rb $APP/current
if [ -z "\${W491_TEST:-}" ]; then systemctl restart $SVC; fi
echo WOW4EVER_ROLLBACK_V491_ELITE06_DONE
RB
chmod 700 "$RBS"
cp -a "$RBS" "$BK/wow4ever-rollback-v491-elite-06.sh"

say "6/7 Bascule du lien current"
if [ -z "${W491_TEST:-}" ]; then
  ln -sfn "releases/$TS" "$APP/current.new" && mv -Tf "$APP/current.new" "$APP/current"
  systemctl restart "$SVC"
  say "   current -> releases/$TS"
else
  say "   W491_TEST=1 : pas de bascule ni de redémarrage (nouvelle release préparée dans $NEWREL)"
fi

say "7/7 Terminé"
echo V491_ELITE06_READY
say "Sauvegardes : $BK"
say "Retour arrière : bash $RBS  (-> $OLD, elite-05, jeton 491e06)"
say "Caddyfile, CSP, forum, Raveforge : inchangés."
