#!/bin/bash
# Essais à blanc du paquet v45 (base v43e) dans une fausse racine (/tmp/w45-root), serveur local = vraie application Flask de la release pointée par current.
set -uo pipefail
P=/workspace/wowkipedia-v21-elite; D=$P/v45-test/v45-deploy; E=$P/v45-test/essais; FR=/tmp/w45-root
mkdir -p "$E"; rm -f "$E"/*.txt
STUB=/tmp/w45-stub; mkdir -p $STUB; printf '#!/bin/sh\necho "stub systemctl $*"\n' > $STUB/systemctl; chmod +x $STUB/systemctl
setup(){ # $1 = arbre de base
  rm -rf $FR; mkdir -p $FR/etc/caddy $FR/root $FR/srv/wow4ever-app/releases
  printf 'wowkipedia.com {\n  reverse_proxy 127.0.0.1:8014\n}\n' > $FR/etc/caddy/Caddyfile; : > $FR/etc/wow4ever-community.env
  cp -a "$1" $FR/srv/wow4ever-app/releases/20261128T203241; mkdir -p $FR/srv/wow4ever-app/releases/20261128T203241/.venv/bin
  printf '#!/bin/sh\n' > $FR/srv/wow4ever-app/releases/20261128T203241/.venv/bin/gunicorn; chmod +x $FR/srv/wow4ever-app/releases/20261128T203241/.venv/bin/gunicorn
  ln -sfn releases/20261128T203241 $FR/srv/wow4ever-app/current
}
ENV=(PATH=$STUB:$PATH W45_TEST=1 W45_ROOT=$FR W45_SCHEME=http W45_PORT=:8814 W45_RPORT=8814 W45_EXPECT_OLD=releases/20261128T203241 W45_URL=http://127.0.0.1:8816/wow4ever-wiki-v45.tar.gz)
( cd $D && exec python3 -m http.server 8816 --bind 127.0.0.1 >/tmp/w45-http.log 2>&1 ) & HTTP=$!
sim_start(){ ( cd $P/v42c-test/tests-recherche && exec /workspace/venv-v10/bin/python sim_server42c.py $FR/srv/wow4ever-app 8814 >>$E/sim.log 2>&1 ) & SIM=$!; sleep 3; }
sim_stop(){ kill $SIM 2>/dev/null; wait $SIM 2>/dev/null; }
cur(){ echo "   [current -> $(readlink $FR/srv/wow4ever-app/current)]"; }
sleep 1
# 0) simulateur absent : contrôles après bascule en échec -> retour arrière automatique
setup $P/v43e-test/tree
env "${ENV[@]}" W45_TEST_POST=1 bash $D/update-v45.sh > $E/essai0-simulateur-absent-retour-arriere.txt 2>&1; echo "code $? $(cur)" >> $E/essai0-simulateur-absent-retour-arriere.txt
# 1) succès (contrôles après bascule contre la vraie application)
setup $P/v43e-test/tree; sim_start
env "${ENV[@]}" W45_TEST_POST=1 bash $D/update-v45.sh > $E/essai1-succes.txt 2>&1; echo "code $? $(cur)" >> $E/essai1-succes.txt
# 2) relance : refus (déjà tentée)
env "${ENV[@]}" W45_TEST_POST=1 bash $D/update-v45.sh > $E/essai2-refus-deja-tentee.txt 2>&1; echo "code $? $(cur)" >> $E/essai2-refus-deja-tentee.txt
# 3) retour arrière manuel
( PATH=$STUB:$PATH bash $FR/root/wow4ever-rollback-v45.sh ) > $E/essai3-rollback.txt 2>&1; echo "code $? $(cur)" >> $E/essai3-rollback.txt
# 4) échec simulé après bascule -> retour arrière automatique
rm -f $FR/root/wow4ever-rollback-v45.sh
env "${ENV[@]}" W45_TEST_POST=1 W45_TEST_FAIL=1 bash $D/update-v45.sh > $E/essai4-echec-simule.txt 2>&1; echo "code $? $(cur)" >> $E/essai4-echec-simule.txt
sim_stop
# 5) SHA-256 faux
setup $P/v43e-test/tree; head -c 1000 /dev/urandom > $FR/root/wow4ever-wiki-v45.tar.gz
env "${ENV[@]}" W45_URL=http://127.0.0.1:8816/LIRE-MOI.txt bash $D/update-v45.sh > $E/essai5-sha-faux.txt 2>&1; echo "code $? $(cur)" >> $E/essai5-sha-faux.txt
# 6) base v43d (pas la v43e) : refus
setup $P/v43d-test/tree
env "${ENV[@]}" bash $D/update-v45.sh > $E/essai6-refus-base-v43d.txt 2>&1; echo "code $? $(cur)" >> $E/essai6-refus-base-v43d.txt
# 6b) release en ligne différente de releases/20261128T203241 : refus
setup $P/v43e-test/tree
env "${ENV[@]}" W45_EXPECT_OLD=releases/20261128T999999 bash $D/update-v45.sh > $E/essai6b-refus-release-inattendue.txt 2>&1; echo "code $? $(cur)" >> $E/essai6b-refus-release-inattendue.txt
# 6c) release en ligne dont un fichier du wiki diffère de l'empreinte v43e : refus
setup $P/v43e-test/tree; echo '<!-- altéré -->' >> $FR/srv/wow4ever-app/releases/20261128T203241/wiki/fr/index.html
env "${ENV[@]}" bash $D/update-v45.sh > $E/essai6c-refus-wiki-altere.txt 2>&1; echo "code $? $(cur)" >> $E/essai6c-refus-wiki-altere.txt
# 6d) v45 déjà en ligne : refus
setup $P/v45-test/tree
env "${ENV[@]}" bash $D/update-v45.sh > $E/essai6d-refus-v45-deja-en-ligne.txt 2>&1; echo "code $? $(cur)" >> $E/essai6d-refus-v45-deja-en-ligne.txt
# 7) sans W45_TEST et pas root : refus
setup $P/v43e-test/tree
env PATH=$STUB:$PATH W45_ROOT=$FR bash $D/update-v45.sh > $E/essai7-refus-non-root.txt 2>&1; echo "code $? $(cur)" >> $E/essai7-refus-non-root.txt
kill $HTTP 2>/dev/null
for f in $E/essai*.txt; do echo "== $(basename $f)"; cat $f; done
