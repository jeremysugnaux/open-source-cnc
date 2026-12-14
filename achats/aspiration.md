# Aspiration des copeaux de la CNC

Note du 12 décembre 2026. Rien n'est commandé. Prix relevés le 12 décembre 2026 sur les pages indiquées.

## Besoin

- Matières : bois, MDF (poussière très fine, nocive), alu (copeaux lourds et coupants, en petite quantité).
- Patin d'aspiration (dust shoe) à petit tuyau, Ø 32 à 38 mm. Avec un petit tuyau, c'est la **dépression** (mbar) qui compte, pas le gros débit d'un extracteur à copeaux Ø 100.
- Filtre au moins **classe L** (poussière fine de MDF). La classe M est la référence pour les poussières de bois dur en atelier pro.
- Démarrage piloté : soit prise automatique sur l'aspirateur, soit relais dans l'armoire commandé par le G-code (M7/M8).
- Pré-séparateur cyclone : garde le filtre propre, la dépression constante, et récupère les copeaux d'alu avant l'aspirateur.

## Le Scheppach DC100 proposé (Galaxus, CHF 87.20)

Fiche constructeur (shop.scheppach.com) : 1200 W, 35 000 tr/min, 215 m³/h (≈ 60 l/s), « 25 kPa », tuyau PVC Ø 100 mm × 2 m, cuve 65 l (sac papier 55 l), cartouche polyester Ø 160 + sac papier « filtration 5 µm », 6,5 kg, ≈ 394 × 390 × 750 mm. Pas de valeur de bruit (Galaxus le tague « bruyant »).

Verdict :

- C'est en fait un **moteur d'aspirateur** (universel 35 000 tr/min) dans un fût à tuyau Ø 100, pas une vraie turbine d'extracteur à copeaux. Sur un patin Ø 35 il aspirera correctement avec une réduction.
- Points faibles : **aucune classe de poussière certifiée** sur la fiche constructeur (seulement « 5 µm », une annonce UK le dit classe L), donc la poussière fine de MDF ressort en partie ; **pas de prise automatique** ; gros tuyau Ø 100 rigide peu adapté à une chaîne/au portique ; sacs papier consommables.
- Utilisable comme solution économique pour du bois et de petites séances, à condition de travailler porte de l'atelier ouverte et de porter un masque FFP2 pendant le MDF. Pas le meilleur choix pour le MDF régulier.

## Le Scheppach DC500 proposé ensuite (Galaxus, CHF 133.–)

Fiche constructeur (shop.scheppach.com) : moteur **à induction 550 W, 2900 tr/min** (turbine d'extracteur), **1150 m³/h**, dépression **900 Pa = 9 mbar** (légende d'image), tuyau Ø 100 × 2 m, bouche Ø 90/96, filtre textile 1 m² sans indication de finesse ni de classe, sac de récupération PE 75 l, 15 kg, **1430 × 650 × 446 mm**. Pas de valeur de bruit (moteur à induction : nettement moins aigu qu'un aspirateur).

Verdict : **à éviter pour la CNC avec patin Ø 32–38.** C'est un vrai extracteur à copeaux : énorme débit mais seulement 9 mbar, contre 220 à 280 mbar pour un aspirateur. Dès qu'on réduit à Ø 35 avec quelques mètres de tuyau, le débit s'effondre et le patin n'aspire presque plus. Filtre sans classe (la poussière fine de MDF ressort), pas de prise automatique, haut et encombrant. Il serait adapté à une scie sur table ou une raboteuse avec tuyau Ø 100 tout du long, ou à une CNC avec un patin Ø 100 dédié.

## Le DeWalt DXVCS003 (Galaxus, CHF 68.90)

Ce n'est **pas un aspirateur** : c'est un **séparateur cyclonique** sans moteur, cuve inox 38 l (34 l utiles selon la fiche), raccords Ø 64 mm, débit d'air 44 l/s, « 99 % des matériaux séparés avant le filtre ». Il se place entre le patin et n'importe quel aspirateur.

Verdict : **bon complément**, recommandé quel que soit l'aspirateur choisi. Il faut deux réductions Ø 64 → Ø 35/36 (souvent fournies, sinon ≈ 10 CHF ou impression 3D). Encombrement à prévoir à côté de l'aspirateur.

## Comparatif

| Modèle | Prix CHF | Dépression | Débit | Tuyau | Filtre | Prise auto | Bruit | Remarque |
|---|---|---|---|---|---|---|---|---|
| Scheppach DC500 | 133.– (Galaxus) | **9 mbar** | 1150 m³/h (320 l/s) | Ø 100 | textile, pas de classe | non | ? | extracteur à copeaux, 1,43 m de haut, 15 kg |
| Scheppach DC100 | 87.20 (Galaxus) | « 25 kPa » | 60 l/s | Ø 100 | 5 µm, pas de classe | non | ? (bruyant) | moteur aspi dans fût 65 l |
| **Einhell TE-VC 2230 SACL** | 211.– (Digitec, version EX) / 240.95 (Fust) | 220 mbar | ? | Ø 36, 3 m | **L** | **oui, 2000 W** | 72 dB(A) | décolmatage auto, 8,35 kg, cuve inox 30 l |
| Kärcher WD 6 P S V-30/8/22/T | 280.– (Galaxus) | 280 mbar | 75 l/s | Ø 35 | plissé cellulose, pas de classe | oui, 100–1000 W | 74 dB(A) | décolmatage bouton, 9,6 kg, 418 × 382 × 693 |
| Bosch GAS 35 L SFC+ | 542.40 (Galaxus) / 753.– (Bosch CH) | 254 mbar | 74 l/s | Ø 35, 3 m | **L** | oui | ? | pro, 11,6 kg, décolmatage semi-auto |
| (classe M, ex. Bosch GAS 35 M AFC) | 1457.90 (Galaxus) | — | — | Ø 35 | **M** | oui | — | seulement si beaucoup de MDF/bois dur |

## Recommandation

**Einhell TE-VC 2230 SACL + séparateur DeWalt DXVCS003** ≈ 280–310 CHF :

- classe L, tuyau Ø 36 qui va directement au patin, décolmatage automatique du filtre ;
- prise automatique 2000 W intégrée (utile pour une défonceuse ou une ponceuse à main) ;
- le cyclone récupère copeaux de bois et d'alu, le filtre ne se bouche presque plus.

Variante économique : **Scheppach DC100 + DXVCS003** ≈ 156 CHF, en acceptant une filtration moins bonne (masque FFP2 pour le MDF) et le pilotage par l'armoire uniquement.

Variante pro : Bosch GAS 35 L SFC+ si un aspirateur d'atelier durable est voulu aussi pour le reste de l'atelier.

À vérifier avant d'acheter l'Einhell chez Digitec : que la version « EX » à 211.– a bien la prise automatique (Fust la donne pour la version CH à 240.95).

## Option compacte sous la table (demande du 12 déc., 19 h 30)

### Place disponible sous le plateau

D'après la base alu proposée (PR #17, `mecanique/base_alu/sources/base_alu.py`) : dessus de l'étagère basse à 140 + 19 = **159 mm**, dessous des longerons hauts à **795 mm** → **≈ 636 mm de hauteur libre**. L'étagère va de X 40 à ≈ 840 (elle s'arrête avant le coffret, à droite) sur ≈ 1120 en Y → **≈ 800 × 1120 mm au sol**, moins la place du lest (dalles ou sacs). Avec un établi bois, refaire la mesure.

### Modèles compacts classe L à prise automatique

| Modèle | Prix CHF | L × l × H (mm) | Dépression | Débit | Tuyau | Bruit | Prise auto | Poids |
|---|---|---|---|---|---|---|---|---|
| **Makita VC2512L** (25 l) | **191.–** (Galaxus) | 390 × 390 × 530 | 210 mbar | 60 l/s | **Ø 32**, 3,5 m | **64 dB(A)** | oui, 2600 W | 7,0 kg |
| Kärcher NT 22/1 Ap Te L (22 l) | 259.– (Galaxus) | 380 × 370 × 480 | 249 mbar | 72 l/s | Ø 35, 1,9 m | 72 dB(A) | oui | 6,1 kg |
| Einhell TE-VC 2025 SACL EX CH (25 l) | 161.– (Galaxus) | non publié | non publié | — | 3 m | non publié | oui | — |

Tous tiennent sous la table (≈ 100 à 150 mm de marge en hauteur), tuyau sortant à l'avant. Laisser l'air de refroidissement circuler : ne pas les enfermer dans un caisson fermé.

### Cyclone

Le DeWalt DXVCS003 (fût 38 l + couvercle cyclone) dépasse probablement les 636 mm (hauteur non publiée, estimation ≈ 650–700 mm) : à poser à côté de la table, ou le remplacer par un **petit cyclone sur seau de 20 l** (≈ 450–500 mm de haut, ≈ 30–60 CHF, à choisir) qui tient sous la table à côté de l'aspirateur. Ces aspirateurs ont un décolmatage (Kärcher Ap = semi-auto) et peuvent tourner sans cyclone pour du bois ; le cyclone reste conseillé pour l'alu et le MDF.

### Recommandation « sous la table »

**Makita VC2512L** : le plus silencieux (64 dB(A), contre 72 pour les autres), classe L, tuyau Ø 32 qui va directement au patin, 191 CHF. Kärcher NT 22/1 Ap Te L si on veut plus de dépression (249 mbar) pour 68 CHF de plus. Elle remplace l'Einhell TE-VC 2230 SACL dans la recommandation si l'aspirateur doit aller sous la table.

## Pilotage depuis l'armoire (M7/M8)

La prise automatique de l'aspirateur ne convient pas pour la CNC : la broche est alimentée par le variateur dans l'armoire, pas par une prise de l'aspirateur, et on ne branche pas un VFD derrière une prise à détection de courant.

Proposition (non dessinée dans le schéma, à valider) :

- FluidNC : déclarer `coolant: mist_pin: gpio.4` (M7) : sortie MOSFET io.4 de la PiBot (0,5 A max, elle commute le 24 V vers la bobine). M8 (`flood_pin: gpio.5`, io.5) est proposé pour le micro-brouillard (voir `mecanique/lubrification/`, 14 déc). La pompe d'une éventuelle broche à eau n'utilise pas de sortie : elle est sur K1 (voir `mecanique/broche_ronde/`).
- La sortie PiBot commande la bobine 24 V d'un **contacteur modulaire Finder 22.32** (25 A, Conrad 1217470) plutôt qu'un petit relais 6 A : le moteur d'aspirateur a un fort courant d'appel.
- Le contacteur alimente une **prise T13** (prise sur rail DIN ou prise saillie sur le flanc de l'armoire) après K1, protégée par le C10 existant ou une borne fusible dédiée. L'aspirateur reste sur « marche » (ou en mode prise automatique désactivé) et démarre/s'arrête avec M7/M9.
- Dans le G-code (post-processeur Fusion 360/gSender) : M7 après M3, M9 en fin de programme. FluidNC n'a pas de temporisation d'arrêt ; ajouter `G4 P5` avant M9 si on veut vider le tuyau.
- Alternative sans armoire : prise télécommandée/connectée sur le Pi (plus tard).

Consommation : 1400 W aspirateur + 2,2 kW broche ≈ 16 A sur une seule prise 10 A CH → **brancher l'aspirateur sur une autre prise murale** si la broche tourne fort, ou garder la prise T13 de l'armoire sur une ligne séparée. À voir avec l'électricien.

## Sources

- Makita VC2512L : https://www.galaxus.ch/en/s4/product/makita-vc2512l-wet-dry-vacuum-cleaner-industrial-vacuum-cleaners-11650685 ; fiche https://static.toom.de/produkte/bilder/1490640/technisches_datenblatt_1490640.pdf
- Kärcher NT 22/1 Ap Te L : https://www.galaxus.ch/en/s4/product/kaercher-professional-nt-221-ap-te-l-wet-dry-vacuum-cleaner-industrial-vacuum-cleaners-17255742 ; https://www.kaercher.com/at/de/professional/produkte/nt-22-1-ap-te-l-p13786100
- Einhell TE-VC 2025 SACL EX CH : https://www.galaxus.ch/en/s4/product/einhell-nass-trockensauger-te-vc-2025-sacl-ex-ch-wet-dry-vacuum-cleaner-industrial-vacuum-cleaners-54634537
- Scheppach DC500 : https://www.galaxus.ch/fr/s4/product/scheppach-systeme-daspiration-dc500-systeme-daspiration-aspirateur-industriel-23238309 ; https://shop.scheppach.com/en-GB/dust-collector-DC500-scheppach-DIY/59063079969-50
- Scheppach DC100 : https://www.galaxus.ch/fr/s4/product/scheppach-systeme-daspiration-dc100-aspirateur-sec-aspirateur-industriel-23238308 ; https://shop.scheppach.com/en-GB/Dust-collector-DC100-scheppach/5906306901-500
- DeWalt DXVCS003 : https://www.galaxus.ch/fr/s4/product/dewalt-dxvcs003-im-voraus-38l-aspirateur-eau-et-poussiere-aspirateur-industriel-46920872
- Einhell TE-VC 2230 SACL : https://www.digitec.ch/en/s1/product/einhell-te-vc-2230-sacl-ex-wet-dry-vacuum-cleaner-industrial-vacuum-cleaners-54634536 ; https://www.fust.ch/haushalt/staubsauger-reinigungsgeraete/nass-und-trockensauger/einhell-ein-te-vc-2230-sacl-ch-/p/10786196 ; specs https://toom.de/p/nass-trockensauger-te-vc-2230-sacl-1400-w/1491583
- Kärcher WD 6 P S : https://www.galaxus.ch/en/s4/product/kaercher-wd-6-p-s-v-30822t-renovation-wet-dry-vacuum-cleaner-industrial-vacuum-cleaners-19653443 ; https://www.karcher.com/ch/fr/home-garden/produits/wd-6-p-s-v-30-8-22-t-renovation-p16283770
- Bosch GAS 35 L SFC+ : https://www.galaxus.ch/en/s4/product/bosch-professional-gas-35-l-sfc-wet-dry-vacuum-cleaner-industrial-vacuum-cleaners-8220152 ; https://www.bosch-professional.com/ch/fr/products/gas-35-l-sfc-06019C3030
- Bosch GAS 35 M AFC : https://www.galaxus.ch/en/s4/product/bosch-professional-gas-35-m-afc-wet-dry-vacuum-cleaner-industrial-vacuum-cleaners-11131083
