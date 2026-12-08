# FICHE-01 — Noms français des créatures, lot A

- Base `feature/elite-22-css-unique` à `9756425f24a75d8e1baf5cc62c0f6d9cf54411ee`
- Branche `codex/fiche-01-noms-fr-creatures`
- Procédure `docs/elite-refonte/PROMPT-CODEX-FICHES.md`, lue sur `docs/inventaire-manquants` à `25398ad9aa`

108 fiches françaises et leurs entrées de recherche reprennent un nom rattaché au même identifiant de créature dans les sources du dépôt. Le lot commence par les deux exemples de la fiche, puis suit l’ordre numérique des identifiants. Il compte 188 fichiers, dont 184 modifiés sous `wiki/`, un test ajusté et trois fichiers créés.

## Résultats

| Indicateur | Avant | Après le lot A |
| --- | ---: | ---: |
| Créatures dont le titre FR est identique au titre EN | 1 019 | 911 |
| Titres FR corrigés dans le lot | 0 | 108 |
| Noms distincts et sans conflit à traiter | 537 | 429 |
| Identifiants écartés pour noms concurrents | 2 | 2 |
| Autres titres identiques hors de l’inventaire des 539 cas | 480 | 480 |

## Reproduction

`outils/fiches-donnees/fiche01.py` rapproche les fiches par identifiant de jeu et met à jour les éléments qui portent cet identifiant ou pointent vers leur URL. Il recalcule les fragments de recherche selon les préfixes des deux langues ainsi que leurs tailles et empreintes. L’index principal conserve les anciens termes comme mots-clés, y compris « Hogger » pour les recherches existantes.

Les fiches proviennent de `pipeline/scripts/generate-loot-sheets.py`, qui requiert le cache SQLite du butin. Le catalogue provient de `outils/v49/build_search_catalog.py`, qui requiert des données externes au clone. Le script de ce lot s’appuie sur les pages et données déjà versionnées.

```sh
python outils/fiches-donnees/fiche01.py --ids 5837 1179 61 79 99 100 436 448 466 471 472 503 506 573 594 596 616 619 623 624 625 626 678 679 680 709 710 723 730 731 763 771 871 873 875 877 879 947 1037 1051 1052 1053 1054 1060 1106 1112 1119 1132 1137 1140 1178 1180 1181 1183 1225 1260 1271 1364 1424 1531 1533 1552 1559 1725 1726 1788 1805 1827 1832 1834 1836 1837 1838 1839 1841 1842 1843 1844 1846 1847 1848 1851 1852 1885 1891 1892 1893 1894 1895 1896 1920 1936 1944 2060 2091 2166 2172 2175 2184 2186 2192 2254 2255 2256 2258 2283 2287 2304
python outils/fiches-donnees/fiche01.py --ids 5837 1179 61 79 99 100 436 448 466 471 472 503 506 573 594 596 616 619 623 624 625 626 678 679 680 709 710 723 730 731 763 771 871 873 875 877 879 947 1037 1051 1052 1053 1054 1060 1106 1112 1119 1132 1137 1140 1178 1180 1181 1183 1225 1260 1271 1364 1424 1531 1533 1552 1559 1725 1726 1788 1805 1827 1832 1834 1836 1837 1838 1839 1841 1842 1843 1844 1846 1847 1848 1851 1852 1885 1891 1892 1893 1894 1895 1896 1920 1936 1944 2060 2091 2166 2172 2175 2184 2186 2192 2254 2255 2256 2258 2283 2287 2304 --check
python outils/fiches-donnees/verifier-liens.py
```

`--check` n’écrit aucun fichier. Après application, il indique zéro changement pour les identifiants du lot.

## Sources et exclusions

Les chemins des sources dans la liste ci-dessous sont relatifs à `wiki/`. Les positions Atlas indiquent `forever-db` et `GPL-3.0`. Les pages Sources et licences publient déjà ces références en FR et EN.

| Identifiant | Noms concurrents | Sources |
| ---: | --- | --- |
| 5832 | Grondeterre / Donnerstampfer | `data/zones/les-tarides-bestiaire.json` · `assets/atlas/positions-forever-491e16/1413.json` |
| 10357 | Ressan le Harceleur / Ressan der Aufstachler | `data/zones/clairieres-de-tirisfal-bestiaire.json` · `assets/atlas/positions-forever-491e16/1420.json` |

Les anciennes lignes éditoriales qui n’ont ni identifiant numérique ni lien vers la fiche restent en place. Cela inclut la ligne « Mo’grosh Enforcer » du tableau de Loch Modan et les entrées historiques correspondantes dans `search-detail-fr.json`. Des navigateurs qui ont déjà mis les anciens fragments de recherche en cache peuvent continuer de les servir, puisque les versions des scripts de l’étape 22 sont conservées.

## Vérifications

La commande `python -m unittest discover -s tests/v491-design -t .` a exécuté 271 tests. Le passage sur le lot donne 267 succès, deux échecs et deux erreurs. Une assertion du catalogue comptait les occurrences dans les fragments de recherche, dont 12 PNJ répliqués pour l’indexation bilingue. Le test vérifie maintenant les 12 603 enregistrements et identifiants distincts. Les neuf tests de `test_elite05` passent à la relance. Le parcours de navigation de l’étape 20, interrompu pendant un changement de page, passe également à la relance isolée. Bilan combiné de 269 succès locaux, zéro expiration et deux tests de butin bloqués par l’absence du fichier hors dépôt `/workspace/loot-caches/forever-loot.sqlite`. Pour ces deux tests, Mathieu a autorisé l’utilisation du contrôle réussi de Koa sur le même commit de départ.

- 216 requêtes dans le module de recherche vérifiées, soit 108 noms français et 108 noms anglais.
- 6 316 pages, 693 043 références HTML internes, 5 818 fichiers de butin, 6 298 URL du sitemap, 21 671 cibles du catalogue et 9 768 ancres de zone contrôlées. Zéro lien cassé.
- Quatre renvois `hreflang` non réciproques existaient déjà sur la racine et les deux anciennes pages du podcast. Les 108 fiches conservent leurs liens réciproques et leurs URL.
- Structures HTML, classes, scripts, styles, CSP et pieds de page contrôlés sur les 108 fiches. Les pages anglaises, les valeurs « Non documenté », le butin et les sources ont été conservés.
- `git diff --check` propre. Aucun fichier `.env` lu. Aucun déploiement ni fusion.

## Identifiants modifiés

| ID | Nom anglais | Nom français publié | Sources dans `wiki/` |
| ---: | --- | --- | --- |
| 5837 | Stonearm | Bras-de-pierre | `data/zones/les-serres-rocheuses-bestiaire.json` · `data/zones/les-tarides-bestiaire.json` |
| 1179 | Mo'grosh Enforcer | Massacreur Mo'grosh | `data/zones/loch-modan-bestiaire.json` |
| 61 | Thuros Lightfingers | Thuros Doigts-agiles | `data/zones/foret-d-elwynn-bestiaire.json` · `data/zones/marche-de-l-ouest-bestiaire.json` |
| 79 | Narg the Taskmaster | Narg le Sous-chef | `data/zones/foret-d-elwynn-bestiaire.json` · `data/zones/marche-de-l-ouest-bestiaire.json` |
| 99 | Morgaine the Sly | Morgaine la rusée | `data/zones/foret-d-elwynn-bestiaire.json` |
| 100 | Gruff Swiftbite | Gruff Mord-vite | `data/zones/foret-d-elwynn-bestiaire.json` |
| 436 | Blackrock Shadowcaster | Exhalombre rochenoire | `data/zones/les-carmines-bestiaire.json` |
| 448 | Hogger | Lardeur | `data/zones/foret-d-elwynn-bestiaire.json` · `data/zones/marche-de-l-ouest-bestiaire.json` |
| 466 | General Marcus Jonathan | Général Marcus Jonathan | `data/zones/hurlevent-bestiaire.json` |
| 471 | Mother Fang | Mère Croc | `data/zones/foret-d-elwynn-bestiaire.json` |
| 472 | Fedfennel | Fenouillard | `data/zones/foret-d-elwynn-bestiaire.json` |
| 503 | Lord Malathrom | Seigneur Malathrom | `data/zones/bois-de-la-penombre-bestiaire.json` |
| 506 | Sergeant Brashclaw | Sergent Brashclaw | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 573 | Foe Reaper 4000 | Découpeur 4000 | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 594 | Defias Henchman | Malfrat défias | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 596 | Brainwashed Noble | Noble manipulé | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 616 | Chatter | Cliqueteuse | `data/zones/les-carmines-bestiaire.json` |
| 619 | Defias Conjurer | Adjuratrice défias | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 623 | Skeletal Miner | Mineur squelette | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 624 | Undead Excavator | Excavateur mort-vivant | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 625 | Undead Dynamiter | Dynamiteur mort-vivant | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 626 | Foreman Thistlenettle | Contremaître Crispechardon | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 678 | Mosh'Ogg Mauler | Mutileur Mosh'Ogg | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 679 | Mosh'Ogg Shaman | Chaman Mosh'Ogg | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 680 | Mosh'Ogg Lord | Seigneur Mosh'Ogg | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 709 | Mosh'Ogg Warmonger | Combattant Mosh'Ogg | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 710 | Mosh'Ogg Spellcrafter | Magicien Mosh'Ogg | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 723 | Mosh'Ogg Butcher | Boucher Mosh'Ogg | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 730 | Tethis | Téthis | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 731 | King Bangalash | Roi Bangalash | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 763 | Lost One Chieftain | Chef Perdu | `data/zones/marais-des-chagrins-bestiaire.json` |
| 771 | Commander Felstrom | Commandant Gangretrombe | `data/zones/bois-de-la-penombre-bestiaire.json` · `data/zones/marche-de-l-ouest-bestiaire.json` |
| 871 | Saltscale Warrior | Guerrier Selécaille | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 873 | Saltscale Oracle | Oracle Selécaille | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 875 | Saltscale Tide Lord | Seigneur des marées Selécaille | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 877 | Saltscale Forager | Fourrageur Selécaille | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 879 | Saltscale Hunter | Chasseur Selécaille | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 947 | Rohh the Silent | Rohh le silencieux | `data/zones/les-carmines-bestiaire.json` |
| 1037 | Dragonmaw Battlemaster | Maître de guerre Dragonmaw | `data/zones/les-paluns-bestiaire.json` |
| 1051 | Dark Iron Dwarf | Nain Sombrefer | `data/zones/les-paluns-bestiaire.json` |
| 1052 | Dark Iron Saboteur | Saboteur Sombrefer | `data/zones/hautes-terres-arathies-bestiaire.json` · `data/zones/les-paluns-bestiaire.json` |
| 1053 | Dark Iron Tunneler | Tunnelier Sombrefer | `data/zones/les-paluns-bestiaire.json` |
| 1054 | Dark Iron Demolitionist | Démolisseur Sombrefer | `data/zones/les-paluns-bestiaire.json` |
| 1060 | Mogh the Undying | Mogh l'Immortel | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 1106 | Lost One Cook | Cuisinier perdu | `data/zones/marais-des-chagrins-bestiaire.json` |
| 1112 | Leech Widow | Veuve sanguine | `data/zones/les-paluns-bestiaire.json` |
| 1119 | Hammerspine | Martelléchine | `data/zones/dun-morogh-bestiaire.json` |
| 1132 | Timber | Grumeux | `data/zones/dun-morogh-bestiaire.json` |
| 1137 | Edan the Howler | Edan le Hurleur | `data/zones/dun-morogh-bestiaire.json` |
| 1140 | Razormaw Matriarch | Matriarche tranchegueules | `data/zones/les-paluns-bestiaire.json` |
| 1178 | Mo'grosh Ogre | Ogre Mo'grosh | `data/zones/loch-modan-bestiaire.json` |
| 1180 | Mo'grosh Brute | Brute Mo'grosh | `data/zones/loch-modan-bestiaire.json` |
| 1181 | Mo'grosh Shaman | Chaman Mo'grosh | `data/zones/loch-modan-bestiaire.json` |
| 1183 | Mo'grosh Mystic | Mystique Mo'grosh | `data/zones/loch-modan-bestiaire.json` |
| 1225 | Ol' Sooty | Vieux Noiraud | `data/zones/loch-modan-bestiaire.json` |
| 1260 | Great Father Arctikus | Grand-père Arctikus | `data/zones/dun-morogh-bestiaire.json` |
| 1271 | Old Icebeard | Vieux Barbeglace | `data/zones/dun-morogh-bestiaire.json` |
| 1364 | Balgaras the Foul | Balgaras le Crasseux | `data/zones/les-paluns-bestiaire.json` |
| 1424 | Master Digger | Maître Terrassier | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 1531 | Lost Soul | Ame égarée | `data/zones/clairieres-de-tirisfal-bestiaire.json` |
| 1533 | Tormented Spirit | Esprit tourmenté | `data/zones/clairieres-de-tirisfal-bestiaire.json` |
| 1552 | Scale Belly | Ventrécaille | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 1559 | King Mukla | Roi Mukla | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 1725 | Defias Watchman | Sentinelle défias | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 1726 | Defias Magician | Magicien défias | `data/zones/marche-de-l-ouest-bestiaire.json` |
| 1788 | Skeletal Warlord | Chef de guerre Squelette | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1805 | Flesh Golem | Golem de chair | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1827 | Scarlet Sentinel | Sentinelle écarlate | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1832 | Scarlet Magus | Magus écarlate | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1834 | Scarlet Paladin | Paladin écarlate | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1836 | Scarlet Cavalier | Cavalier écarlate | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1837 | Scarlet Judge | Juge écarlate | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1838 | Scarlet Interrogator | Inquisiteur écarlate | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1839 | Scarlet High Clerist | Grand prêtre écarlate | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1841 | Scarlet Executioner | Bourreau écarlate | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1842 | Highlord Taelan Fordring | Généralissime Taelan Fordring | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1843 | Foreman Jerris | Contremaître Jerris | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1844 | Foreman Marcrid | Contremaître Marcrid | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1846 | High Protector Lorik | Haut Protecteur Lorik | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1847 | Foulmane | Vilcrin | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1848 | Lord Maldazzar | Seigneur Maldazzar | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1851 | The Husk | La Bogue | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1852 | Araj the Summoner | Araj l'Invocateur | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1885 | Scarlet Smith | Forgeron écarlate | `data/zones/maleterres-de-l-ouest-bestiaire.json` |
| 1891 | Pyrewood Watcher | Gardien de Bois-du-Bûcher | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 1892 | Moonrage Watcher | Gardien Ragelune | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 1893 | Moonrage Sentry | Sentinelle Ragelune | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 1894 | Pyrewood Sentry | Sentinelle de Bois-du-Bûcher | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 1895 | Pyrewood Elder | Ancien de Bois-du-Bûcher | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 1896 | Moonrage Elder | Ancien Ragelune | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 1920 | Dalaran Spellscribe | Copiste de Dalaran | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/foret-des-pins-argentes-bestiaire.json` · `data/zones/montagnes-d-alterac-bestiaire.json` |
| 1936 | Farmer Solliden | Fermier de Solliden | `data/zones/clairieres-de-tirisfal-bestiaire.json` |
| 1944 | Rot Hide Bruiser | Cogneur Poil-Putride | `data/zones/foret-des-pins-argentes-bestiaire.json` · `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2060 | Councilman Smithers | Conseiller Smithers | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 2091 | Chieftain Nek'rosh | Chef Nek'rosh | `data/zones/les-paluns-bestiaire.json` |
| 2166 | Oakenscowl | Froncechêne | `data/zones/teldrassil-bestiaire.json` |
| 2172 | Strider Clutchmother | Matriarche trotteuse | `data/zones/sombrivage-bestiaire.json` |
| 2175 | Shadowclaw | Ombregriffe | `data/zones/sombrivage-bestiaire.json` |
| 2184 | Lady Moongazer | Dame Moongazer | `data/zones/sombrivage-bestiaire.json` |
| 2186 | Carnivous the Breaker | Carnivous le Casseur | `data/zones/sombrivage-bestiaire.json` |
| 2192 | Firecaller Radison | Flamboyeur Radison | `data/zones/sombrivage-bestiaire.json` |
| 2254 | Crushridge Mauler | Mutileur Cassecrête | `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2255 | Crushridge Mage | Mage Cassecrête | `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2256 | Crushridge Enforcer | Massacreur Cassecrête | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2258 | Stone Fury | Furie-de-pierre | `data/zones/maleterres-de-l-ouest-bestiaire.json` · `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2283 | Ravenclaw Regent | Régent Ravenclaw | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 2287 | Crushridge Warmonger | Combattant Cassecrête | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2304 | Captain Ironhill | Capitaine Ironhill | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |

## Suivi : libellés de l’Atlas et retour à la recherche

L’Atlas réutilise les noms approuvés du lot via `wiki/assets/atlas/fiche01-noms-fr.json`, par identifiant de PNJ, sans modifier les coordonnées ni leurs sources. Les futurs lots complètent cet index par le même outil. En anglais, « Hogger » reste le nom affiché ; la recherche de l’Atlas reconnaît les deux noms.

Lorsqu’on ouvre un résultat dans le même onglet, la recherche est conservée dans l’entrée d’historique de la page source. La flèche Retour réaffiche les résultats et le terme saisi ; aucun stockage partagé entre onglets n’est utilisé.

## Suivi : résultats tactiles sur « Tout le wiki »

La limite de hauteur de la recherche modale s’appliquait aussi aux résultats intégrés à la page. Une liste longue débordait de son panneau et pouvait passer derrière les filtres. Sur le registre FR/EN, le panneau grandit maintenant avec les résultats ; la recherche modale et les filtres conservent leur comportement.
