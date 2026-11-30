#!/bin/bash
# Modèle de retour arrière V49.1 ELITE05 -> release 20261130T002812 (elite-04).
# Le script installé par update-v491-elite-05.sh (sur le serveur) est la référence :
# il pointe vers le chemin exact de la release sauvegardée.
set -euo pipefail
R="${W491_ROOT:-}"
APP="${W491_APP:-$R/srv/wow4ever-app}"
SVC="${W491_SVC:-wow4ever-community.service}"
OLD="${W491_EXPECT_OLD:-releases/20261130T002812}"
[ -d "$APP/$OLD/wiki" ] && [ -f "$APP/$OLD/community/app.py" ] || { echo "ERREUR: $APP/$OLD absent ou incomplet"; exit 1; }
ln -sfn "$OLD" "$APP/current.rb" && mv -Tf "$APP/current.rb" "$APP/current"
if [ -z "${W491_TEST:-}" ]; then systemctl restart "$SVC"; fi
echo WOW4EVER_ROLLBACK_V491_ELITE05_DONE
