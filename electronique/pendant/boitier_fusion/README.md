# Boîtier du pendant dessiné dans Fusion 360 (42 mm)

26 déc. 2026. Modèle Fusion natif : esquisses cotées, paramètres et historique. Il remplace le STEP importé de la version « moderne » 37 mm.

![Vue 3/4](vue_3_4.png)

| Face | Dessous sans couvercle | Poche |
|---|---|---|
| ![](vue_face.png) | ![](vue_dessous_sans_couvercle.png) | ![](vue_poche.png) |

## Fichiers

| Fichier | Contenu |
|---|---|
| `pendant_boitier_42mm.f3d` | **modèle à modifier** : Fusion → Fichier > Ouvrir > depuis mon ordinateur |
| `pendant_assemblage.step` | tout le pendant, carte comprise |
| `pendant_coque.step`, `pendant_couvercle.step` | les deux pièces en bois |

## Changer une cote

Fusion → **Solide > Modifier > Modifier les paramètres**. Chaque paramètre a un commentaire.
X se mesure depuis le bord gauche, Y depuis le bas (côté câble), Z depuis le dos.
Essayé avec `boitier_ep`, `zero_y` et `volant_collerette` : le bois et les gravures suivent sans erreur.

La carte (`03_Carte rev C2`) est un STEP importé, elle ne suit pas les paramètres. Si `pcb_z` change, la déplacer d'autant.

## Cotes principales

- Boîtier 95 × 180 × 42 mm, face et parois 6 mm, couvercle 4 mm avec 4 vis à bois 3 × 16.
- Dessus de la carte à 23,8 mm du dos. Carte vissée sous la face, 4 vis à bois 2,5.
- Sélecteur Legion C312620 : poche Ø 34, bois restant 3 mm, logements borgnes des 2 ergots 1,7 mm.
- ESP32 sur le dessus de la carte : deux poches par l'intérieur de la face. Il reste 3,5 mm de bois, et **1,5 mm au-dessus de l'USB-C** (12 × 11 mm).
- Paroi du bas creusée de 2 mm à l'intérieur sous l'écrou du presse-étoupe.
- Câble par un presse-étoupe M12 en bas. La fiche RJ12 est au bout du câble, côté PiBot.

## Contrôle

77 corps vérifiés dans Fusion : aucune collision avec le boîtier, le volant, les boutons ou le presse-étoupe.
Les 27 contacts restants sont internes aux modèles STEP des composants (broches dans la carte, par exemple).

| Jeu | mm |
|---|---|
| ESP32 et USB-C / poches de la face | 0,5 |
| Bornier du volant / couvercle | 7 (selon la profondeur réelle du volant) |
| Prise JST du volant / plot de la carte | 2,15 |
| Presse-étoupe / carte | 2 |

## À vérifier avant d'usiner

1. **Volant** : toutes les cotes sont celles des annonces. Mesurer la pièce reçue et corriger les paramètres `volant_…`.
2. **USB-C** : inaccessible une fois la carte vissée. Programmer l'ESP32 avant le montage.
3. **Bouton du sélecteur** : l'orientation du méplat n'est pas connue. Caler le repère sur ARRÊT au montage.
4. **Rayons intérieurs** : prévus pour une fraise Ø 10 sur 38 mm de profondeur. L'arrondi des plots de vis fait R 3.

## Boîtier plus mince

Essayé dans le modèle avec `pe_z` à 12,8 mm : aucune collision à 38 mm ni à 37 mm.
Le volant est la limite : il reste 3 mm derrière son bornier à 38 mm, et 2 mm à 37 mm, avec des cotes d'annonce.
Le modèle reste à 42 mm tant que le volant n'est pas mesuré.
