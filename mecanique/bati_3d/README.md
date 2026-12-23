# Bâti + axe Y en 3D (STEP pour Fusion 360) et plan des écrous en T

Rév. A, 16 déc. 2026. Générateur : [`sources/bati_3d.py`](sources/bati_3d.py) (CadQuery), rendus : [`sources/rendus.py`](sources/rendus.py), plan : [`sources/plan_rainures.py`](sources/plan_rainures.py).

![plan des rainures](plan_rainures_ecrous.png)

## Fichiers

| Fichier | Contenu |
|---|---|
| [`CNC_bati_axe_Y_ecrous.step`](CNC_bati_axe_Y_ecrous.step) (17 Mo) | Assemblage STEP AP214 avec noms et couleurs : 3 groupes `bati_axe_Y`, `ecrous_en_T` (130 écrous), `portique_contexte` |
| [`plan_rainures_ecrous.png`](plan_rainures_ecrous.png) | Coupe d'un côté + chaque rainure « dépliée » avec la cote x de chaque écrou |
| [`rendus/`](rendus/) | Vue d'ensemble, profilés transparents, bout avant ouvert, côté droit vu de l'extérieur |
| [`controle_bati_3d.txt`](controle_bati_3d.txt) | Comptage des écrous par groupe et contrôle d'interférences (0) |

**Ouvrir dans Fusion** : Fichier > Ouvrir > « Ouvrir à partir de mon ordinateur » > le `.step` (ou glisser-déposer dans le Data Panel). Chaque pièce arrive comme un composant. Repère : X = axe X machine (droite +), Y = axe Y machine (arrière +), Z en haut, origine au centre du bâti, sous les profilés. Si le modèle arrive couché, c'est le réglage « Y en haut » de Fusion : Préférences > Général > Orientation par défaut = Z en haut.

## Ce qui est modélisé

- **Exact (repris des STEP JLCCNC du dépôt, déjà dans le repère de l'auteur)** : MP-001, MP-002, MP-003 ×2, MP-004, MP-005, MP-006, MP-007, MP-008, MP-013. Ces STEP donnent aussi la géométrie du bâti : profilé à plat 80 × 40 dessous, profilé debout 40 × 80 dessus, **côté extérieur** (M6 de MP-003), rail Y dans la **rainure extérieure** du dessus du profilé debout (trous des patins de MP-004 à 38 mm d'entraxe, centrés à 10 mm du bord), vis à billes Y à 46,5 mm à l'extérieur, 70 mm de haut.
- **Cotes du BOM** : profilés 40×80×900 (avec les 4 trous M6 des traverses centrales à x = 300, 320, 580 et 600, code `A300 B20 C260 D20`), traverses 40×40×540 à x = 0, 290, 570, 860, rails BHW15 898 (E30, pas 60, 15 trous), patins (hauteur 24), poutres du portique 40×80×731.
- **Approché** : section des profilés (rainure série 20 type B simplifiée), plaques TPDD-206-2040Y (80 × 40 × 4, 2 × 4 trous, à cheval sur le joint des deux profilés, centres à x ≈ 150 / 450 / 750 lus sur la fig. 7 du manuel), équerres TPDC 3534, équerres acier de fixation 40×40×40, écrous en T.
- **Pas modélisé** : MP-009/010 (pas de position dans les STEP), paliers FK/FF, moteurs, chaînes, chariot X et axe Z. Le portique est posé à x = 400 pour le contexte (dégagements), pas pour cotation.

## Où vont les écrous (par côté, le gauche est le miroir du droit)

x = distance depuis le bout **avant** (le bout encore ouvert, MP-003 étant déjà à l'arrière).

| Rainure | Où | Écrous | Quand |
|---|---|---|---|
| A | Dessus du profilé debout, rainure **extérieure** | 15 × M4 du rail | § 2.1 |
| B | Face extérieure du profilé debout, rainure du bas | 3 × 4 M5 des TPDD (rangée du haut) | § 2.1 |
| C | Face extérieure du profilé à plat, rainure du **haut** (30 mm au-dessus du plateau) | 3 × 4 M5 des TPDD (rangée du bas) **+ 3 M5 des équerres de fixation au plateau** (x ≈ 50, 530, 850) | § 2.1 |
| D | Face extérieure du profilé à plat, rainure du bas | 6 M5 de réserve, 2 par tronçon (supports de chaîne Y côté chaîne, carters…) | § 2.1 |
| E | Dessus du profilé à plat, rainure **intérieure** (rebord) | 3 M5 pour le martyr (x ≈ 150, 450, 750, [plan martyr](../martyr/plan_martyr.png)) | § 2.1 |
| F | Face intérieure du profilé debout, rainure du haut | 2 M5 en réserve (prévus pour un support de capteur Y ; finalement le capteur se visse dans le trou Ø12,2 de MP-003, voir plus bas) | § 2.1 |
| G | Face intérieure du profilé à plat (2 rainures) | écrous des équerres TPDC des traverses | avec les traverses (§ 2.3) |

⚠️ Rainures C et D : les 4 vis **M6×85** des traverses centrales traversent le fond de ces rainures (x = 300/320 et 580/600). Une fois vissées, un écrou ne peut plus passer d'un tronçon à l'autre : mettre chaque écrou dans le bon tronçon (0–290, 330–570, 610–900) **avant** le § 2.3.

Total par côté : 15 M4 + 24 M5 TPDD + 14 M5 fork (3 fixation, 3 martyr, 2 capteur, 6 réserve).

Pourquoi l'extérieur pour la fixation au plateau : à l'intérieur, le bas des profilés à plat est couvert par la base du martyr (615 de large) et par les équerres des traverses, donc inaccessible une fois le martyr posé. À l'extérieur, la seule chose qui passe est la vis à billes Y et son écrou (bas de MP-009 à 38 mm au-dessus du dessus des profilés à plat) et le bas des flasques MP-006/007 (z = 42) : l'équerre (40 de haut depuis le plateau) passe dessous sans contact. Le contrôle d'interférences du modèle le confirme.

**Côté de la chaîne Y** : dans les STEP, MP-013 (support de chaîne) est sur la flasque **droite** MP-006, côté MP-001/MP-004. Les réserves D du côté droit servent donc aux 3 supports de chaîne 20×40×156 (§ 5.2).

## Machine complète (moteurs, vis à billes, axes mobiles)

Générateur : [`sources/machine_3d.py`](sources/machine_3d.py), rendus : [`sources/rendus_machine.py`](sources/rendus_machine.py).

![machine](rendus/machine_iso_avant.png)

| Fichier | Contenu |
|---|---|
| [`CNC_machine_complete.step`](CNC_machine_complete.step) (24 Mo) | Toute la machine, en 4 groupes : `1_bati`, `2_portique`, `3_chariot_X`, `4_chariot_Z` |
| [`fusion_CNC_glissieres/`](fusion_CNC_glissieres/) | Script Fusion qui fige chaque groupe et crée 3 liaisons glissières X, Y, Z avec leurs butées |
| [`courses.json`](courses.json) | Courses calculées et pièces qui font butée |
| [`rendus/machine_*.png`](rendus/) | Vues avant, arrière, côté droit, zoom chariot |

**Ajouté par rapport au bâti** : tôles JLCCNC du portique et du chariot (MP-006 à MP-018, toutes reprises des STEP du dépôt), 2 poutres 40×80×731, 2 profilés 20×40×292 du chariot, rails MGN15 X et Z avec patins, 4 moteurs iCL57, 3 vis SFU1605 (Y ×2, X, Z) avec écrous, paliers FK12 / FF12, accouplements, entretoises, broche (simplifiée, Ø80) et fraise, 6 capteurs IWF12 M12 avec écrous, principales vis (rails, TPDD, moteurs).

**Exact / approché** : les tôles et profilés sont exacts. Moteurs, paliers, écrous, accouplements et capteurs sont **modélisés d'après les fiches techniques** (cotes d'encombrement), pas les STEP fabricant : jlcmc.com et leadshine.com sont bloqués depuis le cloud. Hypothèses : accouplement L35, paliers FK montés « bride côté opposé, corps dans le trou de la tôle » (MP-009 et MP-015 ont le perçage pour), entretoises MP-009 à 54,6 (la BOM dit L50 : contrôler au montage).

**Courses mesurées dans le modèle** (contrôle de collision pas à pas, 0 collision en position de repos) :

| Axe | Course | Butée |
|---|---|---|
| X | ≈ 556 mm | écrou X contre palier FK12 (côté moteur), MP-018 contre MP-007 (côté gauche) |
| Y | ≈ 759 mm | MP-004/005 contre MP-001/002 (avant) et MP-003 (arrière) |
| Z | ≈ 152 mm | MP-014 contre MP-017 (haut) et MP-016 (bas) |

En pratique, retirer quelques mm de chaque côté pour les capteurs et le dépassement (`$130–132` FluidNC).

**Capteurs de fin de course** (trous Ø12,2 déjà dans les tôles JLCCNC) :
- **Y** (×2, Y1 et Y2) : dans MP-003 à l'arrière, côté droit et gauche ; cible = MP-004/005. Homing vers l'arrière.
- **X** : dans la flasque droite MP-006, en haut ; le capteur dépasse de ≈ 21 mm vers l'intérieur pour voir MP-018 (cible) avant la butée de l'écrou. Homing vers la droite.
- **Z** : dans la plaque haute MP-017 ; cible = MP-014. Homing vers le haut.
Régler chaque capteur à 1–1,5 mm de la cible (alu : portée réduite).

**Faire bouger les axes dans Fusion** :
1. Ouvrir `CNC_machine_complete.step` (Fichier > Ouvrir > depuis mon ordinateur), attendre la fin de la traduction, l'enregistrer comme conception.
2. Utilitaires > Compléments > Scripts et compléments (Maj+S) > onglet Scripts > **+** à côté de « Mes scripts » > choisir le dossier `fusion_CNC_glissieres` > Exécuter.
3. Le script fige chaque groupe (groupe rigide), fixe `1_bati` et crée les liaisons `Axe_Y`, `Axe_X`, `Axe_Z` avec les limites de course. Ensuite : clic droit sur une liaison > **Animer la liaison**, ou simplement glisser le portique / chariot à la souris.
4. Sans script : Assembler > Groupe rigide sur chaque groupe, Fixe sur `1_bati`, puis Assembler > **Liaison telle que construite** > Glissière entre `2_portique` et `1_bati` (direction Y), `3_chariot_X` et `2_portique` (X), `4_chariot_Z` et `3_chariot_X` (Z). Limites dans l'onglet Mouvement : valeurs de `courses.json` (bloc `fusion`, en mm depuis la position exportée).

### Visserie (rév. B, 23 déc.)

[`sources/visserie_auto.py`](sources/visserie_auto.py) pose automatiquement la visserie du manuel (§ 4 à 7) dans les trous des tôles JLCCNC : pour chaque trou, le script regarde quelle pièce touche de chaque côté, puis applique la règle du manuel (longueur, tête fraisée ou CHC, rondelle, écrou hexagonal en bout ou écrou en T dans la rainure). Résultat : ≈ 480 vis + rondelles, écrous et écrous en T, rangés dans un sous-groupe `visserie_…` de chaque groupe mobile (on peut les masquer d'un clic dans Fusion). Le comptage par référence est dans `courses.json` (`visserie_auto`).

Exemples : MP-009 sur FK12 = 4 × M4×20 + écrou sans rondelle ; entretoises = M5×14 fraisées côté plaque avant, M5×14 + rondelle côté MP-009 ; écrous à billes = 4 × M5×50 + 2 rondelles + écrou ; moteurs = 4 × M5×25 + rondelle + écrou.

Limites : les vis de la broche (modèle approché), les vis des accouplements et les chaînes porte-câbles ne sont pas modélisées. Les entretoises font 54,6 mm dans le modèle : manuel 55, BOM 50.

Chaîne porte-câbles Y côté droit (MP-013 sur MP-006), moteurs Y à l'avant (MP-001/002).

### Modèles officiels JLCMC (rév. C, 23 déc.)

Quand les STEP JLCMC sont présents dans `modeles_jlc/` (ou le dossier donné par `CNC_MODELES_JLC`), [`sources/jlc_models.py`](sources/jlc_models.py) les recale et ils remplacent les pièces dessinées :

| Fichier (fiche produit JLCMC > CAD > STEP) | Pièce |
|---|---|
| `iCL57-23.stp` | 4 moteurs iCL57 (corps + arbre) |
| `E-FK-12.step` | 3 paliers fixes FK12 |
| `TPAE-D-6-M5.step` | écrous en T M5 de la visserie |
| `TPDD-206-2040Y-ZP.step` | plaques de jonction TPDD du bâti |
| `TPDC3-206-3534-ZP.step` | équerres 35×34 du bâti |
| `TPDC3-206-5014-ZP.step`, `TPDL-206-2040-ZP.step`, `EJLD-S3-M5-L50.step` | téléchargés, pas encore utilisés (supports de chaîne, entretoises) |

Ces fichiers ne sont pas versionnés (licence fournisseur, ≈ 20 Mo) : les télécharger connecté sur jlcmc.com. Sans eux, le script garde les pièces dessinées. Pas de CAD chez JLCMC pour : FF12, accouplement CXGB, vis à billes, rails/patins, chaînes (restent dessinés).

Correction : le FK12 est maintenant monté **bride côté moteur**, corps dans le trou de MP-009/MP-015 (manuel p. 47) ; vis M4×20 tête sur la bride, écrou côté vis à billes.

Arbre Fusion : 4 groupes (`1_bati` … `4_chariot_Z`), chacun rangé en sous-dossiers `plaques_MP`, `profiles_alu`, `rails_et_patins`, `vis_a_billes_et_paliers`, `moteurs`, `capteurs`, `broche`, `equerres_et_plaques_JLC`, `visserie`, avec des noms lisibles (« moteur iCL57 axe X », « palier fixe FK12 Z »…).

## Câbles et chaînes porte-câbles (23 déc.)

`CNC_cables.step` ([`sources/cables_3d.py`](sources/cables_3d.py)) : les 14 câbles de la machine, les 2 chaînes et les 3 supports de chaîne (manuel § 7.7-7.8), dans le **même repère** que `CNC_machine_complete.step` et à la même position des axes. Dans Fusion : ouvrir la machine, puis *Insérer > Insérer dans la conception actuelle* `CNC_cables.step` à l'origine, sans le déplacer.

- Câbles commandés, diamètres des fiches Lapp : UNITRONIC FD CY 5×0,34 (609288) Ø 6,5, ÖLFLEX FD 810 2×1 (600775) Ø 6,1, CHAIN 809 CY 4G1 (609489) Ø 7,5, FD 810 3G1,5 (602051) Ø 7,4.
- Couleurs de **repérage** (les vrais câbles sont gris) : vert = signaux et capteurs (609288), rouge = 36 V, orange = broche, jaune = terre.
- Le nom de chaque câble dans Fusion donne sa référence et sa longueur dessinée.
- Trajet : chariot Z → chaîne X (sur la poutre haute) → chaîne Y (côté droit, sur les supports) → une seule descente au coin avant droit, jusqu'à 11 cm sous le dessus de la table. Moteurs et capteurs Y vont directement à cette descente.
- Chaînes et câbles sont figés dans une position ; ils ne suivent pas les glissières.

| Câble | Réf. | Longueur dessinée (m) |
|---|---|---|
| Signaux moteur Z | 609288 | 2,99 |
| 36 V moteur Z | 600775 | 2,97 |
| Capteur Z | 609288 | 3,09 |
| Broche | 609489 | 3,32 |
| Terre chariot Z | 602051 | 3,19 |
| Signaux moteur X | 609288 | 1,69 |
| 36 V moteur X | 600775 | 1,69 |
| Capteur X | 609288 | 1,81 |
| Signaux moteur Y droite | 609288 | 0,34 |
| 36 V moteur Y droite | 600775 | 0,35 |
| Signaux moteur Y gauche | 609288 | 1,12 |
| 36 V moteur Y gauche | 600775 | 1,13 |
| Capteur Y droite | 609288 | 1,57 |
| Capteur Y gauche | 609288 | 2,30 |

À ces longueurs s'ajoutent le trajet sous la table jusqu'à l'armoire et le mou (voir `electronique/longueurs_cables.md`).

Hypothèses : chaîne Y supposée ≈ 1,2 m développée (fixe à l'avant, boucle vers l'arrière ; c'est ce qu'il faut pour toute la course Y), chaîne X 855 mm (fixe à droite, boucle vers la gauche), sorties des connecteurs des moteurs et de la broche estimées. Le support avant touche la plaque TPDD x150 du modèle (positions des TPDD approchées) : à décaler sur place.

## Régénérer

```bash
pip install cadquery pyvista matplotlib
cd mecanique/bati_3d
python3 sources/bati_3d.py ../jlccnc .          # STEP + contrôle (≈ 40 s)
xvfb-run python3 sources/rendus.py rendus       # rendus PNG
python3 sources/machine_3d.py ../jlccnc .       # machine complète + script Fusion (≈ 15-25 min avec les modèles JLC)
xvfb-run python3 sources/rendus_machine.py rendus
python3 sources/cables_3d.py .                  # câbles + chaînes (CNC_CABLES_MESH=dossier pour les rendus)
python3 sources/plan_rainures.py .              # plan des rainures
```
Les positions sont en tête de `bati_3d.py` (`X_TPDD`, `X_FIX`, `X_MARTYR`, `X_GANTRY`…).
