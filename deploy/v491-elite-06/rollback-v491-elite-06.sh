#!/bin/bash
# Modèle de retour arrière V49.1 ELITE06 -> la release elite-05 détectée à l'installation.
# Le script installé par update-v491-elite-06.sh (sur le serveur) est la référence :
# il pointe vers le chemin exact de la release sauvegardée (symlink current au moment du déploiement).
# Sans ce script installé, fournir W491_EXPECT_OLD=releases/<id> ou le fichier current.target d'une sauvegarde.
set -euo pipefail
R="${W491_ROOT:-}"
APP="${W491_APP:-$R/srv/wow4ever-app}"
SVC="${W491_SVC:-wow4ever-community.service}"
OLD="${W491_EXPECT_OLD:-}"
if [ -z "$OLD" ]; then
  # dernière sauvegarde elite-06 si elle existe
  last=$(ls -1d "$R/root/wow4ever-backup-v491-elite-06-"* 2>/dev/null | tail -n 1 || true)
  if [ -n "$last" ] && [ -f "$last/current.target" ]; then
    OLD=$(cat "$last/current.target")
  fi
fi
[ -n "$OLD" ] || { echo "ERREUR: W491_EXPECT_OLD ou sauvegarde current.target requis (base elite-05 détectée à l'update)"; exit 1; }
[ -d "$APP/$OLD/wiki" ] && [ -f "$APP/$OLD/community/app.py" ] || { echo "ERREUR: $APP/$OLD absent ou incomplet"; exit 1; }
ln -sfn "$OLD" "$APP/current.rb" && mv -Tf "$APP/current.rb" "$APP/current"
if [ -z "${W491_TEST:-}" ]; then systemctl restart "$SVC"; fi
echo WOW4EVER_ROLLBACK_V491_ELITE06_DONE
