#!/bin/bash
# V49.1 elite-05 — mise à jour depuis la release en ligne 20261130T002812 (elite-04).
# Jeton ?v=491e06. Clic PNJ avec zone → Atlas mondial (?z=&m=), fiche honnête, pas de pion inventé.
# Ne touche pas Caddyfile, CSP, forum schéma, Raveforge.
# W491_TEST=1 : dry-run (pas root, pas systemctl, pas de bascule). W491_RETRY=1 si un rollback est déjà là.
# W491_EXPECT_OLD pour surcharger l'id de release. Existence de l'env uniquement : jamais lu.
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
NAME=wow4ever-wiki-v491-elite-05.tar.gz
SUM=d6150d4b2130902837bccc68925dd781488749e354e253efc3421bcdcc4b528a
V491FP=76ac78fe432db046d8f2accb30c59a3a6a6a06dcdcd0e993f1b7e9c2d3c304f9
URL="${W491_URL:-}"
CF="${W491_CADDYFILE:-$R/etc/caddy/Caddyfile}"
ENVF=$R/etc/wow4ever-community.env
DB=$R/var/lib/wow4ever-community/community.sqlite3
APP=$R/srv/wow4ever-app
BK=$R/root/wow4ever-backup-v491-elite-05-$TS
RBS=$R/root/wow4ever-rollback-v491-elite-05.sh
SVC=wow4ever-community.service
EXPECT_OLD="${W491_EXPECT_OLD:-releases/20261130T002812}"

mkdir -p "$R/root"; umask 022

say "1/7 Vérifications"
[ -n "${W491_TEST:-}" ] || [ "$(id -u)" = 0 ] || die "à lancer en root."
for c in python3 curl tar sha256sum find; do command -v "$c" >/dev/null || die "$c introuvable."; done
[ -f "$CF" ] && [ -f "$ENVF" ] || die "$CF ou $ENVF introuvable."   # existence seulement : .env jamais lu
[ -L "$APP/current" ] || die "$APP/current n'est pas un lien symbolique."
OLD=$(readlink "$APP/current"); OLDREL=$(cd "$APP" && cd "$OLD" && pwd -P)
case "$OLD" in releases/*) ;; *) die "cible inattendue pour current : $OLD";; esac
[ "$OLD" = "$EXPECT_OLD" ] || die "la release en ligne est $OLD (attendu $EXPECT_OLD, 20261130T002812) : rien modifié."
[ -f "$OLDREL/community/app.py" ] && [ -d "$OLDREL/wiki" ] || die "release actuelle incomplète ($OLD)."
if [ -e "$RBS" ]; then
  if [ -n "${W491_RETRY:-}" ] && [ "$OLD" = "$EXPECT_OLD" ]; then
    mv "$RBS" "$RBS.avant-$TS"
    say "   W491_RETRY=1 : $RBS déplacé vers $RBS.avant-$TS (current toujours $OLD)."
  else
    die "$RBS existe déjà (ELITE05 déjà tentée ?) : rien modifié. Pour relancer : W491_RETRY=1."
  fi
fi
[ -n "${W491_TEST:-}" ] || [ -f "$DB" ] || die "base $DB introuvable : rien modifié."
say "   release en ligne reconnue : $OLD (sauvegarde prévue, rien modifié pour l'instant)"
if [ -n "${W491_RETRY:-}" ]; then
  expect_ts=${EXPECT_OLD#releases/}
  for d in "$APP/releases/"[0-9]*; do
    [ -d "$d" ] || continue
    base=$(basename "$d")
    case "$base" in *.incomplet-*) continue;; esac
    [ "releases/$base" = "$OLD" ] && continue
    [ "releases/$base" = "$(readlink "$APP/current")" ] && continue
    [ "$base" \> "$expect_ts" ] || continue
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
[ "$(wc -l <<<"$LIST")" = 6680 ] || die "archive : 6680 fichiers attendus (obtenu $(wc -l <<<"$LIST"))."

say "3/7 Sauvegardes ($BK)"
mkdir -p "$BK"; chmod 700 "$BK"
tar -C "$OLDREL" --exclude=./.venv --exclude='__pycache__' -czf "$BK/release-20261130T002812.tar.gz" .
echo "$OLD" > "$BK/current.target"
cp -a "$CF" "$BK/Caddyfile"
if [ -z "${W491_TEST:-}" ]; then
  python3 - "$DB" "$BK/community.sqlite3" <<'PYSQL' || die "sauvegarde de la base impossible."
import sqlite3,sys
src=sqlite3.connect(f'file:{sys.argv[1]}?mode=ro',uri=True); dst=sqlite3.connect(sys.argv[2])
src.backup(dst); dst.close(); src.close()
PYSQL
  chmod 600 "$BK/community.sqlite3"
fi
BKLIST=$(tar -tzf "$BK/release-20261130T002812.tar.gz") || die "sauvegarde de la release illisible."
grep -qx './community/app.py' <<<"$BKLIST" && grep -qx './wiki/index.html' <<<"$BKLIST" || die "sauvegarde de la release incomplète."

say "4/7 Nouvelle release (copie de $OLD + ELITE05)"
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
python3 - "$NEWREL" "$V491FP" <<'PYFP' || die "la nouvelle release n'a pas l'empreinte wiki ELITE05 attendue."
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
    assert 'wk-header.js?v=491e06' in t and 'wk-design.css?v=491e06' in t, rel
    assert '491e05' not in t, rel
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
assert "wk-atlas.mjs?v=491e06" in hdr
assert 'position non documentée' in hdr
cat=(w/'wk-search-catalog.mjs').read_text('utf-8')
assert "const TOKEN = '491e06'" in cat
assert "url.searchParams.set('v', TOKEN)" in cat
assert 'function npcHref' in cat
atlas=(w/'wk-atlas.mjs').read_text('utf-8')
assert "const VER = '491e06'" in atlas
assert 'showFocusFallback' in atlas
assert "params.get('m')" in atlas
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
# Retour arrière V49.1 elite-05 -> release $OLD (20261130T002812, elite-04). Caddyfile et schéma non modifiés.
# Sauvegarde : $BK
set -euo pipefail
[ -d $APP/$OLD/wiki ] && [ -f $APP/$OLD/community/app.py ] || { echo "ERREUR: $APP/$OLD absent ou incomplet"; exit 1; }
ln -sfn $OLD $APP/current.rb && mv -Tf $APP/current.rb $APP/current
if [ -z "\${W491_TEST:-}" ]; then systemctl restart $SVC; fi
echo WOW4EVER_ROLLBACK_V491_ELITE05_DONE
RB
chmod 700 "$RBS"
cp -a "$RBS" "$BK/wow4ever-rollback-v491-elite-05.sh"

say "6/7 Bascule du lien current"
if [ -z "${W491_TEST:-}" ]; then
  ln -sfn "releases/$TS" "$APP/current.new" && mv -Tf "$APP/current.new" "$APP/current"
  systemctl restart "$SVC"
  say "   current -> releases/$TS"
else
  say "   W491_TEST=1 : pas de bascule ni de redémarrage (nouvelle release préparée dans $NEWREL)"
fi

say "7/7 Terminé"
echo V491_ELITE05_READY
say "Sauvegardes : $BK"
say "Retour arrière : bash $RBS  (-> $OLD, 20261130T002812, elite-04)"
say "Caddyfile, CSP, forum, Raveforge : inchangés."
