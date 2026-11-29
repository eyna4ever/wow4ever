#!/bin/bash
# Essais à blanc du paquet v47 (base v46b, release 20261129T000425) dans une fausse racine (/tmp/w47-root). Serveur local = vraie application Flask de la release pointée par current.
set -uo pipefail
P=/workspace/wowkipedia-v21-elite; D=$P/v47-test/deploy; E=$P/v47-test/essais; FR=/tmp/w47-root
mkdir -p "$E"; rm -f "$E"/*.txt
STUB=/tmp/w47-stub; mkdir -p $STUB; printf '#!/bin/sh\necho "stub systemctl $*"\n' > $STUB/systemctl; chmod +x $STUB/systemctl
setup(){ # $1 = arbre de base
  rm -rf $FR; mkdir -p $FR/etc/caddy $FR/root $FR/srv/wow4ever-app/releases
  printf 'wowkipedia.com {\n  reverse_proxy 127.0.0.1:8014\n}\n' > $FR/etc/caddy/Caddyfile; : > $FR/etc/wow4ever-community.env
  cp -a "$1" $FR/srv/wow4ever-app/releases/20261129T000425; mkdir -p $FR/srv/wow4ever-app/releases/20261129T000425/.venv/bin
  printf '#!/bin/sh\n' > $FR/srv/wow4ever-app/releases/20261129T000425/.venv/bin/gunicorn; chmod +x $FR/srv/wow4ever-app/releases/20261129T000425/.venv/bin/gunicorn
  ln -sfn releases/20261129T000425 $FR/srv/wow4ever-app/current
}
ENV=(PATH=$STUB:$PATH W47_TEST=1 W47_ROOT=$FR W47_SCHEME=http W47_PORT=:8825 W47_RPORT=8825 W47_URL=http://127.0.0.1:8828/wow4ever-wiki-v47.tar.gz)
( cd $D && exec python3 -m http.server 8828 --bind 127.0.0.1 >/tmp/w47-http.log 2>&1 ) & HTTP=$!
sim_start(){ ( cd $P/v42c-test/tests-recherche && exec /workspace/venv-v10/bin/python sim_server42c.py $FR/srv/wow4ever-app 8825 >>$E/sim.log 2>&1 ) & SIM=$!; sleep 3; }
sim_stop(){ kill $SIM 2>/dev/null; wait $SIM 2>/dev/null; }
cur(){ echo "   [current -> $(readlink $FR/srv/wow4ever-app/current)]"; }
sleep 1
# 0) simulateur absent : contrôles après bascule en échec -> retour arrière automatique
setup $P/v46b-test/tree
env "${ENV[@]}" W47_TEST_POST=1 bash $D/update-v47.sh > $E/essai0-simulateur-absent-retour-arriere.txt 2>&1; echo "code $? $(cur)" >> $E/essai0-simulateur-absent-retour-arriere.txt
# 1) succès (contrôles après bascule contre la vraie application)
setup $P/v46b-test/tree; sim_start
env "${ENV[@]}" W47_TEST_POST=1 bash $D/update-v47.sh > $E/essai1-succes.txt 2>&1; echo "code $? $(cur)" >> $E/essai1-succes.txt
# 2) relance : refus (déjà tentée)
env "${ENV[@]}" W47_TEST_POST=1 bash $D/update-v47.sh > $E/essai2-refus-deja-tentee.txt 2>&1; echo "code $? $(cur)" >> $E/essai2-refus-deja-tentee.txt
# 3) retour arrière manuel
( PATH=$STUB:$PATH bash $FR/root/wow4ever-rollback-v47.sh ) > $E/essai3-rollback.txt 2>&1; echo "code $? $(cur)" >> $E/essai3-rollback.txt
# 4) échec simulé après bascule -> retour arrière automatique
rm -f $FR/root/wow4ever-rollback-v47.sh
env "${ENV[@]}" W47_TEST_POST=1 W47_TEST_FAIL=1 bash $D/update-v47.sh > $E/essai4-echec-simule.txt 2>&1; echo "code $? $(cur)" >> $E/essai4-echec-simule.txt
sim_stop
# 5) SHA-256 faux
setup $P/v46b-test/tree; head -c 1000 /dev/urandom > $FR/root/wow4ever-wiki-v47.tar.gz
env "${ENV[@]}" W47_URL=http://127.0.0.1:8828/LIRE-MOI.txt bash $D/update-v47.sh > $E/essai5-sha-faux.txt 2>&1; echo "code $? $(cur)" >> $E/essai5-sha-faux.txt
# 6) base v46 (pas la v46b) : refus
setup $P/v46-test/tree
# setup() always names the release 20261129T000425; for a v46 tree the fingerprint won't match V46BTAR
env "${ENV[@]}" bash $D/update-v47.sh > $E/essai6-refus-base-v46.txt 2>&1; echo "code $? $(cur)" >> $E/essai6-refus-base-v46.txt
# 6b) release en ligne différente de releases/20261129T000425 : refus
setup $P/v46b-test/tree
env "${ENV[@]}" W47_EXPECT_OLD=releases/20261129T999999 bash $D/update-v47.sh > $E/essai6b-refus-release-inattendue.txt 2>&1; echo "code $? $(cur)" >> $E/essai6b-refus-release-inattendue.txt
# 6c) release en ligne dont un fichier du wiki diffère de l'empreinte v46b : refus
setup $P/v46b-test/tree; echo '<!-- altéré -->' >> $FR/srv/wow4ever-app/releases/20261129T000425/wiki/fr/index.html
env "${ENV[@]}" bash $D/update-v47.sh > $E/essai6c-refus-wiki-altere.txt 2>&1; echo "code $? $(cur)" >> $E/essai6c-refus-wiki-altere.txt
# 6d) v47 déjà en ligne : refus
setup $P/v47-test/tree
env "${ENV[@]}" bash $D/update-v47.sh > $E/essai6d-refus-v47-deja-en-ligne.txt 2>&1; echo "code $? $(cur)" >> $E/essai6d-refus-v47-deja-en-ligne.txt
# 7) sans W47_TEST et pas root : refus
setup $P/v46b-test/tree
env PATH=$STUB:$PATH W47_ROOT=$FR bash $D/update-v47.sh > $E/essai7-refus-non-root.txt 2>&1; echo "code $? $(cur)" >> $E/essai7-refus-non-root.txt
kill $HTTP 2>/dev/null
for f in $E/essai*.txt; do echo "== $(basename $f)"; cat $f; echo; done
