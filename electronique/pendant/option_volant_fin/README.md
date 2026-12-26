# Pendant « volant fin » : vrai volant 60 mm, boîtier bois de 37 mm, carte soudée par JLCPCB (rév. A, 26 déc. 2026)

Version plus fine du pendant sans écran (`../option_sans_ecran/`, 58 mm en bois). On garde le **vrai volant 60 mm**
(100 crans). Tout le reste passe sur **un seul PCB vissé juste sous la face**, que **JLCPCB livre déjà soudé**.
À la maison, il n'y a plus qu'à brancher le volant et le câble.

![vue](boitier/vue_bois_volant_fin.png)

| | Bois actuel (`option_sans_ecran`) | **Volant fin (ici)** |
|---|---|---|
| Épaisseur | 58 mm (bois), 43 mm (alu 2 pièces) | **37 mm** (bois, 2 pièces) |
| Commandes | volant + 2 sélecteurs rotatifs + ZÉRO + PAUSE + 1 LED | volant + 4 boutons (AXE, PAS, ZÉRO, PAUSE) + 7 LED (X Y Z A, 0,01 0,1 1) |
| Électronique | ESP32 DevKit sur barrettes, à souder soi-même | module ESP32-S3 soudé, **carte assemblée par JLCPCB** |
| Branchements | borniers à vis | prises **JST XH** (fils déjà sertis) |

**Pourquoi 37 mm :** c'est le corps du volant (≈ 28 mm derrière la face (?)) qui fixe l'épaisseur.
Pile : face 6 + corps du volant 28 + marge 3 + couvercle 4 = 37 mm. Après avoir mesuré le volant reçu, on peut
descendre à ≈ 35 mm (changer `D` dans `boitier_volant_fin.py`).

## Fichiers

| Fichier | Contenu |
|---|---|
| `pcb/fabrication/gerber_jlcpcb.zip` | Gerber + perçages pour JLCPCB |
| `pcb/fabrication/bom_jlcpcb.csv` | Liste des composants avec références LCSC (pour l'assemblage) |
| `pcb/fabrication/cpl_jlcpcb.csv` | Position de chaque composant (pour l'assemblage) |
| `pcb/fabrication/drc.txt` | Contrôle KiCad : 0 erreur, 0 liaison manquante (il reste seulement des avertissements de sérigraphie) |
| `pcb/kicad/` | Projet KiCad 7 (schéma + PCB), à ouvrir pour relire ou modifier |
| `pcb/schema_pcb.pdf/.png`, `pcb/pcb_face_composants.png`, `pcb/pcb_dessous.png` | Schéma et vues du PCB |
| `pcb/sources/` | Générateurs Python (`parts.py` = liste unique des composants) ; `build.sh` refait tout (`SKIP_ROUTE=1` réutilise le routage enregistré), `fab.sh` refait les fichiers JLCPCB |
| `boitier/bois_volant_fin_coque.step` | **Coque bois à ouvrir dans Fusion** (face + parois d'un seul bloc, poche par l'arrière) |
| `boitier/bois_volant_fin_couvercle.step` | Couvercle 4 mm |
| `boitier/assemblage_bois_volant_fin.step` | Assemblage complet en couleurs (PCB, volant, boutons, prises, presse-étoupe) |
| `boitier/collisions.txt` | Contrôle de collisions : **aucune collision** (cotes typiques des pièces achetées) |
| `boitier_volant_fin.py` | Générateur CadQuery du boîtier (cotes en tête de fichier) |
| `pendant_volant_fin.ino` | Programme de l'ESP32-S3 (IDE Arduino), **non testé et pas encore compilé** |

## 1. Le PCB (78 × 80 mm, composants sur une seule face)

![PCB](pcb/pcb_face_composants.png)

- **Alimentation :** 24 V par la prise RJ12 de la PiBot (contact 2, VMOT) ou par X3 de l'armoire → convertisseur **TPS560430** (accepte 4 à 36 V) → 5 V pour le volant →
  régulateur 3,3 V pour l'ESP32. Une diode protège si on inverse le + et le −.
- **ESP32-S3-WROOM-1** (module soudé) + prise **USB-C** pour charger le programme + boutons BOOT et RESET.
- **Volant :** prise JST J2 (+5 V, 0 V, A, B). Une diode Schottky + une résistance sur chaque voie : l'ESP32 ne voit jamais le 5 V.
- **Câble vers l'armoire :** prise JST J1 (+24 V, 0 V, TX, RX). TX du pendant → RX de la PiBot, RX du pendant ← TX de la PiBot.
- **Prise RJ12 de la PiBot V5.88 (schéma officiel rév. 2026-08-26, repère RJ1, lu le 26 déc.)** : 1 = GND, 2 = VMOT
  (tension d'alimentation de la PiBot, 24 V chez nous), 3 = +5 V, 4 = TX PiBot (GPIO0), 5 = RX PiBot (GPIO35), 6 = GND.
  TX et RX vont directement à l'ESP32-S3 de la PiBot par 120 Ω : **niveau 3,3 V**, compatible avec le pendant sans adaptation.
  Un **seul câble** suffit donc : fiche RJ12 6P6C côté PiBot → J1 du pendant :

  | J1 pendant | fil | RJ12 PiBot |
  |---|---|---|
  | 1 VIN (+24 V) | rouge | 2 VMOT |
  | 2 GND | noir | 1 et/ou 6 GND |
  | 3 TX_CABLE (sortie du pendant) | jaune | 5 RX PiBot |
  | 4 RX_CABLE (entrée du pendant) | vert | 4 TX PiBot |

  Le contact 3 (+5 V) reste libre. **Avant de brancher :** repérer le contact 1 sur la prise de la carte (le schéma ne dit
  pas de quel côté il est) et vérifier au multimètre, PiBot sous tension et pendant débranché : 24 V entre 2 et 1, ≈ 3,3 V
  entre 4 et 1. Ne jamais tirer le contact 4 (GPIO0 = broche de démarrage) à la masse. Config FluidNC : `uart2` +
  `uart_channel2`, 1 000 000 bauds (`../firmware/config_fluidnc_pendant.yaml`).
- **4 poussoirs 12 × 12 × 12 mm** et **7 LED CMS**. La lumière des LED monte dans la face par une **tige acrylique Ø 3 mm**
  collée dans chaque trou (la LED est 14 mm sous la surface).
- Les 2 coins du bas sont échancrés : les vis du couvercle passent à côté du PCB.

Routage automatique (freerouting) puis contrôle KiCad : 0 erreur. Le routage de l'alimentation n'est pas optimisé
(courant faible, ≈ 0,1 A), il vaut la peine de le faire relire.

## 2. Commander la carte soudée chez JLCPCB (≈ 50–65 CHF livrés pour 2 cartes)

1. Sur jlcpcb.com, « Order now », charger **`gerber_jlcpcb.zip`**. Garder 2 couches, 1,6 mm, quantité 5.
2. Activer **« PCB Assembly »** : type **Economic**, **Top side**, quantité **2** (minimum), « Confirm Parts Placement » coché.
3. Charger **`bom_jlcpcb.csv`** puis **`cpl_jlcpcb.csv`**. Vérifier que chaque ligne trouve sa pièce LCSC et qu'elle est en stock.
   Si une pièce manque, en choisir une équivalente (même boîtier, même valeur).
4. Sur l'aperçu 3D, **regarder l'orientation** de la prise USB-C, des 2 régulateurs (U1, U3), du module et des LED.
   Les rotations sortent de KiCad ; JLCPCB les corrige si besoin lors de la confirmation.
5. Les 6 pièces traversantes (4 poussoirs, 2 prises JST) sont soudées à la main par JLCPCB (option comprise dans le devis).

Estimation (à confirmer par le devis, prix USD de déc. 2026) :

| Poste | ≈ USD |
|---|---|
| 5 PCB nus 78 × 80 | 2–5 |
| Mise en route assemblage Economic + pochoir | 9,7 |
| Pièces « étendues » (6 × 3,07 : module, TPS560430, inductance, USB-C, JST, poussoirs) | 18,4 |
| Soudure manuelle des traversants | ≈ 4,5 |
| Composants pour 2 cartes (module ≈ 3,5 pièce) | ≈ 11–13 |
| Port vers la Suisse (Global Standard) | ≈ 10–20 |
| **Total** | **≈ 55–70 USD ≈ 50–65 CHF** |

Sous ≈ 62 CHF de marchandise, la TVA d'importation (moins de 5 CHF) n'est en principe pas perçue.

## 3. À acheter à côté (AliExpress / quincaillerie, ≈ 25–30 CHF)

| Pièce | Remarque | ≈ CHF |
|---|---|---|
| Volant MPG 60 mm 100 PPR 5 V | celui déjà choisi (annonce 1005006353440150), 4 fils utilisés : +5 V, 0 V, A, B | 10–15 |
| 2 câbles JST XH 4 broches femelle, déjà sertis (« XH2.54 4P ») | un pour le volant, un pour le câble de l'armoire | 2 |
| Tige acrylique (PMMA) transparente Ø 3 mm, 10 cm | 7 bouts de 13,5 mm, collés | 2–3 |
| 4 capuchons ronds pour poussoir 12 × 12 (tige carrée) | Ø 11,5–12 mm (?) | 2 |
| Presse-étoupe M12 × 1,5 (câble 3–6,5 mm) | dans la paroi du bas | 1 |
| 4 vis à bois 2,5 × 10 (PCB), 4 vis à bois 3 × 16 tête fraisée (couvercle), 3 vis M4 + écrous (volant) | | 2 |
| Bloc de bois dur 95 × 180 × 37 (chêne, noyer, hêtre) + contreplaqué 4 mm | ou 2 planches collées | 5–10 |

Câble : 4 fils souples blindés ≈ 0,14–0,25 mm² + une fiche RJ12 6P6C sertie côté PiBot (pince RJ11/RJ12) ; le 24 V vient de la prise RJ12.

**Total du pendant :** ≈ 75–95 CHF (carte soudée comprise).

## 4. Le boîtier bois (Fusion)

![poche](boitier/vue_poche_bois_volant_fin.png)

- **Coque :** un bloc 95 × 180 × 37. Par l'arrière : feuillure du couvercle (4 mm), poche niveau 1 jusqu'au dessus du
  PCB, poche niveau 2 jusqu'à la face (il reste 6 mm) en laissant les 4 plots du PCB. Angles intérieurs R 6 :
  **fraise Ø 10 ou Ø 12 avec ≥ 32 mm de coupe**. Puis retourner : découpe du volant Ø 62, 3 trous Ø 4,3,
  4 trous Ø 13 (boutons), 7 trous Ø 3,1 (tiges des LED), gravures (fraise en V), chanfrein 1 mm.
- **Presse-étoupe :** trou Ø 12,2 dans la paroi du bas, à la perceuse à colonne (écrou à l'intérieur).
- **Couvercle :** contreplaqué 4 mm dans la feuillure, 4 vis à bois 3 × 16 tête fraisée.
- Le fichier `assemblage_bois_volant_fin.step` montre où tout se place. Contrôle : **aucune collision**.

![éclatée](boitier/vue_eclatee_bois_volant_fin.png)

## 5. Montage

1. Charger le programme **avant** de visser le PCB (USB-C côté face, voir l'en-tête de `pendant_volant_fin.ino`).
   Régler `NB_AXES` (3 ou 4). Tester les LED et les boutons sur la table, câble de l'armoire branché.
2. Coller les 7 tiges acryliques dans la face (elles s'arrêtent à ≈ 0,5 mm des LED).
3. Visser le volant sur la face (3 vis M4), câbler ses 4 fils sur la fiche JST du volant : **+5 V, 0 V, A, B**.
4. Visser le PCB sur les 4 plots, poser les capuchons des poussoirs, brancher les 2 fiches JST.
5. Passer le câble par le presse-étoupe, fermer le couvercle.

Utilisation : **AXE** (court) : ARRÊT → X → Y → Z → (A) ; long : ARRÊT. **PAS** : 0,01 → 0,1 → 1 mm. **ZÉRO** (appui 1 s) :
zéro de l'axe choisi. **PAUSE** : pause / reprise. Les 3 LED de pas clignotent : FluidNC ne répond pas.
Les 4 LED d'axe clignotent vite : alarme.

## 6. Version moderne (rév. B) pour Fusion 360

Dossier `moderne/` : même carte, mêmes perçages, même épaisseur 37 mm, style plus moderne, **vrais modèles 3D** des composants.
Voir `moderne/README.md`. Fichier à ouvrir dans Fusion : `moderne/sortie/assemblage_pendant_moderne.step`.

## 7. Points ouverts (?)

- Cotes réelles du volant (corps, bornier, entraxe des vis) : à mesurer à réception, puis relancer `boitier_volant_fin.py`.
- Hauteur des capuchons des poussoirs : ils doivent dépasser ≈ 2 mm (sinon cale sous le PCB ou poussoir 12 × 12 × 13).
- Brochage RJ12 de la PiBot V5.88 : trouvé (schéma officiel, voir § PCB) ; reste à repérer physiquement le contact 1 sur la carte.
- Programme non compilé ici (l'outil Arduino n'a pas pu télécharger le paquet ESP32 dans ce conteneur) : le compiler
  une fois sur le PC avant de commander, pour vérifier.
- Stocks LCSC : vérifiés seulement au moment du devis JLCPCB.
