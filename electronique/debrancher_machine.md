# Débrancher la machine, la déplacer, la rebrancher

Pour un déplacement unique. Pas de prises : on défait les fils aux bornes **dans l'armoire**, puis on sort les câbles par les presse-étoupes. Les câbles restent sur la machine et dans ses chaînes. Schéma de référence : `qet/armoire_CNC.qet`, **rév. L**.

Matériel : étiquettes, ruban, petit tournevis pour les bornes, clés des presse-étoupes, multimètre, téléphone pour les photos.

## 1. Préparer, dès le câblage

Étiqueter chaque câble des **deux côtés** du presse-étoupe, et chaque fil avec sa borne. C'est beaucoup plus simple à faire au montage que le jour du déplacement.

| Câble | Fils et bornes dans l'armoire |
|---|---|
| 36 V X, Y1, Y2, Z | + : X2:2, 3, 4, 5 · 0 V : X2:7, 8, 9, 10 |
| Signaux X, Y1, Y2, Z | PiBot STEP, DIR, GND de l'axe · ALM+ : X à X7:1, Y1 à X7:2, Y2 à X7:3, Z à X7:4 · ALM- : X à X7:2, Y1 à X7:3, Y2 à X7:4, Z au GND IN de la PiBot · blindage : borne PE blindages |
| Capteurs B1 à B6 | brun : X3:4 à 9 · bleu : X3:14 à 19 · noir : PiBot IN1 à IN6 |
| Palpeur B7 | PiBot IN7 et GND IN |
| Broche | U1 : U, V, W, PE · blindage dans le M20 CEM |
| Terre de la machine | X1:PE7, par le boulon M6 |

Les bornes ALM ci-dessus sont celles du câblage **en série**. Si le test du folio 12 a imposé la variante en parallèle, l'étiquette de chaque fil fait foi.

Laisser ≈ 30 cm de mou dans l'armoire pour pouvoir refaire un embout.

## 2. Débrancher

1. ☐ Descendre et caler Z, mettre le portique à sa position de transport, retirer la fraise.
2. ☐ Q0 sur OFF, **débrancher la fiche 230 V de la prise murale**. Attendre au moins 5 min, ou le temps indiqué dans la notice du variateur. Écran éteint ne veut pas dire déchargé.
3. ☐ Multimètre : 0 V entre X1:L1 et X1:N1, entre X2:1 et X2:6, et entre U, V et W.
4. ☐ Photographier chaque bornier et la PiBot, étiquettes lisibles.
5. ☐ Défaire dans cet ordre : capteurs et palpeur, signaux et X7, 36 V, broche.
6. ☐ Desserrer les presse-étoupes et tirer chaque câble doucement, sans abîmer les embouts ni la tresse. Protéger chaque bout avec du ruban.
7. ☐ Défaire la **terre de la machine en dernier**.
8. ☐ Enrouler les câbles en grandes boucles sur la machine. Laisser le pupitre et le câble 230 V branchés dans l'armoire et les enrouler autour. Retirer le câble RJ45 et l'antenne.
9. ☐ Porter la machine par les profilés du bâti, portique et Z bloqués, à deux.

## 3. Rebrancher

1. ☐ Fiche 230 V toujours débranchée. **Terre de la machine en premier.**
2. ☐ Broche, 36 V, signaux et X7, palpeur et capteurs, d'après les étiquettes et les photos.
3. ☐ Tirer légèrement sur chaque fil. Serrer les presse-étoupes, puis tirer sur chaque câble.

## 4. Contrôler avant d'usiner

**Sans tension, à l'ohmmètre :**

- ☐ PE du coffret vers le bâti, le portique, le chariot Z et le corps de la broche : moins de 1 Ω.
- ☐ X2:1 vers X2:6 et X3:1 vers X3:11 : pas de court-circuit franc.
- ☐ U, V et W vers la terre : circuit ouvert.

**Sous tension, main près de l'arrêt d'urgence, sans fraise :**

1. ☐ 24 V seul, sans appuyer sur Marche. Une pièce métallique devant **chaque capteur** : la bonne entrée doit changer dans FluidNC. Toucher le palpeur : IN7 change. Un capteur débranché ne se signale pas, l'axe irait en butée.
2. ☐ Tester l'arrêt d'urgence : K1 retombe et FluidNC passe en alarme.
3. ☐ Marche, puis contrôler 36 V entre X2:1 et X2:6. En série, l'alarme moteurs (IN10) est active tant que le 36 V est coupé : c'est normal. Faire Reset une fois les moteurs prêts. Si elle reste active, contrôler les fils de X7.
4. ☐ Déplacer chaque axe de 1 mm, lentement. Vérifier l'axe et le sens. **Sur Y, regarder les deux côtés** : ils doivent avancer ensemble, sinon arrêt immédiat, Y1 et Y2 sont croisés.
5. ☐ Homing à basse vitesse, une main sur l'arrêt d'urgence.
6. ☐ Broche à basse vitesse : vérifier le sens. S'il est faux, tout couper comme au point 2.2, puis échanger deux fils parmi U, V et W.
7. ☐ Refaire l'équerrage et la mise de niveau : un déplacement les change.
