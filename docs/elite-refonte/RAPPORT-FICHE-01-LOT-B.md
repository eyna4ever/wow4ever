# FICHE-01 — Noms français des créatures, lot B

- Base : PR #2, branche `codex/fiche-01-noms-fr-creatures`, commit `a9691fdae86a4a3e673419d0d0fbea80a058e27d`. Prérequis : lot A et ses correctifs.
- Branche séparée : `codex/fiche-01-noms-fr-creatures-lot-b`. Aucun changement à la PR #2 ni à la production.
- 108 fiches et noms de l’Atlas mis à jour avec le même identifiant dans les données déjà présentes, 187 fichiers générés, 321 candidats source restants dont quatre à valider avant réutilisation.
- Titres EN, slugs, butin, positions, et fichiers source inchangés. Versions des scripts et des feuilles de style conservées.
- Exclusion des deux conflits déjà identifiés : #5832 (Grondeterre / Donnerstampfer) et #10357 (Ressan le Harceleur / Ressan der Aufstachler).

## Noms réservés à une vérification manuelle

| ID | Libellé de la source | Pourquoi attendre |
| ---: | --- | --- |
| 2476 | Grand crocilisque du loch | Coquille probable dans le nom FR ; aucune correction inventée. |
| 2635 | Ancien crocilisque marin | Même doute orthographique que #2476. |
| 3532 | Artisan du cuir Ragelune | Nom identique à la forme Ragelune #3533, alors que le titre anglais mentionne Bois-du-Bûcher. |
| 5807 | Le Rake | Nom anglais conservé après l’article ; vérifier que le libellé est bien celui du jeu. |

## Reproduire

Réutilise `outils/fiches-donnees/fiche01.py` : les générateurs d’origine exigent des données hors dépôt. Les fragments sont regroupés par préfixe et leurs empreintes sont recalculées.

```sh
python outils/fiches-donnees/fiche01.py --ids 2344 2345 2346 2416 2417 2421 2452 2541 2558 2569 2570 2571 2583 2584 2585 2588 2590 2591 2597 2604 2606 2609 2641 2642 2643 2644 2645 2646 2647 2648 2681 2726 2738 2744 2745 2749 2751 2752 2757 2782 2850 2892 3056 3253 3270 3295 3528 3529 3530 3531 3533 3535 3652 3655 3735 3792 3985 4015 4030 4052 4056 4061 4064 4065 4132 4339 4364 4366 4370 4371 4380 4462 4464 4465 4468 4469 4499 4686 4687 4844 4845 4846 4851 4856 4872 5343 5345 5346 5347 5352 5354 5356 5357 5358 5359 5360 5361 5399 5466 5467 5469 5645 5646 5647 5760 5785 5786 5787
python outils/fiches-donnees/verifier-liens.py
```

Ajouter `--check` à la commande de génération après application : aucun changement restant.

## Vérifications ciblées

- 324 recherches dans l’index principal ; 216 dans le catalogue FR/EN ; 108 noms dans l’Atlas. Le catalogue est réactualisé avec un cache préexistant.
- Chromium : Brèchedent / Broken Tooth renvoie aux mêmes 9 positions en FR/EN et Retour restaure la recherche. Cinq parcours supplémentaires de non-régression « Tout le wiki » ont réussi. Mobile testé en simulation.
- Sources et licences : les pages FR et EN mentionnent forever-db et la GPL-3.0.
- Audit de liens : 6 316 pages, 693 043 liens internes, 21 765 cibles catalogue, 9 768 ancres de zone et 6 298 URL de sitemap ; 0 lien cassé. Quatre correspondances `hreflang` non réciproques déjà présentes (racine et anciennes pages du podcast).
- Suites historiques v49 : deux échecs Recherche et huit Atlas, exactement les mêmes qu’au commit de base. Le test du cache passe.
- Suite design : mêmes résultats que la base pour 264 tests exécutés en comparaison, y compris les échecs préexistants. Deux parcours globaux lents ont été contrôlés séparément : liens sur l’ensemble du wiki avec le vérificateur dédié et textes non documentés sur tous les fichiers modifiés avec l’assertion d’origine. Ce résultat n’est pas une CI verte et ne vaut pas autorisation de déployer.

## Identifiants et provenance

| ID | Nom anglais | Nom français | Sources versionnées dans `wiki/` |
| ---: | --- | --- | --- |
| 2344 | Dun Garok Mountaineer | Montagnard de Dun Garok | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2345 | Dun Garok Rifleman | Fusilier de Dun Garok | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2346 | Dun Garok Priest | Prêtre de Dun Garok | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2416 | Crushridge Plunderer | Pilleur Cassecrête | `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2417 | Grel'borg the Miser | Grel'borg l'Avare | `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2421 | Muckrake | Fouilleboue | `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2452 | Skhowl | Grybou | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/montagnes-d-alterac-bestiaire.json` |
| 2541 | Lord Sakrasis | Seigneur Sakrasis | `data/zones/vallee-de-strangleronce-bestiaire.json` |
| 2558 | Witherbark Berserker | Berserker Witherbark | `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2569 | Boulderfist Mauler | Marteleur Rochepoing | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2570 | Boulderfist Shaman | Chaman Rochepoing | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2571 | Boulderfist Lord | Seigneur Rochepoing | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2583 | Stromgarde Troll Hunter | Chasseur de trolls de Stromgarde | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2584 | Stromgarde Defender | Défenseur de Stromgarde | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2585 | Stromgarde Vindicator | Redresseur de torts de Stromgarde | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2588 | Syndicate Prowler | Rôdeur du Syndicat | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2590 | Syndicate Conjuror | Conjuratrice du Syndicat | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2591 | Syndicate Magus | Maga du Syndicat | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2597 | Lord Falconcrest | Seigneur Falconcrest | `data/zones/contreforts-de-hautebrande-bestiaire.json` · `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2604 | Molok the Crusher | Molok l’Anéantisseur | `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2606 | Nimar the Slayer | Nimar le Pourfendeur | `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2609 | Geomancer Flintdagger | Géomancien Dague-de-silex | `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2641 | Vilebranch Headhunter | Chasseur de têtes Vilebranch | `data/zones/les-hinterlands-bestiaire.json` |
| 2642 | Vilebranch Shadowcaster | Exhalombre Vilebranch | `data/zones/les-hinterlands-bestiaire.json` |
| 2643 | Vilebranch Berserker | Berserker Vilebranch | `data/zones/les-hinterlands-bestiaire.json` |
| 2644 | Vilebranch Hideskinner | Ecorcheur Vilebranch | `data/zones/les-hinterlands-bestiaire.json` |
| 2645 | Vilebranch Shadow Hunter | Chasseur des ombres Vilebranch | `data/zones/les-hinterlands-bestiaire.json` |
| 2646 | Vilebranch Blood Drinker | Sanguinaire Vilebranch | `data/zones/hautes-terres-arathies-bestiaire.json` · `data/zones/les-hinterlands-bestiaire.json` |
| 2647 | Vilebranch Soul Eater | Mangeur d’âmes Vilebranch | `data/zones/hautes-terres-arathies-bestiaire.json` · `data/zones/les-hinterlands-bestiaire.json` |
| 2648 | Vilebranch Aman'zasi Guard | Garde Aman'zasi Vilebranch | `data/zones/hautes-terres-arathies-bestiaire.json` · `data/zones/les-hinterlands-bestiaire.json` |
| 2681 | Vilebranch Raiding Wolf | Loup d'attaque Vilebranch | `data/zones/hautes-terres-arathies-bestiaire.json` · `data/zones/les-hinterlands-bestiaire.json` |
| 2726 | Scorched Guardian | Gardien des terres brûlées | `data/zones/terres-ingrates-bestiaire.json` |
| 2738 | Stromgarde Cavalryman | Cavalier de Stromgarde | `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2744 | Shadowforge Commander | Commandant Ombreforge | `data/zones/terres-ingrates-bestiaire.json` |
| 2745 | Ambassador Infernus | Ambassadeur Infernus | `data/zones/terres-ingrates-bestiaire.json` |
| 2749 | Siege Golem | Golem de siège | `data/zones/terres-ingrates-bestiaire.json` |
| 2751 | War Golem | Golem de guerre | `data/zones/terres-ingrates-bestiaire.json` |
| 2752 | Rumbler | Grondeur | `data/zones/terres-ingrates-bestiaire.json` |
| 2757 | Blacklash | Cinglenoir | `data/zones/terres-ingrates-bestiaire.json` |
| 2782 | Caretaker Alaric | Conservateur Alaric | `data/zones/hautes-terres-arathies-bestiaire.json` |
| 2850 | Broken Tooth | Brèchedent | `data/zones/terres-ingrates-bestiaire.json` |
| 2892 | Stonevault Seer | Prophète Cavepierre | `data/zones/terres-ingrates-bestiaire.json` |
| 3056 | Ghost Howl | Hurleur fantomatique | `data/zones/mulgore-bestiaire.json` · `data/zones/thunder-bluff-bestiaire.json` |
| 3253 | Silithid Harvester | Moissonneur silithide | `data/zones/les-tarides-bestiaire.json` |
| 3270 | Elder Mystic Razorsnout | Ancienne mystique Tranchegroin | `data/zones/les-tarides-bestiaire.json` |
| 3295 | Sludge Beast | Limace bestiale | `data/zones/les-tarides-bestiaire.json` |
| 3528 | Pyrewood Armorer | Armurier de Bois-du-Bûcher | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 3529 | Moonrage Armorer | Armurier Ragelune | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 3530 | Pyrewood Tailor | Tailleur de Bois-du-Bûcher | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 3531 | Moonrage Tailor | Tailleur Ragelune | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 3533 | Moonrage Leatherworker | Artisan du cuir Ragelune | `data/zones/foret-des-pins-argentes-bestiaire.json` |
| 3535 | Blackmoss the Fetid | Noiremousse le Fétide | `data/zones/teldrassil-bestiaire.json` |
| 3652 | Trigore the Lasher | Trigore le Flagelleur | `data/zones/les-tarides-bestiaire.json` |
| 3655 | Mad Magglish | Magglish le Dingue | `data/zones/les-tarides-bestiaire.json` · `data/zones/mulgore-bestiaire.json` |
| 3735 | Apothecary Falthis | Apothicaire Falthis | `data/zones/orneval-bestiaire.json` |
| 3792 | Terrowulf Packlord | Chef de meute Frayeloup | `data/zones/orneval-bestiaire.json` |
| 3985 | Grandpa Vishas | Grand-père Vishas | `data/zones/montagnes-d-alterac-bestiaire.json` |
| 4015 | Pridewing Patriarch | Patriarche Aile-fière | `data/zones/les-serres-rocheuses-bestiaire.json` · `data/zones/orneval-bestiaire.json` |
| 4030 | Vengeful Ancient | Ancien vengeur | `data/zones/les-serres-rocheuses-bestiaire.json` |
| 4052 | Cenarion Druid | Druide cénarien | `data/zones/les-serres-rocheuses-bestiaire.json` |
| 4056 | Mirkfallon Keeper | Gardien de Mirkfallon | `data/zones/les-serres-rocheuses-bestiaire.json` |
| 4061 | Mirkfallon Dryad | Dryade de Mirkfallon | `data/zones/les-serres-rocheuses-bestiaire.json` |
| 4064 | Blackrock Scout | Eclaireur rochenoire | `data/zones/les-carmines-bestiaire.json` |
| 4065 | Blackrock Sentry | Sentinelle rochenoire | `data/zones/les-carmines-bestiaire.json` |
| 4132 | Silithid Ravager | Ravageur  silithide | `data/zones/mille-pointes-bestiaire.json` |
| 4339 | Brimgore | Soufresang | `data/zones/marecage-d-aprefange-bestiaire.json` |
| 4364 | Strashaz Warrior | Guerrier Strashaz | `data/zones/marecage-d-aprefange-bestiaire.json` |
| 4366 | Strashaz Serpent Guard | Garde-serpent Strashaz | `data/zones/marecage-d-aprefange-bestiaire.json` |
| 4370 | Strashaz Sorceress | Sorcière de Strashaz | `data/zones/marecage-d-aprefange-bestiaire.json` |
| 4371 | Strashaz Siren | Sirène Strashaz | `data/zones/marecage-d-aprefange-bestiaire.json` |
| 4380 | Darkmist Widow | Veuve de Sombrebrume | `data/zones/les-tarides-bestiaire.json` · `data/zones/marecage-d-aprefange-bestiaire.json` |
| 4462 | Blackrock Hunter | Chasseur rochenoire | `data/zones/les-carmines-bestiaire.json` |
| 4464 | Blackrock Gladiator | Gladiateur rochenoire | `data/zones/les-carmines-bestiaire.json` |
| 4465 | Vilebranch Warrior | Guerrier Vilebranch | `data/zones/les-hinterlands-bestiaire.json` |
| 4468 | Jade Sludge | Limace de jade | `data/zones/les-hinterlands-bestiaire.json` |
| 4469 | Emerald Ooze | Limon émeraude | `data/zones/les-hinterlands-bestiaire.json` |
| 4499 | Rok'Alim the Pounder | Rok'Alim le Marteleur | `data/zones/mille-pointes-bestiaire.json` |
| 4686 | Deepstrider Giant | Géant Arpentefonds | `data/zones/desolace-bestiaire.json` · `data/zones/mulgore-bestiaire.json` |
| 4687 | Deepstrider Searcher | Chercheur Arpentefonds | `data/zones/desolace-bestiaire.json` |
| 4844 | Shadowforge Surveyor | Géomètre Ombreforge | `data/zones/loch-modan-bestiaire.json` · `data/zones/terres-ingrates-bestiaire.json` |
| 4845 | Shadowforge Ruffian | Forban Ombreforge | `data/zones/loch-modan-bestiaire.json` · `data/zones/terres-ingrates-bestiaire.json` |
| 4846 | Shadowforge Digger | Terrassier Ombreforge | `data/zones/loch-modan-bestiaire.json` · `data/zones/terres-ingrates-bestiaire.json` |
| 4851 | Stonevault Rockchewer | Mange-roches Cavepierre | `data/zones/loch-modan-bestiaire.json` · `data/zones/terres-ingrates-bestiaire.json` |
| 4856 | Stonevault Cave Hunter | Chasseur Cavepierre | `data/zones/loch-modan-bestiaire.json` · `data/zones/terres-ingrates-bestiaire.json` |
| 4872 | Obsidian Golem | Golem d’obsidienne | `data/zones/loch-modan-bestiaire.json` · `data/zones/terres-ingrates-bestiaire.json` |
| 5343 | Lady Szallah | Dame Szallah | `data/zones/feralas-bestiaire.json` |
| 5345 | Diamond Head | Tête-de-diamant | `data/zones/feralas-bestiaire.json` |
| 5346 | Bloodroar the Stalker | Rugissang le Traqueur | `data/zones/feralas-bestiaire.json` |
| 5347 | Antilus the Soarer | Antilus le Planeur | `data/zones/feralas-bestiaire.json` |
| 5352 | Old Grizzlegut | Vieux Grisebedaine | `data/zones/feralas-bestiaire.json` |
| 5354 | Gnarl Leafbrother | Gnarl Frèrefeuilles | `data/zones/feralas-bestiaire.json` |
| 5356 | Snarler | Grogneur | `data/zones/feralas-bestiaire.json` |
| 5357 | Land Walker | Marcheur des terres | `data/zones/feralas-bestiaire.json` |
| 5358 | Cliff Giant | Géant des falaises | `data/zones/feralas-bestiaire.json` |
| 5359 | Shore Strider | Marcheur des rivages | `data/zones/feralas-bestiaire.json` |
| 5360 | Deep Strider | Marcheur des profondeurs | `data/zones/feralas-bestiaire.json` |
| 5361 | Wave Strider | Marcheur des vagues | `data/zones/feralas-bestiaire.json` |
| 5399 | Veyzhak the Cannibal | Veyzhak le Cannibale | `data/zones/marais-des-chagrins-bestiaire.json` |
| 5466 | Coast Strider | Marcheur des côtes | `data/zones/tanaris-bestiaire.json` |
| 5467 | Deep Dweller | Etre des profondeurs | `data/zones/tanaris-bestiaire.json` |
| 5469 | Dune Smasher | Compresseur | `data/zones/tanaris-bestiaire.json` |
| 5645 | Sandfury Hideskinner | Dépeceur Sandfury | `data/zones/tanaris-bestiaire.json` |
| 5646 | Sandfury Axe Thrower | Lanceuse de haches Furie-des-sables | `data/zones/tanaris-bestiaire.json` |
| 5647 | Sandfury Firecaller | Flamboyant Sandfury | `data/zones/tanaris-bestiaire.json` |
| 5760 | Lord Azrethoc | Seigneur Azrethoc | `data/zones/desolace-bestiaire.json` · `data/zones/mulgore-bestiaire.json` |
| 5785 | Sister Hatelash | Sœur Cinglehaine | `data/zones/les-tarides-bestiaire.json` · `data/zones/mulgore-bestiaire.json` |
| 5786 | Snagglespear | Travépieu | `data/zones/les-tarides-bestiaire.json` · `data/zones/mulgore-bestiaire.json` |
| 5787 | Enforcer Emilgund | Massacreur Emilgund | `data/zones/les-tarides-bestiaire.json` · `data/zones/mulgore-bestiaire.json` |
