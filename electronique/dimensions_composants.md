# Dimensions des composants de l'armoire (6 déc. 2026)

But : savoir si le coffret **Tibox 500 × 400 × 250** (encore « à décider ») suffit, avec des marges de ventilation correctes.

Légende de la colonne « Source » :

- ✅ **fiche** : lu sur la fiche technique PDF (fabricant ou Conrad) ou sur la fiche produit conrad.ch.
- 🟡 **site** : lu sur la page produit (Conrad, Galaxus, PiBot, Rittal) mais pas sur un plan coté.
- 🔴 **estimé** : pas de fiche fiable, valeur typique ou mesure de forum. À vérifier à réception.

L = largeur (le long du rail DIN), H = hauteur (sur la plaque), P = profondeur (devant la plaque).

## 1. Composants sur la plaque de montage

| Repère | Composant | L × H × P (mm) | Fixation | Distances à respecter | Poids | Source |
|---|---|---|---|---|---|---|
| G1 | Alim Mean Well **XDR-480E-36** (Conrad 3431216, le modèle acheté) | 48 × 125,2 × 125 | rail DIN TS35/7,5 ou 15 | **40 mm au-dessus, 20 mm en dessous, 5 mm à gauche et à droite**, 10–15 cm si voisin chaud (VFD). Montage vertical obligatoire, entrée 230 V en bas, sortie 36 V en haut. Pleine puissance jusqu'à 50 °C, puis déclassement. | à peser | ✅ fiche Mean Well XDR-480E et Conrad ; dégagements : fiche série XDR-E |
| G2 | Alim Mean Well HDR-60-24 (Conrad 1894079) | 52,5 × 90 × 54,5 (3 modules) | rail DIN | **40 mm au-dessus, 20 mm en dessous, 5 mm côtés**, même règle (manuel d'installation HDR) | 190 g | ✅ conrad.ch + manuel HDR |
| K1 | Contacteur Finder 22.32.0.024.4320 (Conrad 1217470) | 17,5 × 84 × 60,8 (1 module) | rail DIN | **9 mm** d'espace conseillé à côté d'un autre contacteur modulaire (>40 °C ou contacts > 20 A) | 100 g | ✅ conrad.ch + notice Finder IB2232 |
| KA1 | Relais Finder 38.51.0.024.0060 (Conrad 503116) | 6,2 × 87,9 × 75,6 | rail DIN | aucune | ≈ 30 g | ✅ conrad.ch |
| F1 | Disjoncteur C10 1P+N (Jumbo/Galaxus, modèle pas choisi) | 18 (compact) ou 36 (2 modules) × ≈ 85 × ≈ 70 | rail DIN | aucune | ≈ 120 g | 🔴 estimé (cotes standard modulaires) |
| U1 | VFD Huanyang 2,2 kW (HY02D223B ou équivalent, kit broche) | ≈ 130 × 175 × 175 (familles 125 × 163 × 170) | 4 vis sur la plaque (entraxes à mesurer) | **5 cm au-dessus et en dessous** (choix de jéjé) ; les forums citent 5 cm sur les côtés et 12 cm en vertical d'après les notices. Ventilateur interne : air de bas en haut. | ≈ 2 kg | 🔴 estimé (forum mycncuk + manuals.plus) |
| A1 | PiBot V5.88 Ultra, carte | 146,5 × 87 (circuit imprimé) | 4 trous Ø 3,5 | — | 110 g | 🟡 site pibot.com |
| A1 | Boîtier PiBot « Electronic Box » (rail DIN) | ≈ 160 × 100 × 45 | rail DIN | laisser ≈ 2 cm devant les connecteurs pour les câbles | — | 🔴 estimé (pas de cotes publiées) |
| — | Carte relais PiBot (relay board du kit) | ≈ 70 × 50 × 20 | entretoises ou dans le boîtier | — | — | 🔴 estimé |
| X1 | Borniers PT2.5 (≈ 30 pièces + couvercles + 2 butées) | 5,2 par bornier → ≈ 160 + 20 = **≈ 180** × ≈ 50 × ≈ 45 | rail DIN | — | — | 🔴 estimé (pas standard PT2.5) |
| — | Rail DIN Delock 35 × 7,5 | 35 de haut, longueur à couper | vis M4 | — | — | 🟡 Galaxus |
| — | Goulotte à fentes (Delock 30 × 30 envisagée) | 30 × 30 en section | vis ou adhésif | sert aussi d'espace de câblage | — | 🟡 Galaxus |

## 2. Composants sur le coffret (porte, flancs)

| Repère | Composant | Dimensions (mm) | Découpe / perçage | Profondeur à l'intérieur | Source |
|---|---|---|---|---|---|
| Q0 | Interrupteur TRU TC-LW26-20 20GS/04-2 (Conrad 3758672), 4 pôles | plaque frontale 65 × 65, 41 devant le panneau | **trou central Ø 10 + 4 trous Ø 4,2 sur un carré de 48 × 48** | corps 43 × 44 derrière le panneau | ✅ fiche (p. 2, « Item no 3758672 ») |
| S1 | Bouton Marche Schneider XB5AA31 | Ø 30 devant | **Ø 22,5** | ≈ 42–52 (avec bloc contact) | ✅ conrad.ch |
| S2 | Bouton Arrêt Schneider XB5AA42 | Ø 30 devant | **Ø 22,5** | ≈ 42–52 | ✅ conrad.ch |
| S0 | Arrêt d'urgence Pizzato ES AC31003 (boîtier à part, IP67) | 80 × 72 × 56 (boîtier) + champignon | fixé à l'extérieur (machine ou coffret), 1 presse-étoupe M16 | aucune (hors coffret) | 🟡 conrad.ch |
| X0 | **Plus utilisée depuis le 24 déc. (câble fixe, presse-étoupe M16).** Embase C14 TRU TC-10088384 (Conrad 2522096), **à encliqueter** (pas de vis) | collerette 31 × 24, corps 27,2 de profondeur | **27,5 × C**, coins R1 ; C = 19,8 (tôle 0,8–1 mm), 19,9 (1–1,25), 19,9 (1,25–1,5), 20,0 (2 mm) → **27,5 × 19,9 pour la Tibox 1,5 mm** | ≈ 27 + cosses 6,3 | ✅ fiche (plan coté) |
| E1 | Ventilateur à filtre Elmeko LV 80 24 V | 80 × 80, 4 mm devant | **68 × 68** (octogonal) + 4 × Ø 3,5 sur 68 × 68 si fixation par vis | **40,5** | ✅ fiche (p. 2) |
| E2 | Grille de sortie Elmeko GV 80 | 80 × 80 × 16 | **68 × 68**, même gabarit | ≈ 12 | ✅ fiche |

Débit du LV 80 en 24 V DC : 15 m³/h à l'air libre, **12 m³/h avec la grille GV 80** (fiche Elmeko). 2,6 W, 42 dB(A).

## 3. Coffret et plaque

| Article | Dimensions (mm) | Source |
|---|---|---|
| Tibox Metal Shield 500 × 400 × 250, acier 1,5 mm, IP66 | H 500 × L 400 × P 250 (extérieur). Intérieur ≈ 495 × 395 × 240 | 🟡 Galaxus (extérieur) / 🔴 intérieur estimé |
| Plaque Rittal KX 1571.800 (« 400 × 400 ») | **375 × 385 × 2** réels : 400 × 400 est la taille du coffret KX auquel elle est destinée | ✅ fiche Rittal |

Point d'attention : la plaque Rittal est percée pour les coffrets Rittal KX. Ses trous ne correspondront sans doute pas aux goujons de la Tibox : prévoir de percer la plaque (ou d'utiliser la plaque fournie avec la Tibox si elle en a une, Galaxus ne le dit pas).

## 4. Bilan de place

### Surface sur la plaque (375 × 385 utiles)

Proposition d'implantation (vue de face, plaque portrait) :

```
 ┌───────────────────── 375 ─────────────────────┐
 │ goulotte 30                                   │
 │┌──────────┐ │ 40 (dégagement alims)           │
 ││          │ │ G1  G2   F1  K1 KA1  (rail 1)   │ ≈ 185 (40 + 125 + 20)
 ││  VFD U1  │ │ 40  52   36  18  6  ≈ 190 mm    │
 ││ 130×175  │ │ 20                              │
 ││ +50 haut │ ├─ goulotte 30 ───────────────────┤
 ││ +50 bas  │ │ PiBot (boîtier ≈160×100)        │ ≈ 100
 │└──────────┘ │ (rail 2)                        │
 │ borniers X1 ≈ 180 (rail 3)  │ goulotte 30     │ ≈ 45
 │ goulotte 30 → presse-étoupes en bas           │
 └───────────────────────────────────────────────┘
```

| Zone | Largeur | Hauteur |
|---|---|---|
| Colonne gauche : VFD + 5 cm dessus/dessous | 130 + ≈ 15 de jeu = 145 | 50 + 175 + 50 = **275** |
| Sous le VFD : borniers (rail 3) + goulotte | 180 (déborde sous la colonne droite) | 45 + 30 = 75 |
| Colonne droite, rail 1 : G1, G2, F1 (36), K1, KA1 + jeux 5/9 mm + 2 butées | ≈ 190 | 40 + 125 + 20 = **185** |
| Colonne droite, goulotte + rail 2 : PiBot | ≈ 160 | 30 + 100 = 130 |
| Goulottes haut / milieu / bas + verticale entre colonnes | 30 | 30 + 30 |
| **Total** | 145 + 30 + 190 = **365 / 375** | gauche 30 + 275 + 75 = **380 / 385** ; droite 30 + 185 + 30 + 130 = **375 / 385** |

### Profondeur (≈ 240 intérieur)

- Plaque + entretoises ≈ 20 → VFD jusqu'à ≈ 195 depuis le fond, alims jusqu'à ≈ 140–155.
- Reste ≈ 45 devant le VFD : **pas de bouton ni d'interrupteur sur la porte en face du VFD** (XB5 ≈ 42–52 de profondeur, Q0 44). Les mettre sur les flancs (comme sur le plan actuel) ou sur la porte en face des alims.
- Ventilateur LV 80 sur un flanc : 40,5 vers l'intérieur, à placer en bas, hors de la colonne VFD ou au-dessus des borniers.

### Chaleur (estimation)

- Pertes : VFD ≈ 4–5 % de la puissance broche (≈ 50 W à 1 kW, ≈ 100 W à 2,2 kW), XDR-240 ≈ 15 W, HDR-60 ≈ 5 W, PiBot + K1 + relais ≈ 5 W → **≈ 75 W en usage courant, ≈ 125 W au maximum**.
- Les parois acier (≈ 0,7 m² utiles, coffret contre un mur) évacuent ≈ 4 W/K ; le LV 80 + GV 80 (12 m³/h) ≈ 4 W/K. Total ≈ 8 W/K.
- Échauffement : ≈ **+9 K** en usage courant, ≈ **+16 K** au maximum. À 25 °C dans l'atelier : 35–40 °C dans le coffret, sous les 50 °C où l'XDR commence à déclasser. OK, mais pas de marge pour un atelier chaud en été. Un LV 100 (plus gros débit) serait plus confortable.

## 5. Conclusion

**Le coffret 500 × 400 × 250 avec la plaque Rittal 375 × 385 suffit tout juste, sans aucune réserve.** Il faut 365 mm sur 375 en largeur et 380 mm sur 385 en hauteur, avec seulement 5 cm de dégagement au-dessus et en dessous du VFD, et en supposant le boîtier PiBot et le disjoncteur aux tailles estimées.

Risques : un VFD un peu plus grand que 130 × 175, une notice Huanyang qui demande 10–12 cm en vertical, une carte relais à loger à part, ou des borniers en plus. Chacun suffit à faire déborder l'implantation.

Recommandation : prendre plutôt un coffret **600 × 400 × 250** (ou 500 × 500 × 250) avec sa plaque. Les 10 cm de plus donnent la marge du VFD, une rangée de borniers libre et de la place pour la carte relais, pour quelques francs de plus. Si jéjé garde la 500 × 400 : implantation ci-dessus, VFD en colonne à gauche, boutons et Q0 sur les flancs, et mesurer le VFD dès sa réception avant de percer quoi que ce soit.

À vérifier à réception : cotes et entraxes du VFD et sa notice (dégagements), taille du boîtier PiBot et de la carte relais, intérieur réel de la Tibox et position de ses goujons, modèle du C10 (18 ou 36 mm).

## Fiches utilisées

Les PDF n'ont pas pu être enregistrés dans le dépôt (le cloud n'a pas accès à ces sites ; lus dans le navigateur de jéjé). Liens dans [`fiches_techniques/LIENS.md`](fiches_techniques/LIENS.md).

## 6. Coffrets plus grands chez Conrad (relevé du 6 déc 2026)

Tous Schneider Spacial S3D (série PanelSeT S3DB), acier 1,5 mm, IP66, IK10, porte pleine avec serrure, **plaque de montage galvanisée et plaque passe-câbles (en bas) fournies**. La plaque Schneider tombe sur les goujons du coffret : rien à percer pour la fixer. Prix TTC lus sur conrad.ch.

| Coffret (H × L × P) | Conrad n° | Prix | Plaque fournie (H × L) | Port | Livraison | Place pour l'implantation (365 × 380 + marges) |
|---|---|---|---|---|---|---|
| **NSYS3D5525P 500 × 500 × 250** | [2972338](https://www.conrad.ch/fr/p/2972338.html) | 125.95 CHF | ≈ 450 × 450 🟡 (NSYMM55, cotes distributeur) | 9.95, pas de majoration encombrant affichée | 8 janv. | **+85 mm en largeur, +70 mm en hauteur** : colonne VFD et colonne alims à l'aise, goulotte verticale possible |
| NSYS3D6425P 600 × 400 × 250 | [2972370](https://www.conrad.ch/fr/p/2972370.html) | 117.95 CHF | 550 × 350 ✅ (NSYMM64, fiche Schneider) | 9.95, pas de majoration affichée | 8 janv. | +170 mm en hauteur mais **largeur 340 / 350** sans goulotte entre les colonnes : serré en largeur |
| NSYS3D6625P 600 × 600 × 250 | [2972418](https://www.conrad.ch/fr/p/2972418.html) | 151.95 CHF | ≈ 550 × 550 🔴 (estimé) | 9.95 **+ 17.00 encombrant** | 8 janv. | très large, VFD à 10 cm et réserve |
| *Comparaison :* Tibox 500 × 400 × 250 + plaque Rittal KX 1571.800 (Galaxus) | — | 38.50 + 22.45 = 60.95 CHF | 385 × 375 ✅, à percer soi-même | port Galaxus | 14–16 déc. | 365 / 375 et 380 / 385 : aucune réserve |
| *Pour mémoire :* NSYS3D5425P 500 × 400 × 250 | [2972307](https://www.conrad.ch/fr/p/2972307.html) | 95.95 CHF | ≈ 450 × 350 🟡 | 9.95 | 8 janv. | plus étroit que la Rittal 375 : trop juste |

Port : la page produit Conrad indique « frais de port CHF 9.95 » et aucune majoration encombrant pour les trois premiers (sauf le 600 × 600). Commandé avec le reste du matériel Conrad, le coffret ne coûte donc pas de port en plus. Non vérifié dans un panier.

**Choix conseillé : NSYS3D5525P 500 × 500 × 250 (125.95 CHF).** Il élargit la plaque là où l'implantation coince (la largeur), plaque et passe-câbles inclus, sans majoration. Le 600 × 400 est 8 CHF moins cher mais reste juste en largeur.

## 7. Ajout du Raspberry Pi (10 déc. 2026)

Pi 4 dans un boîtier rail DIN (≈ 105 × 90 × 60 🔴) + convertisseur Mean Well DDR-15G-5 (17,5 × 93 × 56 ✅). Dans le 500 × 500 il ne rentre qu'à la place de la carte relais PiBot. Proposé : Schneider **NSYS3D6525P H 600 × L 500 × P 250** (Conrad 2972386, 135.95 CHF), plaque ≈ 450 × 550, implantation rév. C. Détails : [`raspberry_pi.md`](raspberry_pi.md).
