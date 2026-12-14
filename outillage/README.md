# Outillage : fraises, forets et données de coupe (cncfraises.fr)

Analyse du site [cncfraises.fr](https://www.cncfraises.fr/) faite le 12 décembre 2026 pour la CNC
(course 700 × 520 × 100 mm, broche carrée 2,2 kW à air, 24 000 tr/min, pinces **ER20**),
usages visés : aluminium, bois/MDF, plastiques, gravure, perçage, filetage fraisé.
Rien n'a été commandé. Prix relevés sur le site le 12.12.2026, à revérifier avant de commander.

| Fichier | Contenu |
|---|---|
| `README.md` | Ce document : ce que propose le site, liste d'achat de départ, données Fusion 360, import dans l'interface |
| `outils_depart_cncfraises.json` | Les 9 fraises principales de la liste, au format de la bibliothèque d'outils de l'interface |
| `fusion_vers_interface.mjs` | Convertit une bibliothèque Fusion 360 (.json) vers la bibliothèque SQLite de l'interface |
| `exemples/FC2DA600-Fusion360.json` | Exemple réel de fichier exporté par paramCoupe (fraise FC2DA600) |
| `sources/outils_depart.py` | Génère le JSON et le tableau des paramètres ci-dessous |

---

## 1. Ce qu'on trouve sur le site

**Le site** est une boutique PrestaShop française (Balleroy-sur-Drôme, Normandie), outils carbure en stock,
expédition en 48 h, fiche par famille avec un tableau des références (Ø coupe, Ø queue, longueur utile LU,
longueur totale LT, prix, stock).

**Familles utiles pour nous :**

| Famille | Pour quoi | Queues |
|---|---|---|
| Fraises 1 dent spéciale aluminium / 1 dent DLC queue 6 mm | Alu, Dibond, PMMA, PEHD, POM | 3,175 et 6 |
| Fraises 2 et 3 dents Aluminium DLC | Alu (détourage, finition), plastiques | 6 et 8 |
| Fraises 2 dents universelles, FishTail EVO, compression EVOBLACK | Bois, MDF, contreplaqué, mélaminé | 3,175 à 8 |
| Fraises à surfacer Ø16 / Ø32 | **Surfacer le plateau martyr** (12,90 €) | 6 |
| Hémisphériques (ball nose) | Usinage 3D | 3,175 à 8 |
| Chanfrein 90° 3 dents, à rayonner | Ébavurer, chanfreiner les pièces alu | 4 à 8 |
| Fraises à fileter M3 à M8 1 dent DLC | **Filetage fraisé** dans l'alu (G2/G3 hélicoïdal) | 4 et 6 |
| Forets carbure DLC DIN 6535HA | Perçage alu/plastique, avant-trous de filetage | 4 à 8 |
| Javelots (gravure en V), javelots 1 dent EVOMAX, pointe diamant | Gravure, V-carving, gravure sur alu/inox | 3,175 / 6 |
| Pinces et écrous ER11/16/20/25 DIN 6499B | **Pinces ER20** 3,175 à 12 mm (10,90 € pièce) | – |
| Microlubrification V2.1 (89,90 €), huile soluble Igol (8,90 €) | Lubrifier l'alu | – |
| Packs (EasyStart 10 outils 59,90 €, 1 dent, 2 dents, V-carving) | Débuter, tout en queue 3,175 | 3,175 |

**Ressources gratuites :**
- **paramCoupe V2** (<https://paramcoupe.cncfraises.fr>) : on tape une référence CncFraises, on choisit la
  limite de broche (8k/12k/24k/30k), il donne pour chaque matière n (tr/min), Vf (mm/min) et ap (mm) selon
  4 niveaux de rigidité. Seules les fraises « de taille » 1/2/3 dents y sont ; pour les javelots, fraises
  à fileter, chanfreins et denture diamant, les paramètres sont sur la fiche produit ou dans le livret fourni.
- Guide « débutant » PDF (35 pages, écrit pour la CNC 3018 : FAO, G-code, choix des fraises, projet complet).
- Pages « Définir les paramètres de coupe » et « Trucs et astuces ».

**Livraison en Suisse** (page Livraison) : Colissimo contre signature, **gratuit dès 130 €**, sinon 14,15 € à
21,00 € HT selon le poids (lettre suivie 9,90 € jusqu'à 80 g), J+5 indicatif. Les tarifs Suisse sont affichés
HT : la TVA française devrait être retirée à la commande (à vérifier au panier). À l'arrivée : TVA suisse 8,1 %
plus les frais de dédouanement de La Poste (estimation 10 à 20 CHF, non vérifiée).

**Robots et conditions :** le `robots.txt` autorise le catalogue et les fiches (il bloque panier, compte,
recherche, téléchargements). J'ai lu une vingtaine de pages et interrogé paramCoupe pour 10 références,
avec des pauses, sans copier le catalogue. Un « scraping complet » n'a pas d'intérêt : on n'utilisera
qu'une vingtaine d'outils, et paramCoupe calcule les valeurs à la demande.

## 2. Données Fusion 360 : oui, via paramCoupe

Confirmé : la page paramCoupe annonce un **export « bibliothèque » vers Fusion 360** (CamBam et FreeCAD
« bientôt »). Ce n'est pas un fichier global téléchargeable : on génère **un fichier par référence**
(bouton Fusion 360 sous les paramètres). J'ai reproduit l'appel pour la FC2DA600 :
[`exemples/FC2DA600-Fusion360.json`](exemples/FC2DA600-Fusion360.json).

Contenu du fichier (format bibliothèque Fusion, `version: 36`) :
- **un outil par matière** (ici « FC2DA600 Thermoplastiques/PVC » = T1 et « FC2DA600 Aluminium » = T2) ;
- géométrie : `DC` Ø coupe, `NOF` nombre de dents, `LCF` longueur utile, `OAL` longueur totale,
  `SFDM` Ø queue, `LB` longueur sous attache, type `flat end mill`, carbure, vendeur `CNCFRAISES`,
  lien vers la fiche ;
- un preset de coupe : `n` et `v_f`, mais **plongée, rampe et entrée = même avance que la coupe**
  et arrosage désactivé → à corriger dans Fusion (plongée ~30 %) ;
- calculé avec la limite de broche choisie dans paramCoupe ; **ap n'est pas dans le fichier**.

**Ce qu'il faut savoir sur les valeurs paramCoupe pour notre machine :**
- Formules : n = Vc × 1000 / (π × Ø), Vf = n × Z × fz, ap = k × Ø avec k = 0,1 (3018), 0,4 (Shapeoko et
  clones), **0,6 (structure alu rigide sur rails supportés = notre machine)**, 1 (machines lourdes).
  Commencer à k = 0,4, monter vers 0,6 une fois la machine réglée.
- En **aluminium, Vc = 120 m/min** pour toutes les fraises : c'est prudent. Avec une Ø6 on tombe à
  6 366 tr/min, **sous le minimum d'une broche à air (~8 000 tr/min)**, où elle chauffe et n'a plus de
  couple. Pour l'alu, privilégier **Ø3 à Ø4** (12 700 et 9 500 tr/min) ou remonter n à 8 000 tr/min en
  gardant fz (c'est ce que fait le tableau ci-dessous et le convertisseur).
- Le calculateur de l'interface (`interface/public/calcul.js`) part de Vc 250 m/min en alu : plus
  agressif que paramCoupe. Les deux sont des points de départ ; garder le plus prudent au début.

### Paramètres de départ (paramCoupe, broche limitée à 24 000, plancher 8 000 tr/min)

| Réf. | Matière | Vc m/min | fz mm | n tr/min | Vf mm/min | ap k0,4 / k0,6 mm | Note |
|---|---|---|---|---|---|---|---|
| FC1D6_3_12_DLC | Aluminium | 120 | 0.013 | 12732 | 166 | 1.2 / 1.8 |  |
| FC1D6_3_12_DLC | Thermoplastiques/PVC | 200 | 0.038 | 21221 | 806 | 1.2 / 1.8 |  |
| FC1D6_3_12_DLC | Panneau Composite Alu | 120 | 0.07 | 12732 | 891 | 1.2 / 1.8 |  |
| FC1D6_4_12_DLC | Aluminium | 120 | 0.018 | 9549 | 172 | 1.6 / 2.4 |  |
| FC1D6_4_12_DLC | Thermoplastiques/PVC | 200 | 0.048 | 15915 | 764 | 1.6 / 2.4 |  |
| FC2DA600_300 | Aluminium | 120 | 0.013 | 12732 | 331 | 1.2 / 1.8 |  |
| FC2DA600_300 | Thermoplastiques/PVC | 200 | 0.038 | 21221 | 1613 | 1.2 / 1.8 |  |
| FC2DA600 | Aluminium | 120 | 0.023 | 8000 | 368 | 2.4 / 3.6 | remonté à 8k (paramCoupe : 6366 / 293) |
| FC3DA600 | Aluminium | 120 | 0.023 | 8000 | 552 | 2.4 / 3.6 | remonté à 8k |
| FC3DA600 | Thermoplastiques/PVC | 200 | 0.078 | 10610 | 2483 | 2.4 / 3.6 |  |
| FC1DA3008 | Thermoplastiques/PVC | 200 | 0.038 | 20051 | 762 | 1.3 / 1.9 |  |
| FC1DA3008 | Aluminium | 120 | 0.013 | 12031 | 156 | 1.3 / 1.9 |  |
| FC2DH600 | MDF | 300 | 0.027 | 15915 | 859 | 2.4 / 3.6 |  |
| FC2DH600 | Contreplaqué | 350 | 0.024 | 18568 | 891 | 2.4 / 3.6 |  |
| FC2DH600 | Bois dur | 300 | 0.022 | 15915 | 700 | 2.4 / 3.6 |  |
| FCCOMP625EB | Contreplaqué | 350 | 0.024 | 18568 | 891 | 2.4 / 3.6 |  |
| FCCOMP625EB | Melamine/Agglo | 200 | 0.06 | 10610 | 1273 | 2.4 / 3.6 |  |
| FC2D3012FTEVO | MDF | 300 | 0.018 | 24000 | 864 | 1.3 / 1.9 | plafonné 24k |
| FC2D3012FTEVO | Contreplaqué | 350 | 0.016 | 24000 | 768 | 1.3 / 1.9 | plafonné 24k |

Avance de plongée conseillée : environ 30 % de Vf. Ces valeurs sont des points de départ indicatifs
(CncFraises décline toute responsabilité) : écouter la coupe et ajuster.

## 3. Liste d'achat de départ (rien commandé)

Choix : **queue 6 mm** dès que possible (plus rigide, même pince ER20), 3,175 mm pour les petits outils.
Prix TTC France affichés sur le site.

| # | Réf. | Outil | Usage | Prix € |
|---|---|---|---|---|
| 1 | FC1D6_3_12_DLC | Fraise 1 dent Ø3 LU 12, queue 6, DLC | Alu : poches, rainures, contours fins | 28,90 |
| 2 | FC1D6_4_12_DLC | Fraise 1 dent Ø4 LU 12, queue 6, DLC | Alu : contours, poches plus grandes | 27,90 |
| 3 | FC2DA600_300 | Fraise 2 dents Ø3 LU 9 alu DLC, queue 6 | Alu : finition des petits contours | 20,90 |
| 4 | FC3DA600 | Fraise 3 dents Ø6 LU 18 alu DLC | Alu : finition de flancs, surfaçage alu | 23,90 |
| 5 | FC2DH600 | Fraise 2 dents Ø6 LU 25 hélicoïdale | Bois, MDF, plastiques | 27,90 |
| 6 | FCCOMP625EB | Fraise compression Ø6 LU 25 EVOBLACK | Contreplaqué/mélaminé sans éclats dessus/dessous | 32,90 |
| 7 | FC2D3012FTEVO | Fraise 2 dents Ø3,175 LU 12 Fishtail | Bois/MDF détails, fonds plats | 12,90 |
| 8 | FAS630 | Fraise à surfacer Ø32, queue 6 | **Surfacer le plateau martyr MDF** | 12,90 |
| 9 | FC1DA3008 | Fraise 1 dent Ø3,175 LU 8 spéciale alu | PMMA, PEHD, POM, acétate (et alu) | 10,90 |
| 10 | PJ1D30EVOMAX | Javelot 1 dent 30° pointe 0,1 | Gravure fine (alu, plastique, PCB) | 11,90 |
| 11 | PJ90_CARBURE | Javelot 90° pointe 0,2 | V-carving, chanfreins dans le bois | 5,50 |
| 12 | FC3DCHANF690 | Fraise à chanfreiner 90°, queue 6 | Chanfreins et ébavurage des pièces alu | 17,90 |
| 13 | MC2.5-10-4-DLC | Foret carbure DLC Ø2,5 (queue 4) | Avant-trou M3 | 9,90 |
| 14 | MC4.2-24-6-DLC | Foret carbure DLC Ø4,2 (queue 6) | Avant-trou M5, passage M4 | 18,90 |
| 15 | MC5-28-6-DLC | Foret carbure DLC Ø5 (queue 6) | Avant-trou M6 | 19,90 |
| 16 | FCAF1DM5 | Fraise à fileter M5 1 dent DLC (queue 4) | Filetage fraisé M5 | 23,90 |
| 17 | FCAF1DM6 | Fraise à fileter M6 1 dent DLC (queue 6) | Filetage fraisé M6 | 27,90 |
| 18 | Pinces ER20 | 3,175 / 4 / 6 / 8 mm DIN 6499B (4 × 10,90) | Tenir les outils ; la Ø6 sert aussi au palpeur | 43,60 |
| 19 | Huile soluble Igol | Huile de coupe soluble | Alu (le site recommande de lubrifier) | 8,90 |
| | | | **Total départ (19 lignes)** | **387,40** |

Estimation livré en Suisse : 387,40 € TTC ≈ **322,80 € HT** si la TVA française est retirée, port offert
(> 130 €), soit ≈ 300–305 CHF + TVA suisse 8,1 % (≈ 25 CHF) + dédouanement La Poste (≈ 10–20 CHF)
→ **≈ 335–350 CHF** (taux de change approximatif 0,93–0,95 CHF/€).

**Kit minimal** si on veut commencer petit (≈ 198 € TTC, port toujours offert) : lignes 1, 3, 5, 8, 11,
12, 14, 16, 3 pinces ER20 (3,175 / 4 / 6) et l'huile.

**Avant de commander, vérifier :**
- si la broche est livrée avec des pinces ER20 (beaucoup de kits 2,2 kW en ont un jeu) → retirer la ligne 18 ;
- le diamètre de la tige du palpeur 3D (si ce n'est pas 6 mm, prendre la pince ER20 correspondante) ;
- le stock : la FC2DA800 (Ø8) et le foret Ø3,3 (avant-trou M4) étaient en rupture le 12.12.

**Options à ajouter plus tard :**
- FC2DS600 hémisphérique Ø6 (27,90 €) pour le 3D ;
- fraises à fileter M3/M4 (21,90 €) + foret Ø3,3 (11,90 €, en rupture), M8 (27,90 €) + foret Ø6,8 (28,90 €) ;
- microlubrification V2.1 (89,90 €, pompe à air incluse, pas besoin de compresseur) : utile pour l'alu ;
- outil de gravure à pointe diamant OGD (89,90 €) pour graver alu/inox par rayure, broche arrêtée ;
- Pack EasyStart (59,90 €, 10 outils queue 3,175) si on veut des fraises « consommables » pour apprendre ;
- écrou ER20 de rechange (10,90 €).

## 4. Import dans la bibliothèque d'outils de l'interface

Oui, c'est possible et c'est prêt à essayer. La bibliothèque de l'interface (`interface/outils.js`, PR #32)
stocke : n°, nom, type, Ø, dents, longueur utile, sortie de pince, matière, revêtement, notes, vitesse et
avance conseillées, matière usinée. Le fichier Fusion contient tout sauf le revêtement et la sortie de pince
(qu'on mesure de toute façon avec le capteur d'outil).

**Deux façons de remplir la bibliothèque :**

```bat
:: 1) Les 9 fraises de la liste (déjà converties), numérotées à partir de T10
node outillage\fusion_vers_interface.mjs outillage\outils_depart_cncfraises.json --base interface\donnees\outils.sqlite --depart 10

:: 2) N'importe quel fichier Fusion 360 exporté depuis paramCoupe (ou un autre fabricant)
node outillage\fusion_vers_interface.mjs C:\Users\...\Downloads\FC2DA600-Fusion360-xxxx.json --base interface\donnees\outils.sqlite --depart 20
```

- Lancer l'interface une fois avant (elle crée la base), puis l'arrêter pendant l'import.
- Sans `--base`, le script affiche seulement les outils convertis (pour vérifier).
- Correspondance Fusion → interface : `DC` → Ø, `NOF` → dents, `LCF` → longueur utile, type
  `flat/ball/chamfer/drill/tapered/thread mill` → plate/hémisphérique/chanfrein/foret/gravure/filetage,
  `n` et `v_f` → vitesse et avance conseillées (ramenées entre 8 000 et 24 000 tr/min à fz constant),
  matière = fin de la description paramCoupe.
- Testé ici avec Node 22 sur une base créée par `interface/outils.js` : 9 + 2 outils ajoutés et relus.

**Suite proposée :**
1. Ajouter dans l'interface un bouton « Importer une bibliothèque Fusion 360 (.json) » qui utilise la même
   conversion (pas de ligne de commande), et une colonne « référence fournisseur + lien ».
2. Proposer dans le calculateur un choix « valeurs fabricant (paramCoupe) / valeurs prudentes maison ».
3. Une fois les outils reçus : mesurer la sortie de pince de chacun avec le capteur et compléter la base.
