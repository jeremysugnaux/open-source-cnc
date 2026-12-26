# Boîtier du pendant dessiné dans Fusion 360 (38 mm, deux essences)

26 déc. 2026. Modèle Fusion natif : esquisses cotées, paramètres et historique. Il remplace le STEP importé de la version « moderne » 37 mm.
Le corps est fait de **deux planches de 19 mm collées** : face en noyer, cadre en chêne.

![Vue 3/4](vue_3_4.png)

| Face | Dessous sans couvercle | Poche |
|---|---|---|
| ![](vue_face.png) | ![](vue_dessous_sans_couvercle.png) | ![](vue_poche.png) |

![Vue éclatée](vue_eclatee.png)

## Fichiers

| Fichier | Contenu |
|---|---|
| `pendant_boitier.f3d` | **modèle à modifier** : Fusion → Fichier > Ouvrir > depuis mon ordinateur |
| `pendant_assemblage.step` | tout le pendant, carte comprise |
| `pendant_face_19mm.step` | face : trous, gravures, poches et plots de la carte |
| `pendant_cadre_19mm.step` | cadre arrière : contour, feuillure du couvercle, trou du câble |
| `pendant_couvercle.step` | couvercle 4 mm |

## Changer une cote

Fusion → **Solide > Modifier > Modifier les paramètres**. Chaque paramètre a un commentaire.
X se mesure depuis le bord gauche, Y depuis le bas (côté câble), Z depuis le dos.
`boitier_ep` est l'épaisseur totale, `planche_face` celle de la face, et le cadre prend le reste.
Essayé à 42 mm (18 + 24) et à 37 mm (18,5 + 18,5) : le bois suit sans erreur.
Garder `boitier_ep - planche_face` ≤ `pcb_z`, pour que les plots de la carte restent dans la face.

La carte (`03_Carte rev C2`) est un STEP importé, elle ne suit pas les paramètres. Si `pcb_z` change, la déplacer d'autant.

## Cotes principales

- Boîtier 95 × 180 × 38 mm, face et parois 6 mm, couvercle 4 mm avec 4 vis à bois **3 × 12** (pas plus longues : elles toucheraient les pions).
- 4 pions de collage Ø 4 × 10 dans les angles, pour aligner les deux planches.
- Dessus de la carte à 19,8 mm du dos. Carte vissée sous la face, 4 vis à bois 2,5.
- Sélecteur Legion C312620 : poche Ø 34, bois restant 3 mm, logements borgnes des 2 ergots 1,7 mm.
- ESP32 sur le dessus de la carte : deux poches par l'intérieur de la face. Il reste 3,5 mm de bois, et **1,5 mm au-dessus de l'USB-C** (12 × 11 mm).
- Paroi du bas creusée de 2 mm à l'intérieur sous l'écrou du presse-étoupe.
- Câble par un presse-étoupe M12 en bas. La fiche RJ12 est au bout du câble, côté PiBot.

## Contrôle

78 corps vérifiés dans Fusion : aucune collision avec le boîtier, le volant, les boutons ou le presse-étoupe.
Les 27 contacts restants sont internes aux modèles STEP des composants (broches dans la carte, par exemple).

| Jeu | mm |
|---|---|
| ESP32 et USB-C / poches de la face | 0,5 |
| Bornier du volant / couvercle | 3 (selon la profondeur réelle du volant) |
| Prise JST du volant / plot de la carte | 2,15 |
| Presse-étoupe / carte | 1 |

## À vérifier avant d'usiner

1. **Volant** : toutes les cotes sont celles des annonces. Mesurer la pièce reçue et corriger les paramètres `volant_…`.
2. **USB-C** : inaccessible une fois la carte vissée. Charger le programme une première fois avant le montage ; ensuite la mise à jour peut se faire par Wi-Fi.
3. **Bouton du sélecteur** : l'orientation du méplat n'est pas connue. Caler le repère sur ARRÊT au montage.
4. **Rayons intérieurs** : fraise Ø 10 pour les poches (13 à 19 mm de profondeur), Ø 6 pour les poches de l'ESP32 et le dégagement de l'écrou.
5. **Gravures** : à remplir en clair (blanc ou crème) sur le noyer.

## Ordre de fabrication

1. Usiner la face par l'intérieur (poches, plots, trous des pions), puis par l'avant (lamage, panneau, gravures, arrondi).
2. Usiner le cadre : contour intérieur, trous des pions, feuillure du couvercle.
3. Coller les deux planches avec les pions, puis poncer les côtés.
4. Percer le trou Ø 12,2 du presse-étoupe dans la paroi du bas.

Si le volant reçu dépasse de plus de 32 mm sous sa collerette, augmenter `boitier_ep` : il ne resterait plus que 1 mm derrière lui.
