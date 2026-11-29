# Master Prompt V49.1 — référence

Protocole élite Wowkipedia V49.1 (t462u). Ne le recharger intégralement que si ses directives changent.

## Ressources (hors dépôt git, persistantes)

- Archive et maquette : `/workspace/wowkipedia-v21-elite/design-v49.1/`
  - `Wowkipedia_V49.1_Full_Design_System.zip`
  - `Wowkipedia_Durotar_Reference_V49.1.webp` (référence graphique prioritaire des fiches)
- Décompression unique : `/workspace/wowkipedia-v21-elite/design-v49.1/extracted/wowkipedia-v491-full/`
  - `assets/design.css` (jetons et composants réutilisables)
  - 62 gabarits FR/EN sous `templates/` et `fr/` `en/` (prototypes, pas des fonctionnalités)
  - `assets/panorama.svg` (fond décoratif générique, pas un panorama de Durotar)
  - `references/` (captures de maquettes)

Le zip ne contient pas de fichiers distincts et exploitables pour le nain, le tauren ou un panorama de Durotar. Ne jamais utiliser une capture complète de maquette comme fond.

## Direction artistique

Dark fantasy premium : noir et bleu profond, bordures dorées, accents bleu lumineux. Titre Wowkipedia unique et central. Nain à gauche, tauren à droite du bandeau (MM02). Pas de médaillon W, pas de bandeau « Bienvenue » redondant. Afficher uniquement les sections documentées.

## Gabarit encyclopédique (MM03+)

- Gauche : recherche + nav (Zones, Classes, Races, PNJ, Créatures, Quêtes, Objets, Sorts, Métiers, Factions, Donjons/raids, JcJ, Guides).
- Centre : sections dynamiques (fil d’Ariane, titre, panorama, présentation, données clés, carte, POI, PNJ, ressources, quêtes, objets, recettes, niveaux, relations).
- Droite : sommaire, fiches associées, zones voisines, sources, historique réel, favoris, World Atlas.

## Feuille de route

MM01 design system → MM02 bandeau → MM03 trois colonnes → MM04 fiche pilote Durotar (données réelles) → MM05 relations → MM06 validation et perfs → MM07 généralisation automatique **après validation visuelle de Durotar par Mathieu**.

## Contraintes

Android d’abord, images WebP/AVIF, chargement différé, colonnes repliables sur mobile, pas de débordement horizontal, pas de dépendance lourde. Préserver fonctionnalités, URL, moteurs, FR/EN, sécurité, Caddyfile/CSP. Aucune donnée inventée. Les mentions de maquette « V49.1 il y a 3 j » et « Communauté active » sont fictives : ne pas les publier. Pas de génération d’image sans autorisation, pas d’API payante, pas d’audit général, pas de déploiement sans Oui. Rapport ≤ 80 mots.
