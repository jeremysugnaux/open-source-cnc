# Guide de montage pas à pas : de la réception des colis au premier usinage

Rév. A, 10 déc. 2026. Pour la CNC Teys Cocset (version 900 mm, course 700 × 520 × 100) telle qu'elle est commandée dans ce fork : pièces JLCMC + JLCCNC, armoire Schneider 600 × 500, PiBot V5.88 Ultra (FluidNC), 4 moteurs Leadshine iCL57-23, broche 2,2 kW air + VFD Huanyang, interface FigUI en Wi-Fi.

**Comment lire ce guide.** Il suit l'ordre du manuel de l'auteur (`Docs/CNC Assembly Manual - V1.0.pdf`, cité « manuel § x.y ») pour la mécanique, et nos documents pour tout ce que le manuel ne couvre pas (électricité, commande, mise en service). Il ne remplace pas le manuel : il dit **dans quel ordre** faire les choses, **quoi contrôler** et **où sont nos écarts**. Pour chaque étape de mécanique, ouvre la page du manuel indiquée et suis ses figures.

Légende : ☐ à cocher · ⚠️ point de sécurité ou piège · 🔧 outil · 📄 document de référence · ⏱ peut se faire en parallèle.

> ⚠️ **Sécurité, à lire avant tout.** Tout le câblage 230 V (câble d'arrivée, Q0, F1, K1, alimentations, variateur, terre) doit être **contrôlé par un électricien avant la première mise sous tension** (mesure d'isolement, continuité de terre, test du disjoncteur différentiel). Prends rendez-vous tôt, c'est souvent ce qui fait attendre. Pendant tout le montage mécanique, rien n'est branché au secteur (manuel § 2.3).

---

## Sommaire

0. [Avant l'arrivée des colis](#0-avant-larrivée-des-colis)
1. [Réception et contrôle des colis](#1-réception-et-contrôle-des-colis)
2. [Mécanique : bâti, axe Y, portique](#2-mécanique--bâti-axe-y-portique)
3. [Mécanique : vis à billes X et Y](#3-mécanique--vis-à-billes-x-et-y)
4. [Mécanique : chariot X, axe Z, broche](#4-mécanique--chariot-x-axe-z-broche)
5. [Mécanique : moteurs, chaînes, capteurs, graissage](#5-mécanique--moteurs-chaînes-capteurs-graissage)
6. [Support, plateau et fixation de la machine](#6-support-plateau-et-fixation-de-la-machine)
7. [Armoire électrique : perçage et équipement](#7-armoire-électrique--perçage-et-équipement)
8. [Armoire électrique : câblage](#8-armoire-électrique--câblage)
9. [Câbles de la machine](#9-câbles-de-la-machine)
10. [Contrôles hors tension et électricien](#10-contrôles-hors-tension-et-électricien)
11. [Mise sous tension progressive](#11-mise-sous-tension-progressive)
12. [FluidNC, moteurs, homing](#12-fluidnc-moteurs-homing)
13. [Broche et variateur](#13-broche-et-variateur)
14. [Interface FigUI et pendant](#14-interface-figui-et-pendant)
15. [Premiers tests et premier usinage](#15-premiers-tests-et-premier-usinage)
16. [Ensuite](#16-ensuite)
17. [Annexes : couples, frein-filet, graisse, documents](#17-annexes)

Durée indicative (hobby, soirs et week-ends) : réception 1 soir · mécanique 3 à 5 week-ends · armoire 2 à 3 week-ends · câblage machine et mise en service 2 week-ends. L'armoire peut avancer **en parallèle** de la mécanique dès que le colis Conrad est là (⏱).

---

## 0. Avant l'arrivée des colis

| ☐ | Action | 📄 |
|---|---|---|
| ☐ | **Prendre rendez-vous avec un électricien** pour le contrôle de l'armoire (dans ≈ 4 à 6 semaines). | — |
| ☐ | Acheter ce qui bloque le montage : **Loctite 243** (moyen) et **222** (faible), **graisse lithium NLGI 1 ou 2** (SKF LGMT 2, Mobilux EP, Shell Gadus S2 V220), **tournevis dynamométrique 1–10 N·m** avec embouts Allen et Torx, chiffons non pelucheux, isopropanol. | `achats/checklist_finale.md` § 1 (PR #10) |
| ☐ | Vérifier les outils : Allen 1,5 à 5, **Torx T10 / T25 / T30** (vis fraisées JLCMC), clés plates 7 / 8 / 10, pied à coulisse, règle 1 m, mètre ruban, équerre, maillet, ébavureur. Conseillé : comparateur 0,01 + base magnétique. | idem § 1 et 2 |
| ☐ | Pour l'armoire : pince à embouts (AliExpress), **pince pour cosses isolées** (≠ pince à embouts), pince à dénuder, multimètre, tournevis isolés, **foret étagé 4–32**, scie sauteuse + lames métal, limes, bombe zinc. | idem § 3 |
| ☐ | Préparer l'établi de montage : rigide, ≥ 1200 × 1200 mm, accessible des 4 côtés, propre (manuel § 2.2). | manuel § 2.2 |
| ☐ | Boîtes étiquetées pour la visserie (une par type et longueur). | — |
| ☐ | Imprimer : tableau des couples (annexe A ci-dessous), schéma rév. F, plan d'implantation rév. E (coffret 700 × 500). | `electronique/` (PR #25) |
| ☐ | Installer sur le PC : Chrome ou Edge (installateur web FluidNC), QElectroTech (schéma), FreeCAD ou Fusion (CAM). | `achats/checklist_finale.md` § 4 |
| ☐ | Lire en entier le manuel § 2 (outils, sécurité, notation des serrages) et l'annexe A. Retenir le vocabulaire : *hand-tight* (à la main), *snug* (au contact), *final tighten* (couple final). | manuel § 2.4 |

---

## 1. Réception et contrôle des colis

**Règle générale** pour chaque colis : photographier le carton avant de l'ouvrir, noter les dégâts sur le bon du transporteur, ouvrir, comparer à la commande ligne par ligne, ranger par étape de montage. **Garder les factures TVA / dédouanement** (UPS, DHL, Poste) : elles arrivent souvent séparément. Signaler un manque au fournisseur **tout de suite** (les délais de réclamation sont courts).

### 1.1 JLCMC (pièces standard, ≈ 56 lignes)

📄 `achats/JLCMC_BOM_CNC.xlsx`, `achats/jlcmc_bom_panier.csv`, manuel § 3.1.

| ☐ | Contrôle | Attendu |
|---|---|---|
| ☐ | Profilés 40 × 80 « S » | 4 × 900 mm (dont 2 avec trous fraisés, réf. `…L900…LE-Z6…` = profilés du bas) + 2 × 731 mm (portique). Mesurer, vérifier les extrémités (coupe d'équerre, taraudages). |
| ☐ | Profilés 40 × 40 | 4 × 540 mm (traverses) |
| ☐ | Profilés 20 × 40 | 2 × 292 mm (chariot X) + 3 × 156 mm (supports de chaîne) |
| ☐ | **Rails** (ne jamais sortir les patins) | 2 × 898 mm (Y), 2 × 729 mm (X), taille 15, 2 patins chacun ; 2 × 290 mm miniatures (Z), 2 patins chacun. Les patins ont leur cale de transport : **la laisser** jusqu'au montage. |
| ☐ | **Vis à billes** Ø 16 pas 5 (ne jamais dévisser l'écrou du bout) | 2 × 900 (Y), 1 × 731 (X), 1 × 290 (Z), écrous montés, bouts usinés protégés. Vérifier que la vis tourne sans point dur et que l'écrou ne présente pas de jeu axial visible. |
| ☐ | Paliers | 4 × E-FK-12 et 4 × E-FF-12, avec entretoises et écrous de blocage. ⚠️ La description JLCMC inverse les mots « fixe » et « support » : **dans le manuel, FK = palier fixe (côté moteur, avec la plaque MP-009/015), FF = palier flottant (bout libre)**. |
| ☐ | Accouplements | 4 × CXGB D26, alésages 8 et 10 mm |
| ☐ | Moteurs | 4 × Leadshine iCL57-23 (driver intégré). Arbre intact, connecteurs, notice / DIP. |
| ☐ | Entretoises M5 | 16 × L50 (⚠️ le manuel parle de 55 mm : on garde 50, contrôle au montage des moteurs, voir § 5.1) |
| ☐ | Chaîne Y | 1 × BKLR-Q-F50-R100-N22 avec embouts (la chaîne X vient d'AliExpress, § 1.5) |
| ☐ | Équerres et plaques | 12 × TPDC 3534, 6 × TPDC 5014, 6 × TPDD 2040Y, 3 × embouts TPDL 2040 |
| ☐ | Capteurs de fin de course + supports | selon la commande (6 capteurs inductifs M12 24 V). Tester plus tard au multimètre (§ 12). |
| ☐ | **Visserie** | Compter grossièrement chaque sachet contre le BOM (les gros lots : 120 × M6×20, 114 × M5×10, 230 écrous en T M5, 108 écrous en T M4, 64 × M4×14…). Séparer **immédiatement** les vis fraisées Torx (LC-TAU32) des CHC. Contrôler les 6 × M6×10 fraisées (supports de chaîne) ajoutées au BOM. |

### 1.2 JLCCNC (18 références, 22 pièces usinées)

📄 `mecanique/jlccnc/` (STEP + PDF de taraudage), manuel § 3.2 « Receiving Inspection ».

| ☐ | Pièce | Qté | Contrôle particulier |
|---|---|---|---|
| ☐ | MP-001 Right Base Profile Joining Plate | 1 | |
| ☐ | MP-002 Left Base Profile Joining Plate | 1 | |
| ☐ | MP-003 Rear Base Profile Joining Plate | **2** | |
| ☐ | MP-004 / MP-005 Gantry-to-Y Carriage Plate (droite / gauche) | 1 + 1 | Lamages des vis fraisées M5 |
| ☐ | MP-006 / MP-007 Gantry Side Plate (droite / gauche) | 1 + 1 | |
| ☐ | MP-008 Gantry Stiffener Plate | 1 | |
| ☐ | MP-009 X/Y Ball Nut Adapter Plate | **3** | |
| ☐ | MP-010 Y Ball Nut Mounting Bracket (le plus court) | **2** | ⚠️ **Taraudages M6 à droite (RH)** : visser une M6 à la main, elle doit entrer sans forcer. Le plan d'origine disait « LH » (erreur corrigée). |
| ☐ | MP-011 X Ball Nut Mounting Bracket (le plus long) | 1 | idem, taraudage RH |
| ☐ | MP-012 Z Ball Nut Mounting Bracket | 1 | idem, taraudage RH |
| ☐ | MP-013 Gantry Cable Chain Mounting Bracket | 1 | |
| ☐ | MP-014 Spindle Mounting Plate | 1 | 8 taraudages M6 de la broche (2 rangées à 95 mm, pas 35 mm) + 4 M6 centraux, RH |
| ☐ | MP-015 Z Ball Nut Adapter Plate | 1 | |
| ☐ | MP-016 X Carriage Bottom Plate | 1 | |
| ☐ | MP-017 X Carriage Top Plate | 1 | 2 trous Ø 5,2 à 20 mm pour l'embout de la chaîne X |
| ☐ | MP-018 X Carriage Back Plate | 1 | 14 lamages pour les M5×12 fraisées |

Pour **chaque** pièce (manuel § 3.2) : géométrie générale, trous / lamages / taraudages tous présents, pas de copeaux dans les trous borgnes (souffler **loin** des rails), arêtes ébavurées, pas de choc sur les faces d'appui. Contrôler au pied à coulisse les entraxes critiques (MP-014 et paliers). Une pièce non conforme se corrige ou se remplace **avant** le montage.

### 1.3 Conrad (armoire, câbles, petit matériel)

📄 `achats/liste_achat_v2.md` (rubriques « Armoire électrique », « Petit matériel », « Câbles », « Mécanique hors JLC »), `electronique/commande_marche_arret.md` (rév. F, PR #25).

| ☐ | Contrôle |
|---|---|
| ☐ | Coffret **Schneider S3D NSYS3D7525P** H 700 × L 500 × P 250 (reçu le 17 déc., remplace le 600 × 500 prévu) : porte, joint, clés, **plaque de montage** et **plaque passe-câbles** présentes ; tôle non bosselée. Plaque de montage mesurée : **450 × 650** ✓ (plan rév. E). |
| ☐ | Alims Mean Well **XDR-480E-36** et **HDR-60-24** |
| ☐ | **K1** Finder 22.32.0.024 + **bloc 022.33** ; boutons XB5AA31 (vert), XB5AA42 (rouge), **sélecteur XB5AD21 + bloc ZBE101** (S3, rév. F) ; Q0 TC-LW26-20 |
| ☐ | Arrêt d'urgence Pizzato ES AC31003 + **2e bloc NF E2 CF01G2V1** ; noter le taraudage d'entrée du boîtier (M20 ou M16) |
| ☐ | Disjoncteur **ABB SN201-C10** (1P+N, courbe C) — livraison annoncée vers le 20 janv. |
| ☐ | Rallonge 230 V T12 3 × 1,5 mm² (câble d'arrivée fixe ; les embases C14 et leur cordon ne servent plus) ; ventilateur LV 80 24 V + grille GV 80 |
| ☐ | Câble broche ÖLFLEX CHAIN 809 CY 4G1 (5 m) ; fils 1,5 mm² brun / bleu / vert-jaune, 0,75 mm² rouge / noir, 2,5 mm² vert-jaune |
| ☐ | 15 presse-étoupes M16 ; presse-étoupe **CEM M20 laiton** (Conrad ou AliExpress : en avoir **un**, plage de serrage compatible avec le Ø du câble 4G1) |
| ☐ | Cosses (assortiment TC-12888380, œillets M6 / M8), rondelles éventail, 6 bornes PE Degson, embouts doubles, gaine thermo, repères |
| ☐ | 16 vis fraisées Torx M5 × 12 DIN 965 (pour MP-018) |
| ☐ | Support DIN Joy-it et DDR-15G-5 : plus utilisés (pas de Raspberry Pi), à garder |

### 1.4 PiBot (contrôleur)

| ☐ | Contrôle |
|---|---|
| ☐ | Carte **V5.88 Ultra**, boîtier rail DIN, carte relais, **antenne IPEX → SMA**, câbles XH, documentation / lien wiki. |
| ☐ | Noter sur papier la **sérigraphie réelle** des borniers (entrées, sorties moteurs, relais, 0–10 V, RJ12) : nos schémas utilisent des noms logiques (IN8, IN9…). Les reporter sur le schéma avant de câbler. |
| ☐ | Facture d'importation (TVA + frais du transporteur) gardée. |

### 1.5 AliExpress et Galaxus

| ☐ | Contrôle |
|---|---|
| ☐ | Borniers PT2.5 : 20 gris, 20 bleus, 10 PE ; couvercles, ponts FBS10-5, butées ; pince à embouts + 1200 embouts |
| ☐ | **Chaîne du portique Cloudray 18 × 37 R75**, 1 m : mesurer l'**entraxe des trous des embouts** (MP-017 attend 20 mm ; sinon percer un trou Ø 5,2 de plus dans l'embout ou MP-017). 📄 `mecanique/chaine_porte_cables.md` (PR #3) |
| ☐ | Tresse de masse de porte, colliers et embases, gaine tressée |
| ☐ | Galaxus : 2 rails DIN Delock 1 m, 2 goulottes Delock 30 × 40 1 m |

### 1.6 Broche + variateur (quand elle est commandée)

📄 `achats/notes_broche.md` (PR #5).

| ☐ | Contrôle |
|---|---|
| ☐ | **Bride** : 2 rangées de 4 trous, **entraxe des rangées 95 mm, pas 35 mm**, passages pour M6 (posée à blanc sur MP-014 : les 8 trous doivent tomber en face). |
| ☐ | La broche tourne à la main, sans point dur ni jeu ; flèche du sens de rotation repérée. |
| ☐ | VFD Vevor 2,2 kW (modèle AT1-2200X à confirmer sur l'étiquette), entrée 220–230 V monophasé, **notice** (paramètres P…), connecteur côté broche (prise aviation) ; pinces ER20 + écrou + clé (sinon à commander). |

### 1.7 Ce qui n'est pas encore commandé (rappel)

- **Câbles de chaîne** (UNITRONIC FD CY 5 × 0,34 ≈ 14 m, ÖLFLEX FD 810 2 × 1 ≈ 15 m) : à mesurer pendant le § 5.4, puis commander tout de suite chez Conrad (sans eux, pas de mise en route).
- Broche + VFD si pas encore fait ; fraises, plateau martyr, bridage, palpeur, aspiration : `achats/checklist_finale.md` § 5.

---

## 2. Mécanique : bâti, axe Y, portique

> Règles valables pour toute la mécanique (manuel § 2.3, 2.4, 3.3) : tout visser **à la main d'abord** ; **pas de frein-filet** ni de serrage final tant que l'alignement n'est pas fait (sauf quand le manuel le demande) ; ne jamais forcer une pièce ; **une seule vis à la fois** quand on la retire pour mettre le frein-filet ; ne jamais sortir un patin de son rail ni un écrou de sa vis à billes ; garder rails et vis couverts.

### 2.1 Les deux côtés du bâti (manuel § 4.1, p. 28)

1. ☐ Côté 1 : 2 profilés 40 × 80 de 900 (trous fraisés des profilés du bas **vers l'extérieur**), MP-003 au bout (16 × M6×20 + rondelles, **sans serrer**), 3 plaques TPDD 2040Y (8 écrous en T M5 + 8 × M5×8 + rondelles chacune).
2. ☐ Rail Y de 898 : glisser les **15 écrous en T M4** au bout ouvert, poser le rail et visser les M4×14 **une par une en avançant le rail** (méthode de la vidéo de l'auteur). Les patins restent sur le rail.
3. ☐ Côté 2 en **miroir**. Contrôler : même orientation, MP-003 symétriques, rails sur les faces du haut, tout encore réglable.

> **Ajouts du fork, à faire maintenant (le bâti n'est pas encore fermé) :**
> - ☐ Glisser **6 écrous en T M5** dans la rainure extérieure basse des 40 × 80 qui seront posés à plat : ils serviront à fixer la machine sur le plateau (§ 6).
> - ☐ Prévoir 2 à 4 écrous M5 de plus là où iront les **supports des capteurs Y** (fin de course Y1 et Y2, un par côté) et ceux des **supports de chaîne** (§ 5.3).

### 2.2 Traverses (manuel § 4.2, p. 31)

1. ☐ 2 traverses centrales 40 × 40 × 540 avec 4 équerres TPDC 3534 chacune ; 2 traverses d'extrémité avec 2 équerres **du même côté**. Équerres libres (M5×10 + rondelle + écrou en T engagé d'un ou deux tours).
2. ☐ **≥ 4 écrous en T M5 de réserve dans chacune des 8 rainures** de chaque 40 × 40 (32 par traverse) : plateau martyr, brides, chaîne, carters plus tard.

### 2.3 Fermeture et équerrage du bâti (manuel § 4.3, p. 33)

1. ☐ Les deux côtés parallèles, traverses glissées entre eux, écrous des équerres dans les rainures.
2. ☐ 16 × M6×85 dans les traverses centrales, 16 × M5×14 + rondelles sur les traverses d'extrémité : **au contact seulement**.
3. ☐ ⚠️ **Dernière chance** pour ajouter des écrous en T à coulisser : vérifier, puis fermer avec **MP-001 et MP-002** (32 × M6×20 + rondelles, au contact).
4. ☐ **Équerrage** : sur surface plane, mesurer les **deux diagonales** (≈ 1,3 m, au mètre ou mieux à la règle) et régler jusqu'à ce qu'elles soient égales (viser < 0,5 mm) ; équerre dans les coins ; pas de balancement.
5. ☐ Serrage **progressif en croisé** en recontrôlant les diagonales, puis **frein-filet 243 vis par vis** (on en sort une, une goutte, on la remet au couple, la suivante). Couples : M6 dans écrou en T 7 N·m, M5 dans écrou en T 4 N·m (annexe A).
6. ☐ **Pas** de frein-filet sur les vis des rails à ce stade.

### 2.4 Axe Y : rail maître et plaques de chariot (manuel § 5.1, p. 36)

1. ☐ Choisir un **rail maître** (par ex. côté gauche). Le placer à distance constante du bord de son profilé (pied à coulisse ou cale, mesuré tous les ≈ 100 mm), serrer ses M4 d'un bout à l'autre en recontrôlant.
2. ☐ Rail esclave à la même distance, **vis juste au contact**.
3. ☐ MP-004 (droite) et MP-005 (gauche) sur les 2 patins de chaque côté : 8 × **M5×20 fraisées** avec 243, serrage progressif croisé, têtes **affleurantes**. Serrage final autorisé ici (manuel).
4. ☐ Chaque plaque glisse sur toute la course, sans point dur.

### 2.5 Préparation des profilés du portique (manuel § 6.1, p. 38)

1. ☐ 2 profilés 40 × 80 de 731 : rail X de 729 sur chacun (12 écrous en T M4 + 12 × M4×14, méthode progressive), **sur la rainure du haut** vu de l'avant, vis au contact.
2. ☐ Écrous en T M5 dans toutes les rainures utiles (≈ 88 en tout), au moins 6 par rail sur la face opposée au rail.
3. ☐ ⚠️ Profilé du **bas** : **8 écrous M5 dans chacune des 4 rainures tournées vers le bas** (32) : ils fixent le portique sur MP-004 / MP-005. Ne pas les oublier.
4. ☐ Fork : 2 écrous M5 en plus sur le profilé du haut pour MP-013 et la chaîne X, et 2 pour le support du **capteur X**.

### 2.6 Supports d'écrou Y sur les flasques (manuel § 6.2, p. 40)

1. ☐ MP-010 (le plus court, ×2) sur la face extérieure de MP-006 et MP-007, **4 × M6×25 fraisées avec 243**, serrage final (5,5 N·m dans l'alu), têtes affleurantes. Ces vis ne seront plus accessibles ensuite.
2. ☐ Contrôle : deux supports en miroir, bien à plat.

### 2.7 Pré-assemblage du portique (manuel § 6.3, p. 41)

1. ☐ Les deux profilés à plat, rails vers le haut, profilé du bas avec ses 32 écrous vers le bas.
2. ☐ MP-006 puis MP-007 en bout (M6×20 + rondelles, au contact), sans frein-filet.
3. ☐ Portique debout, raidisseur MP-008 à l'arrière (16 × M5×10 + rondelles, au contact).

### 2.8 Pose du portique, alignement du rail esclave, serrage final (manuel § 6.4, p. 43)

⚠️ À **deux personnes**.

1. ☐ MP-004 et MP-005 à la même position en Y. Poser le portique, engager les **24 × M5×16** dans les écrous du profilé du bas, sans serrer.
2. ☐ Pousser le portique **contre les plaques d'extrémité arrière** (MP-003) des deux côtés : c'est la référence d'équerrage. Serrer au contact, en alternant gauche / droite.
3. ☐ **Rail esclave** : promener le portique plusieurs fois sur toute la course, puis serrer les vis du rail esclave **une par une en amenant le portique à côté de chaque vis**, de l'arrière vers l'avant. Si ça durcit : desserrer la zone, aller-retour, recommencer. Option précise : comparateur fixé côté maître qui suit le rail esclave.
4. ☐ Équerrage du portique (contre l'arrière + équerre), serrage progressif : flasques, raidisseur, puis vis portique → chariots, en vérifiant la course après chaque étape.
5. ☐ Frein-filet **une vis à la fois** : portique → chariots, flasques, raidisseur, **vis M4 des rails Y** (243, manuel § 6.4).
6. ☐ Contrôle final : course Y complète, résistance régulière, les deux côtés arrivent ensemble devant et derrière, portique toujours d'équerre. **Pas de vis à billes Y tant que ce n'est pas parfait.**

---

## 3. Mécanique : vis à billes X et Y

### 3.1 Préparer les 4 vis (manuel § 6.5, p. 46)

Pour X, Y1, Y2 avec **MP-009**, pour Z avec **MP-015** :

1. ☐ Glisser MP-009 sur le bout usiné, contre la bride du palier fixe **FK12** : 4 × M4×20 + écrous M4, **sans rondelle** (pas la place), 243, serrage en croix.
2. ☐ 4 **entretoises M5** sur la plaque : M5×14 + rondelle, 243.
   - ⚠️ Fork : nos entretoises font **50 mm** (BOM) au lieu de 55 (manuel). Elles fixent la distance entre le palier et la plaque moteur : avant le montage final des moteurs, contrôler que les bouts d'arbre (vis et moteur) **ne se touchent pas** dans l'accouplement (§ 5.1).
3. ☐ Palier FK : une entretoise de chaque côté du roulement dans l'ordre de la figure, enfiler sur le bout usiné, contre l'épaulement, écrou de blocage serré sans créer de dureté, **vis pointeau bloquée**. La vis tourne librement, sans jeu axial.

### 3.2 Pose des vis Y et X (manuel § 6.6, p. 49)

1. ☐ Portique tout à l'arrière. Palier flottant **FF12 pas encore monté**.
2. ☐ Vis Y : passer le bout libre dans MP-010, puis dans l'ouverture du palier flottant de la plaque arrière ; plaquer l'ensemble FK + entretoises contre la plaque avant, 4 vis M5 engagées de 2 tours seulement. Idem pour la 2e vis Y.
3. ☐ FF12 sur le bout libre à l'arrière (4 × M4×20 + rondelles + écrous), au contact.
4. ☐ Écrou à billes contre la bride de MP-010 : 4 × M5×50 + rondelles + écrous, au contact.
5. ☐ Vis X : même principe ; MP-011 se monte plus tard avec le chariot (§ 4.2).
6. ☐ **Alignement de chaque vis** : tourner à la main sur toute la course, laisser les pièces se placer, serrer le palier fixe, puis l'écrou (axe près du palier fixe), puis le palier flottant (axe près du bout flottant) en tournant. Si ça durcit : desserrer, recommencer.
7. ☐ ⚠️ **Test des deux vis Y ensemble** (manuel § 6.6, « Manual Dual-Ball-Screw Test ») : jamais pousser le portique ni tourner une seule vis. Repérer les deux arbres au feutre, tourner les deux du même angle en même temps (1 tour = 5 mm), petits pas, aller et retour, sur toute la course. Les deux côtés doivent avancer pareil, effort constant, portique d'équerre.
8. ☐ Frein-filet 243 une vis à la fois sur les paliers, puis recontrôle de la course.

---

## 4. Mécanique : chariot X, axe Z, broche

### 4.1 Structure du chariot X (manuel § 7.1, p. 52)

1. ☐ 14 vis fraisées **M5×12 Torx DIN 965 (Conrad)** dans MP-018, écrou en T M5 engagé de 1 à 2 tours sur chacune.
2. ☐ Glisser les 2 profilés 20 × 40 de 292 sur les rangées d'écrous. MP-017 contre MP-018 et les bouts des profilés (4 × M6×20 + rondelles).
3. ☐ Serrage alterné du centre vers les bouts, en gardant les 3 contacts (plaque haute / plaque arrière, profilés / plaque arrière, bouts des profilés / plaque haute). Puis 243 vis par vis.

### 4.2 Rails Z (manuel § 7.2, p. 54)

1. ☐ 2 rails miniatures de 290 : 7 écrous en T M3 + 7 × M3×12 chacun, méthode progressive.
2. ☐ Rail maître à distance constante, serré ; rail esclave au contact.
3. ☐ ⚠️ **Scotcher les patins** avant de retourner l'ensemble : ils glissent très facilement hors du rail et perdent leurs billes.

### 4.3 Chariot X sur le portique (manuel § 7.3, p. 55)

1. ☐ MP-011 (le plus long) autour de l'écrou X, 4 × M5×50 + rondelles + écrous **complètement lâches**.
2. ☐ Chariot contre les 8 patins X : 16 × M5×20 fraisées, sans serrer, en rapprochant haut / bas en alternance. MP-011 sur MP-018 : 4 × M6×25 fraisées au contact.
3. ☐ Promener le chariot sur toute la course X et serrer progressivement les 16 × M5×20 (chariot sur les patins).
4. ☐ Rails X : le manuel les laisse réglables jusqu'ici (§ 6.1) sans détailler leur alignement. Comme pour Y : un rail maître serré à distance constante du bord du profilé, puis les vis de l'autre rail **une par une avec le chariot à côté** (le chariot sert de liaison rigide), 243 sur les M4 (comme pour Y) une fois la course douce.
5. ☐ Serrer les 4 × M6×25 de MP-011, recontrôler la course, frein-filet vis par vis, et **en dernier** les 4 × M5×50 qui serrent MP-011 autour de l'écrou. Si ça durcit : desserrer MP-011 et recommencer.

### 4.4 Vis Z (manuel § 7.4, p. 58)

1. ☐ Préparer la vis Z comme au § 3.1, **avec MP-015**.
2. ☐ MP-012 lâche autour de l'écrou Z (4 × M5×50, 8 rondelles, 4 écrous).
3. ☐ Vis Z par le bas dans le chariot, bout libre en bas, 4 × M5×14 fraisées à mi-course dans MP-017.
4. ☐ FF12 sur MP-016 (4 × M4×20 + rondelles + écrous, au contact), MP-016 sous le chariot (FF12 sur le bout libre), 4 × M6×20 fraisées.
5. ☐ Tourner à la main, serrer MP-016, puis le haut, puis FF12 en tournant ; frein-filet vis par vis. ⚠️ **Les M5×50 de MP-012 restent lâches** à ce stade (manuel § 7.4, étape 9).
6. ☐ ⚠️ Tant que le moteur Z n'est pas monté, le chariot Z peut descendre seul : le caler (manuel § 2.3).

### 4.5 Plaque de broche (manuel § 7.5, p. 61)

1. ☐ MP-014 sur les 4 patins Z : 16 × M3×20 fraisées, sans serrer. 4 × M6×25 fraisées dans MP-012 avec 243, serrage en croix.
2. ☐ Alignement du rail Z esclave : tourner la vis à la main, serrer les vis du rail une par une avec la plaque à côté.
3. ☐ Serrer les 16 M3 (0,7 N·m dans l'alu, **pas de 243 sur les M3 : 222 seulement**), puis les **4 × M5×50 de MP-012 en croix**, en dernier. Tourner : ça doit rester doux.

### 4.6 Broche (manuel § 7.5, « Spindle Installation »)

1. ☐ ⚠️ Avant de visser : bride contrôlée (§ 1.6). La broche est lourde (≈ 5 kg) : la soutenir pendant qu'on engage les vis.
2. ☐ 8 × **M6×25** + 8 rondelles, serrage progressif en croix, **243 obligatoire**, 5,5 N·m (dans l'alu).
3. ☐ Orientation : connecteur de la broche du côté qui laisse sortir le câble vers la chaîne X sans le plier.
4. ☐ Perpendicularité (« tramming ») : se règle plus tard, broche en place, au comparateur (§ 15).

---

## 5. Mécanique : moteurs, chaînes, capteurs, graissage

### 5.1 Moteurs (manuel § 7.6, p. 63)

4 moteurs : 1 X, **2 Y**, 1 Z. Pour chacun :

1. ☐ Arbres et alésages propres. Accouplement sur la vis d'abord, vis de serrage accessibles.
2. ☐ Moteur contre sa plaque, arbre dans l'accouplement, 4 × M5×25 + rondelles + écrous au contact. Le moteur doit **porter à plat** sans que les vis le tirent.
3. ☐ ⚠️ Fork (entretoises 50 au lieu de 55) : vérifier que l'accouplement **n'est ni comprimé ni étiré** et que les deux bouts d'arbre ne se touchent pas (laisser ≈ 1 à 2 mm entre eux). Si ça touche : rondelles de calage sous les entretoises ou entretoises de 55 (le noter dans `NOTES_PROJET.md`).
4. ☐ Serrer l'accouplement côté vis puis côté moteur, tourner plusieurs tours : pas de voile. Serrer les 4 vis moteur en croix, **222** sur les vis d'accouplement.
5. ☐ ⚠️ Pour les deux moteurs Y : on les **accouplera définitivement après le test de sens** (§ 12.4). Pour l'instant, on peut laisser la vis d'accouplement côté moteur desserrée sur un des deux.

### 5.2 Supports de chaîne (manuel § 7.7, p. 66)

1. ☐ 3 profilés 20 × 40 de 156 : embout TPDL (2 × M6×10 fraisées), 2 équerres TPDC 5014 à l'autre bout.
2. ☐ Fixés sous la zone où repose la partie fixe de la chaîne Y (écrous en T à coulisser ou écrous « roll-in » si oubliés), M5×14 + 243.

### 5.3 Chaînes porte-câbles (manuel § 7.8, p. 68)

1. ☐ MP-013 sur le portique (4 × M5×12 + rondelles), au contact.
2. ☐ Chaîne Y : bout fixe 2 × M4×8, bout mobile sur MP-013 (4 × M5×20 + écrous).
3. ☐ Chaîne X **Cloudray** (fork) : raccourcir à ≈ **855 mm** (≈ 26 maillons de 33 mm, à ajuster sur la machine), bout fixe sur le profilé du haut (2 × M5×10 fraisées dans écrous en T), bout mobile sur MP-017 (2 × M5×20 fraisées + rondelles + écrous). Si l'entraxe des embouts n'est pas 20 mm : percer Ø 5,2.
4. ☐ Promener Y puis X sur toute la course : chaînes bien posées sur les supports, pas de torsion, pas tirées en bout de course, pas de contact avec MP-006 / MP-007. Ajuster, puis serrage final avec 243.
5. ☐ ⚠️ Pas de câble dans les chaînes avant ce contrôle (manuel).

### 5.4 Mesurer et commander les câbles de chaîne

Dès que les chaînes sont posées :

1. ☐ Avec une ficelle, suivre le trajet réel de chaque câble, **portique et chariot en bout de course défavorable**, depuis la future position de l'armoire (§ 6) jusqu'à chaque moteur / capteur. Ajouter ≈ 0,5 m par câble (boucle dans l'armoire, raccordement).
2. ☐ Liste à mesurer : 4 alim moteurs (FD 810 2 × 1), 4 signaux moteurs (UNITRONIC FD CY 5 × 0,34), 6 capteurs (câble d'origine si le capteur est fixe sur le bâti, UNITRONIC s'il bouge avec le portique ou le chariot), **arrêt d'urgence** déporté (UNITRONIC, 4 fils pour 2 NF), palpeur plus tard. Broche : le 5 m 4G1 suffit-il ?
3. ☐ Commander chez Conrad (n° 609288 et 600775), avec 10 % de marge.

### 5.5 Capteurs de fin de course (non couverts par le manuel)

1. ☐ Choisir les positions de homing : en général **X vers un bout, Y vers l'arrière (un capteur par côté : Y1 et Y2 pour l'équerrage automatique), Z vers le haut**.
2. ☐ Monter les supports sur les écrous en T prévus, capteur à ≈ 1 à 2 mm de sa cible métallique (portée 4 mm), **sans qu'aucune pièce ne puisse le heurter** en dépassement.
3. ☐ Les capteurs doivent se déclencher **avant** les butées mécaniques (marge de quelques mm).

### 5.6 Graissage et contrôle final mécanique (manuel annexe A.3)

1. ☐ Rails : essuyer, film mince de graisse sur les chemins, ≥ 10 allers-retours à la main, essuyer l'excès. Si les patins ont un graisseur, l'utiliser (sans trop remplir).
2. ☐ Vis à billes : essuyer, mince cordon de graisse, ≥ 10 courses complètes, rien dans les accouplements.
3. ☐ Inspection finale du manuel : toutes les vis serrées, aucun outil ni vis qui traîne dans les profilés, chaque axe libre sur toute sa course, portique d'équerre.

📸 Photographier chaque étape et noter les réglages : utile pour le dépannage.

---

## 6. Support, plateau et fixation de la machine

📄 Plateau : `mecanique/plateau_capot/README.md` (PR #18) · base alu (option) : `mecanique/base_alu/README.md` (PR #17) · martyr : `mecanique/martyr/`.

1. ☐ Support final rigide et **de niveau** (niveau à bulle) : il ne doit pas vriller le bâti. Prévoir l'emprise réelle : machine 942,5 × 918, plus moteurs Y à l'arrière et boucle de la chaîne Y à l'avant (≈ 140 mm chacun, **à mesurer maintenant** sur la machine montée).
2. ☐ ⚠️ Déplacer la machine **par les profilés du bâti**, jamais par la broche, les vis à billes, les rails, les chaînes ou les moteurs ; caler portique et Z (manuel § 2.2 / 2.3). À deux.
3. ☐ Fixer la machine avec les **6 équerres** (M5 dans les écrous en T prévus au § 2.1, M6 dans des inserts du plateau, percés sur place).
4. ☐ Remesurer les diagonales et la course Y après fixation : la fixation ne doit pas déformer le bâti.
5. ☐ Place de l'armoire décidée (sous le plateau ou à côté), proche de la sortie de chaîne Y. Passages de câbles prévus.

---

## 7. Armoire électrique : perçage et équipement

⏱ Peut commencer dès réception du colis Conrad, en parallèle de la mécanique.

📄 `electronique/qet/apercu/` (schéma rév. N) · `electronique/implantation_armoire_CNC.png` (rév. N) · `electronique/plan_percage_coffret.png` (rév. K) · `electronique/armoire_3d/` (vues 3D, PR #26) · `electronique/qet/armoire_CNC.qet` · `electronique/controle_armoire.md` · `electronique/commande_marche_arret.md`.

### 7.1 Mesurer avant de percer

1. ☐ Mesurer les composants réels et comparer au plan : plaque de montage, plaque passe-câbles, **VFD** (≈ 130 × 175 × 170 estimé), boîtier PiBot (≈ 160 × 100 estimé), profondeur utile devant la plaque. Les cotes marquées « estimé » dans `armoire_3d/README.md` sont à remplacer par les vraies.
2. ☐ Si une cote change beaucoup : corriger le plan d'implantation **avant** de percer.

### 7.2 Perçage du coffret (tout avant d'y mettre l'électronique)

⚠️ Lunettes, gants pour les bavures. Copeaux d'acier = courts-circuits : **sortir la plaque de montage** et percer coffret vide, aspirer à la fin.

| ☐ | Où | Quoi | Outil |
|---|---|---|---|
| ☐ | Flanc gauche | Ventilateur **E1** LV 80 (68 × 68), centre y 450 depuis le haut, sous le VFD, et **Q0** (Ø 10 + 4 × Ø 4,2 sur carré 48), centre y 545, sous le ventilateur. Les deux à 150 du fond. Il reste 22 mm entre les deux façades : tracer les deux avant de percer | foret étagé, scie sauteuse, limes |
| ☐ | Flanc droit | Grille E2 GV 80 (68 × 68), centre y 90, à 150 du fond. Rien d'autre : **ne pas percer** l'ancien X4 (RJ45) à y 580, place gardée pour une traversée USB | scie sauteuse, limes |
| ☐ | Toit | Traversée SMA de l'antenne PiBot (Ø 6,5), **obligatoire** : essayer d'abord la longueur du câble IPEX → SMA, de la PiBot au toit | foret étagé |
| ☐ | Plaque passe-câbles (dessous) | 2 × M20 (Ø 20,5 : broche CEM laiton, pupitre plastique) + 15 × M16 (Ø 16,2), dont le câble 230 V fixe **X0** à x 87,5, y 90, et une réserve à x 222,5, y 90 (boucher le presse-étoupe avec une tige pleine) + boulon de terre M6 (Ø 6,5) à x 65, y 65, tête à l'intérieur. Le trou de 16 percé par erreur à x 42,5, y 90 se ferme avec un boulon et deux grandes rondelles. Cotes : `electronique/plan_percage_coffret.png` | foret étagé |

1. ☐ Masquer au ruban, tracer, pointer, percer, ébavurer.
2. ☐ Retouche zinc sur les chants **sauf** sous les goujons de terre.
3. ☐ Monter les appareils des flancs (Q0, ventilateur, grille), les presse-étoupes et l'antenne.

### 7.3 Équiper la plaque de montage (à plat, sur l'établi)

1. ☐ Couper les **4 rails DIN** et les **goulottes** ; ébavurer ; percer Ø 4,2 et fixer (M4 + écrous freinés ou autoforeuses). Cotes rév. E (plaque 450 × 650), depuis le **coin haut gauche** de la plaque, x vers la droite, y vers le bas :

   | Élément | Axe | Étendue (longueur) | Vis proposées |
   |---|---|---|---|
   | GT1 goulotte 35 | y 17,5 | x 0 → 450 (450) | x 25 / 225 / 425 |
   | Rail 1 (G1 G2 F1 K1 B8) | y 140 | x 192 → 448 (256) | x 205 / 320 / 435 |
   | GT2 goulotte 35 | y 242,5 | x 190 → 450 (260) | x 215 / 425 |
   | Rail 2 (PiBot) | y 335 | x 192 → 448 (256) | x 205 / 320 / 435 |
   | Rail 4 (X7 x 385–427, reste libre) | y 450 | x 192 → 448 (256) | x 205 / 320 / 435 |
   | Rail 3 (un seul morceau) : X1 x 28–117, rail nu x 117–195 (passage des câbles), X3 + X2 + 6 PE blindages x 195–432 | y 560 | x 25 → 445 (420) | x 40 / 160 / 430 |
   | GT3 goulotte 35 | y 632,5 | x 0 → 450 (450) | x 25 / 225 / 425 |
   | GV goulotte verticale 35 | x 172,5 | x 155 → 190, y 35 → 525 (490), s'arrête au-dessus du rail 3 | y 60 / 280 / 500 |
   | U1 VFD Vevor 125 × 186 × 126 | centre x 80, y 203 | x 17,5 → 142,5, y 110 → 296 | entraxe à mesurer à réception |

   Rails : 1188 mm dans 2 × 1 m (420 + 256 + 256 | 256). Goulottes (35 de large) : 1650 mm dans 2 × 1 m (GT1 + GT3 | GT2 + GV). Câbles PiBot → machine : sortie gauche du boîtier, GV, enjambent le rail nu sous la GV, GT3, presse-étoupes M16 du fond. Avant de visser GT1 et GT3, repérer les 4 trous de fixation de la plaque et entailler le fond de la goulotte s'ils tombent dessous.
2. ☐ **Rail 1** : G1 XDR-480E-36, G2 HDR-60-24, F1 C10, K1 + bloc 022.33, avec butées. Respecter les dégagements des alims (40 mm dessus, 20 mm dessous).
3. ☐ **Rail 2** : PiBot dans son boîtier (+ carte relais). **Rail 4** : bornier X7, le reste est libre (plus de Raspberry Pi).
4. ☐ **Rail 3** : X1 (230 V + PE) à gauche, puis rail nu sous la GV (x 117–195, butée de chaque côté), puis X3 (24 V), X2 (36 V), PE blindages, couvercles ; une butée entre chaque groupe (partagée). Gris = L, +24, +36 (repérer les + avec les étiquettes) ; bleus = N, 0 V ; vert-jaune = PE ; 6 bornes PE Degson pour les blindages.
5. ☐ **VFD** U1 (Vevor 125 × 186 × 126) dans sa colonne (x 17,5–142,5, y 110–296) : 80 mm libres dessus, ≈ 240 dessous (convection).
6. ☐ Remettre la plaque dans le coffret (écrous sur les goujons).

---

## 8. Armoire électrique : câblage

Règles : **embout serti sur chaque fil souple**, embouts doubles quand deux fils vont dans la même borne, **repère aux deux bouts** de chaque fil (numéros du schéma), 230 V dans GT2 / GV / couloir du flanc gauche, très basse tension dans GT1 / GV, câbles machine par GT3. Couleurs : brun L, bleu N, vert-jaune PE (1,5 mm²) ; rouge +24 V, noir 0 V (0,75 mm²). Rien n'est branché au secteur pendant le câblage.

### 8.1 Terre (en premier)

1. ☐ Goujons du coffret : cosse œillet + **rondelle éventail** (mord la peinture). Plaque de montage en M8, **porte par la tresse**, VFD, alims.
2. ☐ Châssis de la machine : fil vert-jaune **2,5 mm²** jusqu'au bornier PE (PE7).
3. ☐ **0 V du 24 V relié au PE en un seul point** (PELV, X1:PE8 au schéma), nulle part ailleurs.

### 8.2 Puissance 230 V (schéma rév. H, folio 3 du QET)

1. ☐ **Câble 230 V fixe (X0)**, fiche hors de la prise pendant tout le travail :
   - Lire la gaine **avant de couper** : **3G1** au minimum (3 × 1 mm² avec vert-jaune), 3G1,5 convient aussi. F1 C10 limite le courant à 10 A, ce que supporte un câble souple de 1 mm² déroulé. Un 3 × 0,75 ne convient pas.
   - Couper la **prise femelle** et garder la **fiche T12**. Presse-étoupe **M16** (serre 5 à 10 mm). La rallonge de jéjé fait Ø 7.
   - Passer le câble par **le dessous** (presse-étoupe X0), l'amener au **flanc gauche** puis le monter jusqu'à Q0, sans couvrir les bornes de X1. L'attacher. Garder la gaine jusqu'à Q0. Sertir des embouts de la section du câble (1 ou 1,5 mm²).
   - Brun (L) et bleu (N) → Q0. Vert-jaune → **X1:PE1**, sans passer par Q0 : il ressort de la gaine près de Q0 et va à X1, juste à côté. Le couper ≈ 5 cm plus long que nécessaire, L et N plus courts : s'il y a une traction, la terre lâche en dernier.
   - **Arrêt de traction** : serrer le presse-étoupe sur la gaine, jamais sur les fils, puis un collier serré sur la gaine juste derrière lui, à l'intérieur. Tirer fort depuis l'extérieur : rien ne doit glisser.
   - Q0 → GV (fils attachés à la plaque, juste au-dessus de X1) → GT2 → F1 C10 → X1.
2. ☐ X1 → **G2 24 V directement** (avant K1 : PiBot, capteurs, ventilateur restent alimentés).
3. ☐ X1 → **K1** (pôles de puissance) → **G1 36 V** et **VFD U1** (L, N, PE).
4. ☐ En service, **dérouler le câble en entier** : enroulé, il chauffe. L'enrouler seulement pour le transport.

### 8.3 Basse tension et commande 24 V

📄 `electronique/commande_marche_arret.md` (rév. F) et schéma folios 4 à 6.

1. ☐ G2 → X3 (+24 / 0 V) → PiBot (alim), ventilateur E1, capteurs, pendant.
2. ☐ G1 → X2 (+36 / 0 V) pour les 4 moteurs (chute de FD 810 2 × 1 entre G1 et X2).
3. ☐ Chaîne de la bobine K1 : +24 → **S0 NF 11-12 (AU)** → **S2 Arrêt NF** → [**S1 Marche NO** en parallèle avec **K1 13-14** (auto-maintien)] → bobine K1 → 0 V.
4. ☐ Entrée AU de la PiBot (IN8 au schéma) : **S0 21-22 en série avec K1 23-24** entre l'entrée et GND IN (0 V).
5. ☐ Sélecteur broche **S3** : S3-1 (13-14) en série entre le relais NO de la PiBot et la borne **X4** (marche avant) du VFD ; S3-2 (23-24) vers l'entrée « porte » (IN9).
6. ☐ ⚠️ Lire d'abord l'étiquette du VFD. Vevor AT1-2200X (câble W1 UNITRONIC) : X4 / COM (marche), VL1 / COM (consigne 0–10 V) depuis la sortie broche de la PiBot. Blindage au PE côté armoire.
7. ☐ ⚠️ Avant de câbler les entrées PiBot : vérifier sur le **wiki PiBot** le connecteur réel (Signal / GND / SW-VCC), le **cavalier SW-VCC** (→ 24 V) et que les entrées acceptent **NPN ou contact sec** (pas PNP).

### 8.4 Boutons Pause et Play, antenne Wi-Fi

1. ☐ **S5 Pause** (blanc) entre IN5 et GND IN, **S4 Play** (bleu) entre IN6 et GND IN, par le câble du pupitre W5 (fil par fil : folio 12 du QET).
2. ☐ **LED de S4** : + pris sur S0:11 (+24 V) dans le pupitre, − vers `io.5-MOS-GND` de la PiBot. Ne jamais mettre le +24 V en direct sur cette borne. 📄 folio 10 du QET, `electronique/commande_marche_arret.md`.
3. ☐ **Antenne** : câble IPEX → SMA de la PiBot jusqu'au toit du coffret. Obligatoire, l'acier bloque le Wi-Fi.

---

## 9. Câbles de la machine

À faire quand la mécanique est finie, les chaînes contrôlées (§ 5.3) et les câbles de chaîne reçus (§ 5.4).

1. ☐ Câbles « spécial chaîne » seulement dans les chaînes. Les poser **à plat, sans croisement ni torsion**, les plus lourds (broche) sur les côtés, ne pas dépasser ≈ 60 % de remplissage, et laisser du mou au fond de la boucle.
2. ☐ Séparer le câble **broche** (puissance VFD, parasites) des câbles signaux autant que possible (compartiments ou côtés opposés de la chaîne).
3. ☐ **Moteurs** : alim FD 810 2 × 1 (36 V) et signaux UNITRONIC 5 × 0,34 (PUL+, DIR+, commun, ALM+, ALM-), identique sur les 4 moteurs. Côté moteur : commun sur PUL-, avec un pont PUL- → DIR- (embout double) ; ENA non branché. Entrées iCL57 en **5 V seulement**, jamais 24 V. Alarmes ALM → X7 → IN10 : **tester un moteur avant de relier X7** (folio 12 du QET).
4. ☐ **Blindages** : signaux moteurs, capteurs et AU → tresse sur les bornes PE Degson **côté armoire seulement**. Câble broche 4G1 → tresse reprise **à 360° dans le M20 CEM** côté armoire et, si le connecteur le permet, côté broche ; le vert-jaune au PE du VFD et de la broche.
5. ☐ Capteurs : brun → SW-VCC (+24), bleu → GND, noir → signal (capteurs NPN). Un M16 par câble.
6. ☐ Arrêt d'urgence S0 déporté sur la machine, accessible depuis la position de travail : 2 NF (vers bobine K1 et vers la PiBot).
7. ☐ Hors chaîne : gaine tressée, colliers sur embases, pas de câble qui frotte ou qui pend dans une zone de mouvement. Pour déplacer la machine plus tard : `electronique/debrancher_machine.md`. Faire toute la course X / Y / Z **à la main** pour vérifier.

---

## 10. Contrôles hors tension et électricien

Avec le multimètre, **cordon secteur débranché** :

| ☐ | Contrôle | Attendu |
|---|---|---|
| ☐ | Continuité PE : coffret, porte, plaque, VFD, alims, **châssis de la machine**, broche | < 1 Ω environ |
| ☐ | Pas de court-circuit L–N, L–PE, N–PE (Q0 sur ON, F1 enclenché, K1 forcé à la main si possible) | circuit ouvert |
| ☐ | Pas de court-circuit +24 / 0 V et +36 / 0 V | circuit ouvert (ou valeur élevée) |
| ☐ | Chaque fil repéré correspond au schéma, borne par borne | — |
| ☐ | Vis des borniers et des appareils resserrées (les push-in : tirer sur chaque fil) | — |
| ☐ | Pas de copeaux, chutes de fil, vis dans le coffret | — |

☐ ⚠️ **Contrôle par l'électricien** : présenter le schéma rév. H imprimé, la liste des bornes (folio 9 du QET) et l'armoire ouverte. Il mesure l'isolement, la continuité de terre, la boucle de défaut et vérifie le comportement du disjoncteur différentiel de la prise (un VFD peut faire déclencher un FI 30 mA : on en parle avec lui, on ne le contourne pas).

---

## 11. Mise sous tension progressive

⚠️ Personne dans la machine, AU à portée de main, porte de l'armoire fermée pour la mise sous tension, ouverte seulement pour mesurer avec des pointes isolées.

| Étape | ☐ | Montage | Ce qu'on vérifie |
|---|---|---|---|
| 1 | ☐ | **Moteurs, broche et PiBot débranchés** (connecteurs sortis) | Q0 sur ON : ventilateur tourne, **24 V** sur X3 (G2) |
| 2 | ☐ | idem | **Marche** : K1 colle et **reste collé** (auto-maintien), **36 V** sur X2, le VFD s'allume |
| 3 | ☐ | idem | **Arrêt** : K1 retombe, 36 V et VFD coupés, 24 V toujours là. **AU** enfoncé : Marche ne colle plus. AU relâché (rotation) : Marche refonctionne. Coupure Q0 puis ON : rien ne redémarre seul |
| 4 | ☐ | Brancher la **PiBot** | LED de la PiBot, port USB vu par le PC. Essayer S5 Pause, S4 Play et la LED (folio 10) |
| 5 | ☐ | Brancher **un seul moteur** (X) | Voir § 12 |
| 6 | ☐ | Les autres moteurs un par un | Voir § 12 |
| 7 | ☐ | Broche | Voir § 13 |

---

## 12. FluidNC, moteurs, homing

📄 Wiki PiBot (config de base V5.88) · `electronique/commande_marche_arret.md` (pins AU / porte) · `electronique/pendant/firmware/config_fluidnc_pendant.yaml` (PR #21).

### 12.1 Firmware et configuration de base

1. ☐ Flasher **FluidNC** avec l'installateur web (Chrome / Edge, câble USB-C **data**, port CP2102). Partir du `config.yaml` fourni par PiBot pour la V5.88 Ultra.
2. ☐ Régler et **sauvegarder une copie dans ce dépôt** (`electronique/fluidnc/config.yaml`) :
   - `steps_per_mm` : pas de vis 5 mm. Avec les iCL57 réglés à **1600 impulsions / tour** (DIP, identique sur les 4 moteurs), **320 pas/mm**. Commencer prudemment : `max_rate_mm_per_min` ≈ 3000, `acceleration_mm_per_sec2` ≈ 200, puis augmenter.
   - Axe **Y à deux moteurs** (`motor0` et `motor1`, chacun avec sa sortie et **son capteur**) pour l'équerrage automatique au homing.
   - `control:` `reset_pin` (AU : S0 21-22 + K1 23-24) et `safety_door_pin` (S3-2), polarités à régler à l'essai.
   - Sortie broche : relais (FOR via S3) + 0–10 V (consigne de vitesse), `speed_map` 0 → 24 000 tr/min.
   - Pendant : `uart1` + `uart_channel1` (RJ12).
3. ☐ Vérifier les entrées **moteurs débranchés** : commande `?` (ou WebUI). Approcher une pièce métallique de chaque capteur → l'état change (`Pn:X`, `Y`, `Z`…). AU → alarme. S3 sur OUTIL → état « Door ». AU et S3 (contacts NF ou fermés en marche) : sans `:low`. Corriger si inversé.

### 12.2 Premier moteur (X)

1. ☐ Portique et chariot **au milieu** de la course, AU à la main.
2. ☐ Jog de **1 mm**, puis 10 mm, à basse vitesse. Le chariot va dans le bon sens ? Sinon inverser la direction dans la config (`direction_pin` … `:low`) ou par DIP.
3. ☐ Mesurer : commande de 100 mm → 100 mm à la règle ou au comparateur. Si écart : revoir DIP et `steps_per_mm`.

### 12.3 Z

1. ☐ Même chose que X. **Z+ doit monter.**
2. ☐ ⚠️ Test de retenue : Z au milieu, appuyer sur **Arrêt** (moteurs sans couple) : le Z descend-il seul sous le poids de la broche ? Noter le résultat (vis 16 × 5, estimation « limite »). S'il descend : toujours mettre Z en bas ou caler avant d'arrêter, et en reparler (frein, ressort ou contrepoids).

### 12.4 Les deux moteurs Y (⚠️ le point délicat)

1. ☐ **Désaccoupler** un des deux moteurs Y (vis d'accouplement côté moteur desserrée). Brancher les deux.
2. ☐ Jog Y de quelques mm : regarder que **les deux arbres moteurs tournent dans le sens qui fait avancer le portique du même côté**. Inverser le moteur fautif dans la config si besoin.
3. ☐ Portique d'équerre (contre l'arrière), réaccoupler, serrer.
4. ☐ Jog Y lent sur de petites distances, puis toute la course : aucun bruit, aucun effort, portique d'équerre (manuel § 7.6, encadré WARNING).

### 12.5 Homing et limites

1. ☐ Homing **un axe à la fois**, vitesse de recherche lente au début (`seek_mm_per_min` ≈ 800, `feed_mm_per_min` ≈ 100, `pulloff_mm` ≈ 2), main sur l'AU.
2. ☐ Ordre conseillé : **Z d'abord** (monter), puis X et Y (`cycle` 1 pour Z, 2 pour X et Y).
3. ☐ Y : régler les deux capteurs pour que le portique s'arrête **d'équerre** (ajuster la position d'un capteur ou un offset de squaring).
4. ☐ Activer les **limites logicielles** (`soft_limits: true`, `max_travel_mm` X 700, Y 520, Z 100, à ajuster aux vraies courses mesurées).
5. ☐ Faire 10 homings de suite : la position doit revenir au même endroit (comparateur : < 0,05 mm, c'est bien).

---

## 13. Broche et variateur

📄 Notice du VFD livré · `achats/notes_broche.md` · schéma folio 8.

1. ☐ **Paramètres du VFD** avant de brancher la broche (sur un Vevor AT1-2200X : P11 = 2, P10 = 2, P65 = 1 ; valeurs courantes pour une broche 2,2 kW 400 Hz, **à confirmer avec la notice et la plaque de la broche**) : fréquence max 400 Hz, fréquence de base 400 Hz, fréquence min ≈ 100 à 120 Hz (une broche refroidie par air chauffe à bas régime), tension 220 V, courant nominal de la broche, 2 pôles, rampes 5 à 10 s, **marche par bornes** (FOR) et **consigne par entrée analogique** 0–10 V.
2. ☐ Brancher la broche **hors tension** (K1 retombé, Q0 sur OFF).
3. ☐ Premier essai : S3 sur USINAGE, `M3 S6000` (bas régime). ⚠️ **Sens de rotation** : celui de la flèche de la broche (en général horaire vu de dessus, le ventilateur en dépend). S'il est faux : tout couper et inverser deux phases U/V côté VFD, ou par paramètre.
4. ☐ Montée en régime par paliers jusqu'à 24 000, 10 à 15 min (rodage) ; contrôler que la vitesse affichée par le VFD suit la consigne (0–10 V).
5. ☐ Sécurités : **S3 sur OUTIL pendant un M3** → la broche s'arrête et FluidNC passe en « Door » ; **Arrêt** pendant un M3 → VFD coupé, alarme dans FluidNC ; **AU** → idem.
6. ☐ Si le disjoncteur différentiel déclenche au démarrage du VFD : ne pas le contourner, en parler à l'électricien.

---

## 14. Interface FigUI et pendant

1. ☐ **FigUI** installé dans la PiBot, laptop connecté en Wi-Fi. En secours : laptop en USB sur le port CP2102 (Q0 sur OFF et 5 min d'attente avant d'ouvrir l'armoire).
2. ☐ Tester depuis le PC ou la tablette : état, jog, homing. Broche en marche, vérifier que le Wi-Fi ne décroche pas.
3. ☐ Pendant (quand il est fait) sur le RJ12 : jogs et zéro ; FluidNC refuse les jogs pendant un programme, pas de conflit. 📄 `electronique/pendant/` (PR #21 / #22).

---

## 15. Premiers tests et premier usinage

1. ☐ **Mouvements à vide** : programme qui fait le tour de la course en carré, à vitesse croissante ; écouter, regarder les chaînes et les câbles.
2. ☐ **Contrôles géométriques** : 100 mm commandés = 100 mm mesurés sur X et Y (corriger `steps_per_mm` si besoin) ; équerrage X / Y (dessiner au stylo un grand carré et mesurer les diagonales) ; jeu à l'inversion au comparateur.
3. ☐ **AU en mouvement** : le lancer pendant un déplacement → arrêt, alarme, rien ne redémarre seul.
4. ☐ **Plateau martyr** : fixé, puis **surfacé** avec la machine (fraise à surfacer) : il devient parallèle aux axes. 📄 `mecanique/martyr/`.
5. ☐ **Tramming** de la broche : comparateur dans la pince, faire tourner à la main sur un cercle de ≈ 100 mm sur le martyr surfacé ; corriger si l'écart avant / arrière ou gauche / droite dépasse quelques centièmes.
6. ☐ Premier usinage **MDF ou bois tendre** : petite poche + contour, vitesses prudentes. Puis plastique, puis **alu** (fraise 1 ou 2 dents carbure, lubrification, petites passes).
7. ☐ ⚠️ Toujours : lunettes, casque anti-bruit, aspiration, pas de gants près de la fraise, ne jamais quitter la machine pendant un usinage, extincteur CO₂ à proximité.
8. ☐ **Rodage** : contrôle des vis et du graissage après 25 à 50 h, regraissage à 50 h (annexe A.3).

---

## 16. Ensuite

- Capot (bois, profilés + plexi ou polycarbonate) : `mecanique/plateau_capot/` (PR #18 / #19 / #20). Il peut être usiné en partie par la machine.
- Palpeur 3D et touchplate (entrée probe de la PiBot, GPIO 47) : `achats/accessoires_laser_palpeur.md` (PR #13 / #23).
- Pendant maison : `electronique/pendant/` (PR #21 / #22).
- 4e axe, laser de gravure : PR #14 et #15.
- Noter dans `NOTES_PROJET.md` tout écart trouvé au montage (entretoises, chaîne, cotes réelles des composants), et publier les corrections utiles à l'auteur (GitHub Issues du dépôt d'origine).

---

## 17. Annexes

### A. Couples de serrage (manuel annexe A.1)

| Filetage | Dans l'alu | Dans un écrou en T acier | Avec écrou acier |
|---|---|---|---|
| M3 | 0,7 N·m | 0,8 N·m | 1,2 N·m |
| M4 | 1,6 N·m | 2,0 N·m | 2,8 N·m |
| M5 | 3,2 N·m | 4,0 N·m | 5,5 N·m |
| M6 | 5,5 N·m | 7,0 N·m | 9,5 N·m |

Engagement minimal dans l'alu : M3 4,5 mm, M4 6 mm, M5 7,5 mm, M6 9 mm. Le frein-filet humide lubrifie : **ne pas dépasser** ces valeurs.

### B. Frein-filet (manuel annexe A.2)

| Liaison | Produit |
|---|---|
| Vis M3 des rails Z, vis des patins, vis d'accouplement | **222** (faible), après alignement. **Jamais de 243 sur les M3 des rails.** |
| Bâti, plaques de structure, paliers, broche, supports de chaîne | **243** (moyen), après alignement, une vis à la fois |
| Écrous freinés (Nylstop), écrous de palier à vis pointeau | rien |
| **Bornes électriques et terres** | **interdit** |
| Vis dans du plastique | interdit |

Méthode : aligner sans produit → contrôler la course → sortir **une** vis → dégraisser filetage et trou → une goutte → remettre au couple → la suivante. Laisser durcir (≈ 24 h) avant de faire travailler la machine.

### C. Graisse et entretien (manuel annexe A.3)

Graisse lithium ou lithium complexe NLGI 1–2 (SKF LGMT 2, Mobilux EP 1/2, Shell Gadus S2 V220). Pas de graphite ni de MoS₂, pas de spray seul. Rodage : contrôle après 25–50 h, regraissage à 50 h ; usage occasionnel propre : tous les 6 mois ou 150–200 h ; poussière (MDF) : toutes les 50 h. Protéger rails et vis des copeaux (soufflets, brosses, aspiration).

### D. Documents de référence

| Sujet | Fichier | État |
|---|---|---|
| Manuel de montage de l'auteur | `Docs/CNC Assembly Manual - V1.0.pdf` | dépôt d'origine |
| BOM JLCMC | `achats/JLCMC_BOM_CNC.xlsx`, `achats/jlcmc_bom_panier.csv` | main |
| Pièces JLCCNC + taraudage RH | `mecanique/jlccnc/`, `mecanique/Ball_Nut_Mounting_Brackets_tapping_drawing_RH.pdf` | main |
| Liste d'achat v2 | `achats/liste_achat_v2.md` / `.html` | main (mises à jour dans PR #11, #24, #25) |
| Checklist outils / avant tension | `achats/checklist_finale.md` | PR #10 |
| Chaînes porte-câbles | `mecanique/chaine_porte_cables.md` | PR #3 |
| Broche : comparatif et bride | `achats/notes_broche.md` | PR #5 |
| Contrôle de l'armoire | `electronique/controle_armoire.md` | PR #8 |
| Schéma QElectroTech | `electronique/qet/` | PR #9 |
| Base alu / plateau + capot | `mecanique/base_alu/`, `mecanique/plateau_capot/` | PR #17, #18–#20 |
| Pendant | `electronique/pendant/` | PR #21, #22 |
| Raspberry Pi + coffret 600 × 500 | `electronique/raspberry_pi.md`, implantation rév. C | PR #24 |
| Marche / Arrêt / AU / sélecteur broche (rév. F) | `electronique/commande_marche_arret.md`, schéma rév. F, implantation rév. E | PR #25 |
| Armoire en 3D | `electronique/armoire_3d/` | PR #26 |
| Palpeur, touchplate | `achats/accessoires_laser_palpeur.md` | PR #13, #23 |

Les documents marqués « PR » ne sont pas encore fusionnés dans `main` : on les trouve sur la branche de la PR (ou dans le dossier partagé du projet).
