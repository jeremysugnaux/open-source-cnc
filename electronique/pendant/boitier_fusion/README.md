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

La carte (`03_Carte rev C`) est un STEP importé, elle ne suit pas les paramètres. Si `pcb_z` change, la déplacer d'autant.

## Cotes principales

- Boîtier 95 × 180 × 42 mm, face et parois 6 mm, couvercle 4 mm avec 4 vis à bois 3 × 16.
- Dessus de la carte à 23,8 mm du dos. Carte vissée sous la face, 4 vis à bois 2,5.
- Sélecteur Legion C312620 : poche Ø 34, bois restant 3 mm, logement de l'embase et des ergots 1,7 mm.
- Câble par un presse-étoupe M12 en bas. La fiche RJ12 est au bout du câble, côté PiBot.

## Contrôle

77 corps vérifiés dans Fusion : aucune collision avec le boîtier, le volant, les boutons ou le presse-étoupe.
Les 27 contacts restants sont internes aux modèles STEP des composants (broches dans la carte, par exemple).

| Jeu | mm |
|---|---|
| USB-C de l'ESP32 / couvercle | 3,0 |
| Bornier du volant / couvercle | 7 (selon la profondeur réelle du volant) |
| Prise JST du volant / plot de la carte | 0,55 |
| Écrou du presse-étoupe / carte | 0,5 |

## À vérifier avant d'usiner

1. **Volant** : toutes les cotes sont celles des annonces. Mesurer la pièce reçue et corriger les paramètres `volant_…`.
2. **Sélecteur** : autour du canon (Ø 15,6) il ne reste que **1,3 mm de bois**, serré par l'écrou. Fragile en bois massif.
   L'embase à six pans vient du modèle 3D : la mesurer sur la pièce. Si elle n'existe pas, il reste 3 mm.
3. **Bouton du sélecteur** : l'orientation du méplat n'est pas connue. Caler le repère sur ARRÊT au montage.
4. **Rayons intérieurs** : prévus pour une fraise Ø 10 sur 38 mm de profondeur. L'arrondi des plots de vis fait R 3.
5. L'ESP32 pourrait passer sur le dessus de la carte (à l'étude) : l'épaisseur peut donc encore changer.
