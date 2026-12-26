# Boîtier du pendant dessiné dans Fusion 360 (30 mm, deux essences)

26 déc. 2026. Modèle Fusion natif : esquisses cotées, paramètres et historique. Il remplace le STEP importé de la version « moderne » 37 mm.
Le corps est fait de **deux planches collées** : face en noyer de 18 mm, cadre en chêne de 12 mm.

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
| `pendant_face_18mm.step` | face : trous, gravures, poches et plots de la carte |
| `pendant_cadre_12mm.step` | cadre arrière : contour, feuillure du couvercle, trou du câble |
| `pendant_couvercle.step` | couvercle 4 mm |

## Changer une cote

Fusion → **Solide > Modifier > Modifier les paramètres**. Chaque paramètre a un commentaire.
X se mesure depuis le bord gauche, Y depuis le bas (côté câble), Z depuis le dos.
`boitier_ep` est l'épaisseur totale, `planche_face` celle de la face, et le cadre prend le reste.
Essayé à 32 mm (20 + 12) : le bois suit sans erreur.
Garder `boitier_ep - planche_face` ≤ `pcb_z`, pour que les plots de la carte restent dans la face.

La carte (`03_Carte rev C3`) est un STEP importé, elle ne suit pas les paramètres. Si `pcb_z` change, la déplacer d'autant.

## Cotes principales

- Boîtier 95 × 180 × 30 mm, face et parois 6 mm, couvercle 4 mm avec 4 vis à bois 3 × 16.
- 2 pions de collage Ø 4 × 10, un dans chaque long côté, pour aligner les deux planches.
- Volant (plan du vendeur) : anneau Ø 60, trou Ø 43, 3 trous Ø 3,6 à 120° sur Ø 50,5, dont un en haut. Lamage Ø 61 × 1 mm : il reste 5 mm de bois, et les goujons M3 de 10 mm dépassent de 5 mm pour la rondelle et l'écrou.
- Dessus de la carte à 12 mm du dos. Carte vissée sous la face, 4 vis à bois 2,5.
- Sélecteur Legion C312620 : poche Ø 34, bois restant 2,8 mm, logements borgnes des 2 ergots 1,7 mm.
- ESP32 sur le dessus de la carte : deux poches par l'intérieur de la face. Il reste 3,5 mm de bois, et **1,5 mm au-dessus de l'USB-C** (12 × 11 mm).
- Paroi du bas creusée de 2 mm à l'intérieur sous l'écrou du presse-étoupe.
- Câble par un presse-étoupe M12 en bas. La fiche RJ12 est au bout du câble, côté PiBot.

## Contrôle

84 corps vérifiés dans Fusion : aucune collision avec le boîtier, le volant, les boutons ou le presse-étoupe.
Les 27 contacts restants sont internes aux modèles STEP des composants (broches dans la carte, par exemple).

| Jeu | mm |
|---|---|
| ESP32 / poche de la face | 0,5 |
| USB-C / poche de la face | 0,3 |
| Broches sous la carte / couvercle | 3,5 |
| Bornier du volant / couvercle | 15 (place pour les cosses et les fils) |
| Prise JST du volant / plot de la carte | 2,15 |
| Presse-étoupe / carte | 1 |

## À vérifier avant d'usiner

1. **Volant** : cotes lues sur le plan du vendeur. L'épaisseur de l'anneau (4 mm) et la place du bornier sont estimées. Mesurer la pièce reçue avant de percer.
2. **USB-C** : inaccessible une fois la carte vissée. Charger le programme une première fois avant le montage ; ensuite la mise à jour peut se faire par Wi-Fi.
3. **Bouton du sélecteur** : l'orientation du méplat n'est pas connue. Caler le repère sur ARRÊT au montage.
4. **Rayons intérieurs** : fraise Ø 10 pour les poches (12 à 18 mm de profondeur), Ø 6 pour les poches de l'ESP32 et le dégagement de l'écrou.
5. **Gravures** : à remplir en clair (blanc ou crème) sur le noyer.

## Ordre de fabrication

1. Usiner la face par l'intérieur (poches, plots, trous des pions), puis par l'avant (lamage, panneau, gravures, arrondi).
2. Usiner le cadre : contour intérieur, trous des pions, feuillure du couvercle.
3. Coller les deux planches avec les pions, puis poncer les côtés.
4. Percer le trou Ø 12,2 du presse-étoupe **après le collage** : il traverse le joint entre les deux planches.

## Pourquoi 30 mm

Le volant ne limite plus l'épaisseur. Ce sont le sélecteur (14 mm sous la face), les broches sous la carte et le couvercle.
À 30 mm, il reste 3,5 mm entre les broches et le couvercle. Le cadre garde 12 mm.

## Proposition : boîtier plus court

Avec `boitier_h` à 160 mm et `volant_y` à 120 mm, le contrôle ne trouve aucune collision avec le boîtier. Le modèle reste à 180 mm en attendant le choix.

![Face à 160 mm](vue_face_160mm.png)
