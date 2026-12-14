# Notes et décisions du projet (fork)

Journal des choix faits pendant la préparation de la machine (déc. 2026). À relire avant de commander ou de monter.

## Machine
- Version standard 900 mm (course 700 × 520 × 100). Usage : petites pièces alu, gravure, bois/plastique.
- Pièces usinées MP-001…MP-018 chez JLCCNC (≈ 650 CHF sans finition). Fichiers d'envoi : `mecanique/jlccnc/` (noms sans tirets ni espaces, exigence JLCCNC ; PDF de taraudage au même nom que le STEP ; Threads = Yes sur MP010/011/012/014).
- Taraudages M6 marqués « LH » sur le plan d'origine des supports d'écrou : probable erreur (le manuel et la BOM utilisent des vis M6 standard). Plan corrigé en RH : `mecanique/Ball_Nut_Mounting_Brackets_tapping_drawing_RH.pdf`.
- BOM JLCMC au format du template officiel : `achats/JLCMC_BOM_CNC.xlsx`. Écarts relevés vs manuel : +6 vis M6×10 fraisées (supports chaîne) ; entretoises EJLD-S3-M5-L50 gardées (le manuel dit 55) : vérifier au montage moteur que les arbres ne se touchent pas dans l'accouplement.
- Hors BOM : 16 vis fraisées M5×12 (DIN 7991 OK), clés Torx T10/T25/T30, tournevis dynamométrique 1–10 N·m, Loctite 243 + 222, graisse lithium NLGI 1-2.
- Plateau : base MDF 18 mm 615 × 895 + martyr MDF 12 mm 600 × 545, grille de 30 écrous à frapper M6 au pas de 100 (`mecanique/martyr/`). Mettre les écrous en T M5 dans les rebords avant de fermer le cadre.
- Base / établi (proposition rév. A, 8 déc.) : cadre alu 40×80 rainure 8 1100 × 1200, plateau MDF 25 à 900 mm, étagère lestée, coffret sous le plateau : `mecanique/base_alu/` (≈ 900–1000 CHF livré via Motedis.ch, vs ≈ 200–300 en bois). Pas encore décidé.
- Table (8 déc.) : plateau 1200 × 1350 en 2 × MDF 18 collés (36 mm) sous la CNC + capot 30×30 rainure 8 B (Motedis), 650 de haut, 2 portes en PC massif 4 mm : `mecanique/plateau_capot/`. Pieds en bois faits par jéjé. Chaîne principale Y sur le côté (fig. 2 du manuel), sa boucle dépasse à l'avant : à vérifier sur la machine montée.

## Électronique
- Contrôleur PiBot V5.88 Ultra (FluidNC, ESP32-S3, 10 entrées isolées, 0–10 V + RS485). 4 moteurs Leadshine iCL57-23 (driver intégré, 20–50 V).
- Alim moteurs Mean Well XDR-240E-36 (rail DIN), alim 24 V HDR-60-24. Pas de 12 V.
- Broche 2,2 kW air + VFD Huanyang, câble Lapp ÖLFLEX CHAIN 809 CY 4G1.
- Armoire Rittal AX 1057.000 (500 × 700 × 250), plaque 450 × 675.
- Commandes sur le flanc : interrupteur général Q0 (TC-LW26-20), Marche XB5AA31, Arrêt XB5AA42. AU Schneider XALK178F 2 NF en boîtier déporté près de la machine.
- K1 Finder 22.32 (pas de contact auxiliaire) + relais Finder 38.51 pour l'auto-maintien (alternative : module 022.33 sur K1).
- F1 = C10 1P+N, pas de FI dans l'armoire (FI 30 mA de l'installation ; type F/B si le VFD le fait déclencher).
- Pas de connecteurs GX/C14 : presse-étoupes partout (16 × M16, 2 × M20). Borniers en 3 groupes : X1 230 V, X2 36 V, X3 24 V. Signaux capteurs et STEP/DIR/EN directement sur la PiBot.
- Ventilation : ventilateur à filtre Elmeko LV 80 24 V en bas d'un flanc, grille de sortie Elmeko GV 80 en haut de l'autre (découpe 68 × 68).
- Volant MPG : FluidNC n'accepte pas les volants quadrature classiques. Compatibles : pendant PiBot V4 (RJ12) ou FluidDial. L'AU reste câblé en dur sur K1.

## Sécurité
- L'arrêt d'urgence coupe toujours la bobine de K1 en direct.
- Le câblage 230 V doit être contrôlé par un électricien avant la première mise sous tension.

## Achats
- Commandé : panier JLCMC + JLCCNC, PiBot. Électrique : surtout Conrad.ch ; Rittal, rail DIN et LiYCY chez Galaxus ; borniers et pince AliExpress ; C10 en quincaillerie. Détail et prix : `achats/liste_achat.md` (ou `liste_achat.html` dans un navigateur).
