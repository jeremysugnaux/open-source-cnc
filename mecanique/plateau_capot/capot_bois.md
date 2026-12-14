# Capot rév. C : bois rainuré + plexi

9 déc. 2026. Variante en bois des capots alu de la rév. A (30×30, [README](README.md)) et de la rév. B (20×20, [capot_20x20_pmma.md](capot_20x20_pmma.md)). **Le plateau n'est pas compris** (jéjé l'a déjà). Mêmes cotes extérieures : **1200 (X) × 1350 (Y) × 650**, tirées de l'emprise de la machine (README § 3). Le bois vient de la **Scierie Codourey SA à Romont**, les vitres sont tenues dans des **rainures fraisées avec la CNC elle-même**.

Plan : [`plan_capot_bois.png`](plan_capot_bois.png) / [`.svg`](plan_capot_bois.svg). Générateur : [`sources/capot_bois.py`](sources/capot_bois.py) (changer `CX`, `CY`, `CH`, la latte `T`/`W` ou la rainure `G_W`/`G_D`, puis `python3 capot_bois.py` : il refait le plan et affiche la liste de coupe).

![capot bois](plan_capot_bois.png)

## 1. Résultat en bref

| Variante | Total capot (≈ CHF) |
|---|---|
| Rév. A alu 30×30 + PC massif / alvéolaire | ≈ 810 |
| Rév. B alu 20×20, conseillée (portes PC, reste PMMA 3) | ≈ 835 |
| Rév. B budget (cornières AliExpress + PC alvéolaire) | ≈ 550–600 |
| **Rév. C bois, conseillée : PMMA 4 + portes PC 4** | **≈ 620** |
| Rév. C bois, PMMA 3 partout sauf portes PC 4 (rainure 4) | ≈ 560 |
| Rév. C bois budget : toit + arrière en PC alvéolaire 4,5 Hornbach | ≈ 510 |

**Le bois lui-même ne coûte presque rien (≈ 90 CHF, prix réels Fournier Bois).** Comme pour l'alu, c'est le plexi qui fait la moitié du prix. Le bois revient ≈ 215 CHF moins cher que le capot alu conseillé, sans port ni dédouanement (Motedis livre depuis l'Allemagne), et il fait un bon premier projet pour la machine. En contrepartie : plus de travail (2 à 3 week-ends), un capot plus lourd (≈ 40 kg, il se démonte en 5 cadres), et un bois qui doit être verni pour ne pas prendre l'humidité et la poussière.

## 2. Faut-il vraiment un capot ?

Non, ce n'est **pas obligatoire** pour une machine privée : aucune règle n'impose un capot sur une CNC que l'on construit et utilise soi-même (les exigences de la directive machines et de la SUVA visent la mise sur le marché et les employeurs). Beaucoup de CNC de hobby tournent sans capot. Mais il est **fortement conseillé**, pour quatre raisons :

1. **Projections** : une fraise de 6 mm qui casse à 18'000 tr/min, ou un copeau d'alu, part comme un projectile. Le PC des portes l'arrête.
2. **Poussière** : la poussière fine de MDF et de bois dur est irritante et cancérogène (les poussières de bois dur sont classées cancérogènes). Le capot + l'aspiration la gardent dans la machine.
3. **Bruit** : la broche à eau est discrète à vide, mais une coupe dans le bois ou l'alu fait 85 à 95 dB. Le capot gagne quelques dB.
4. **Propreté** : sans capot, les copeaux finissent partout dans l'atelier.

**Pour commencer sans capot** (et pour fabriquer celui-ci !) : lunettes de protection toujours, protection auditive, masque FFP2 pour le MDF, un sabot d'aspiration (dust shoe) sur la broche, l'arrêt d'urgence à portée de main, et ne jamais se pencher sur la machine pendant la coupe. Le capot ne remplace pas l'arrêt d'urgence.

## 3. Principe

- **5 cadres** en latte d'épicéa rabotée **27 × 60** : 2 côtés, 1 arrière, 1 toit, 2 portes. Chaque cadre a une **rainure 5 × 10** sur le chant intérieur, qui tient la vitre sur ses 4 bords.
- Côtés (1323 × 623) avec un montant au milieu, l'arrière (1146 × 623) entre les côtés, le toit (1200 × 1350) posé dessus et qui **déborde de 27 à l'avant**, au-dessus des portes. Les cadres sont **vissés** entre eux (4 vis 5×80 par angle) : le capot se démonte.
- 2 portes **598,5 × 618** en applique devant les chants des côtés, **charnière piano** 32 mm sur toute la hauteur (ouverture 180°), aimants sous le toit, battement (latte 15/35 + mousse) sur une porte, brosse sous les portes. Toute la largeur s'ouvre pour poser un brut ou changer le martyr.
- Fixé au plateau par 8 équerres acier, mousse adhésive sous les cadres pour la poussière.
- **Aspiration** : trou Ø 110 au centre du vitrage arrière du toit, avec passe-câble à brosse. Le tuyau pend d'une potence ou du plafond, jamais du toit. **Entrée d'air** Ø 100 avec grille en bas du vitrage arrière : sans elle, l'aspiration tire au travers des jeux des portes.
- **Câbles** : encoche 80 × 40 dans la traverse basse arrière d'un côté (côté coffret), fermée par une brosse.

## 4. La rainure et la vitre

| Point | Valeur |
|---|---|
| Rainure | **5 de large × 10 de profond**, centrée dans les 27 (11 de bois de chaque côté) |
| Vitre | PMMA ou PC **4 mm**. Mesurer la plaque (tolérance ± 0,4) : largeur de rainure = épaisseur réelle + 1 |
| Engagement | la vitre entre de **7 mm** dans la rainure, il reste **3 mm** au fond |
| Dilatation | PMMA ≈ 0,07 mm/m/°C : ≈ 2,5 mm sur 1,1 m pour 30 °C d'écart. Les 3 mm de chaque côté suffisent. Le bois ne bouge presque pas en longueur |
| Tenue | captive dans la rainure sur les 4 bords. Un **cordon mousse Ø 3** (fond de joint) au fond de la rainure centre la vitre et l'empêche de vibrer. Pas de colle, pas de silicone acétique (il fait fissurer le PMMA et le PC). Au besoin quelques points de silicone **neutre** transparent |
| Changer une vitre | sur chaque cadre, **une traverse** est seulement vissée (pas collée) : on la dévisse, on glisse la vitre, on revisse |
| Cote de coupe des vitres | ouverture du cadre + 2 × 7 (voir § 5) |

Avec du **PMMA 3 mm**, faire une rainure de 4. Avec du **PC alvéolaire 4,5**, une rainure de 5,5 (fermer les alvéoles avec du ruban alu).

**Assemblage des angles** : les montants vont sur toute la hauteur, les traverses viennent entre eux avec un **tenon court** de 5 × 10 qui remplit la rainure du montant (épaulements de 11, même réglage que la rainure). Longueur de traverse = ouverture + 2 × 10. Colle D3 + 1 vis 5×80 par angle, avec avant-trou Ø 3 et fraisure dans le chant extérieur du montant. Montage : 3 côtés collés, vitre et cordon glissés, 4e traverse vissée. Contrôler les diagonales avant que la colle prenne.

## 5. Liste de coupe (latte épicéa rabotée 27/60)

| Cadre | Pièce | Longueur | Qté |
|---|---|---|---|
| Côtés (×2) | montants | 623 | 4 |
| | traverses | 1223 | 4 |
| | montants milieu | 523 | 2 |
| Arrière | montants | 623 | 2 |
| | traverses | 1046 | 2 |
| Toit | longerons (le long de Y) | 1350 | 2 |
| | traverses (dont 1 au milieu, rainurée des 2 côtés) | 1100 | 3 |
| Portes (×2) | montants | 618 | 4 |
| | traverses | 498 | 4 |
| Battement | latte 15/35 ou 20/44 | 618 | 1 |

Total **22,2 m** de 27/60. Rangement dans des barres de 5 m : **5 barres**, **en commander 6** (30 m) pour écarter les nœuds et faire les essais de rainure. Codourey coupe à longueur sur commande : on peut leur donner ce tableau, c'est plus facile à transporter.

**Vitrages** (cotes de coupe, 4 mm) :

| Où | Cote | Qté | Matière |
|---|---|---|---|
| Côtés | 585,5 × 517 | 4 | PMMA 4 |
| Arrière | 1040 × 517 | 1 | PMMA 4, trou Ø 100 (grille d'air) |
| Toit | 1094 × 599 | 2 | PMMA 4, trou Ø 110 dans celui de l'arrière |
| Portes | 492,5 × 512 | 2 | **PC massif 4** (résiste à une fraise cassée) |

Surface 3,56 m² (dont 0,50 m² de PC), au lieu de 4,93 m² pour les capots alu : le cadre en bois prend plus de place que le profilé.

## 6. Usinage avec la CNC (course 700 × 520 × 100)

**Faisable**, c'est même un bon premier projet, mais les lattes sont plus longues que la course :

- **Pièces de 520 au plus** (traverses de porte 498) : un seul serrage.
- **Autres pièces** : la latte est posée **le long de Y** contre une **règle** vissée sur le martyr, et on la fait glisser jusqu'à un repère gravé entre deux passes, sans toucher à X. 2 serrages jusqu'à ≈ 1040, 3 serrages de 1100 à 1350, avec 10 de recouvrement entre passes. La règle garde la rainure droite.
- **À vérifier sur la machine** : la latte doit pouvoir dépasser à l'avant et à l'arrière (moteurs Y, chaîne, plaques de bout). Si ça coince, faire les rainures longues à la **défonceuse** (fraise à rainurer 5, guide parallèle) ou à la **scie circulaire sur table** (2 traits), et garder la CNC pour les tenons, les trous et les vitres des portes.
- **Tenons** : en bout de latte, dans la zone de travail, en 2 faces (retourner la latte, même réglage de Z que la rainure).
- **Plexi** : la CNC peut couper les vitres de porte (≤ 700 × 520) et percer les trous Ø 110 / Ø 100 dans les vitres qui tiennent sur la table. Pour le PMMA : fraise 1 dent spéciale plastique, avance rapide pour ne pas fondre la matière.
- **Réglages de départ** (épicéa, broche 2,2 kW) : fraise droite carbure **Ø 4**, 2 dents, ≈ 18'000 tr/min, avance ≈ 1200 mm/min, **4 passes de 2,5** en profondeur, 2 trajets décalés de 1 mm pour obtenir 5 de large. Essai sur une chute avec la vraie plaque.

## 7. Prix (relevés le 9 déc. 2026)

**Codourey n'affiche aucun prix en ligne.** Leur [page produits](https://www.scierie-codourey.ch/web/guest/produits) liste seulement les lattes : brutes 18/40 à 27/70, **rabotées 4 faces épicéa qualité I/II : 15/35, 15/55, 25/35, 25/45, 25/55, 27/60 (n° 1164)**, 11/45, en 4 ou 5 m, autres sections et **coupe à longueur sur commande**. Téléphone 026 652 22 33, lu–ve 7 h–12 h / 13 h–17 h 15.

Prix de référence du bois, relevés le 9 déc. 2026 dans les deux listes données par jéjé :

| Source | Article | Prix |
|---|---|---|
| [Fournier Bois](https://fournierbois.ch/prix/page/19/) (Ardon VS), liste en ligne, **HT** (+ TVA 8,1 % + RPLP) | **Lambourde épicéa-sapin aboutée, rabotée 4 faces, 30 × 60 × 5 m** (lsar.30.60) | **2.50 CHF/m** |
| idem | Lambourde aboutée rabotée 25 × 55 / 20 × 60 / 40 × 60 | 1.95 / 1.95 / 3.20 CHF/m |
| idem | Lambourde épicéa calibrée 27 × 60 × 5 m (lsr.27.60, rabotage non précisé) | 1.60 CHF/m |
| idem | Menuiserie épicéa aboutée rabotée 24 × 85 × 5,35 m | 4.70 CHF/m |
| [Artibois](https://www.artibois.ch/files/375/Produits%20de%20construction/Listes%20de%20prix%20Artibois/Liste%20de%20prix%20-%20Bois%20de%20construction.pdf) (liste « Bois de construction », V. 10.03.2025) | seulement des carrelets à partir de 60 × 80 (ossature aboutés 720 CHF/m³ brut, duo NVI 805–835 CHF/m³) | **rien en latte 27/60** |
| Hornbach.ch (pour comparer, TTC) | cadre épicéa raboté 28 × 60 × 2,5 m | 4.36 CHF/m |

La lambourde **30 × 60 aboutée rabotée de Fournier** est l'équivalent le plus proche de la latte 27/60 de Codourey. Le plan reste en 27/60 (Codourey est à Romont) ; si tu prends du 30 × 60, mets `T = 30` dans le script : seules les longueurs des traverses et des côtés changent de quelques mm, la rainure reste 5 × 10 (12,5 de bois de chaque côté). Une scierie comme Codourey devrait être dans le même ordre de prix (≈ 2,5–3 CHF/m) : le chiffrage ci-dessous prend le prix Fournier.

| Article | Où | Qté | Total (≈ CHF) |
|---|---|---|---|
| Latte épicéa rabotée 27/60 (ou lambourde aboutée rabotée 30/60), 5 m | Codourey, ou Fournier à 2.50 HT/m (2.70 TTC) | 6 × 5 m | ≈ 85 (avec RPLP 4 %) |
| Latte rabotée 20/44, 5 m (battement, butées) | Fournier 1.70 HT/m | 1 | ≈ 10 |
| PMMA XT clair 4 mm coupé, 3,06 m² | [material-shop.ch](https://material-shop.ch/plexiglas-acrylglas/platten-plexiglas/farblos-plexiglas/plexiglas-xt-allround-farblos-0a000/) à 78.30/m² + port encombrant 39.50 (≈ 15 kg) | | ≈ 280 |
| PC massif clair 4 mm coupé, 0,50 m² | [faserplast.ch](https://faserplast.ch/platten/pc-platte) dès 119/m² (port offert dès 50) | | ≈ 60 |
| 2 charnières piano 32 mm (1 m, recoupées à 618) | quincaillerie | | ≈ 20 |
| 2 poignées, 2 aimants de fermeture | quincaillerie | | ≈ 15 |
| Vis 5×80 (≈ 50), 4×16 (≈ 60), 8 équerres acier | quincaillerie | | ≈ 30 |
| Colle D3, vernis ou huile dure 0,75 L | | | ≈ 40 |
| Cordon mousse Ø 3 (≈ 25 m), mousse adhésive, brosse adhésive | | | ≈ 40 |
| Passe-câble à brosse Ø 110, grille Ø 100 | | | ≈ 25 |
| 2 fraises carbure Ø 4 droites | | | ≈ 20 |
| **Total conseillé (PMMA 4 + portes PC 4)** | | | **≈ 620** |

- **PMMA 3 mm** au lieu de 4 (rainure 4) : 3,06 m² × 58.80 + port ≈ 220, soit **≈ 560 CHF**. Le toit en 3 mm fléchit davantage (portée ≈ 600 entre traverses, ça reste acceptable).
- **Budget** : toit + arrière en [PC alvéolaire 1500 × 700 × 4,5 Hornbach](https://www.hornbach.ch/de/p/precit-polycarbonat-hohlkammerplatte-stegplatte-klar-1500-x-700-x-4-5mm/7413747/) à 10.90 (3 plaques, rainure 5,5) et PMMA 4 seulement sur les côtés : **≈ 510 CHF**. Le toit et l'arrière sont alors translucides, pas transparents.
- Les **portes en PC** ne sont pas négociables : c'est la vitre devant l'opérateur.

## 8. Ordre de travail

1. Appeler Codourey avec la liste de coupe (§ 5) pour un prix et la coupe à longueur. Laisser le bois 1 à 2 semaines dans l'atelier avant d'usiner.
2. Monter la CNC, la régler, faire les premiers essais **sans capot** avec les protections du § 2.
3. Commander le plexi et le PC, **mesurer leur épaisseur réelle**, régler la largeur de rainure sur une chute.
4. Rainurer toutes les lattes, puis faire les tenons. Vernir les pièces **avant** le montage (pas dans les rainures).
5. Monter chaque cadre (3 côtés collés, vitre + cordon, 4e traverse vissée). Contrôler les diagonales.
6. Poser les côtés et l'arrière sur le plateau autour de la machine, les visser entre eux, poser le toit, puis les portes et leurs réglages. Fixer au plateau avec les équerres.
7. Arrêt d'urgence sur l'extérieur (bien accessible), aspiration, et en option un contact de porte sur l'entrée « feed hold » de la PiBot et un ruban LED 24 V sous le toit.
