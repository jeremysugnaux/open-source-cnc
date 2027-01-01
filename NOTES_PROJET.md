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

## Électronique (état rév. N, 24 déc.)
- Contrôleur PiBot V5.88 Ultra (FluidNC, ESP32-S3, 10 entrées isolées, 0–10 V + RS485). 4 moteurs Leadshine iCL57-23 (driver intégré, 20–50 V). Pas de Raspberry Pi ni de mini PC (décidé le 24 déc.) : FigUI est dans la PiBot, le laptop s'y connecte en Wi-Fi, antenne au toit obligatoire. Bouton blanc S5 = Pause (IN5), bouton bleu S4 = Play (IN6), sa LED s'allume en pause (sortie io.5).
- Alim moteurs Mean Well XDR-480E-36 (G1, modèle réellement acheté, après K1), alim 24 V HDR-60-24 (G2, avant K1 : PiBot, capteurs toujours sous tension).
- Broche 2,2 kW air + VFD Vevor (AT1-2200X à confirmer sur l'étiquette ; option broche ronde Ø80 à eau : `mecanique/broche_ronde/`), câble Lapp ÖLFLEX CHAIN 809 CY 4G1.
- Coffret Schneider Spacial S3D H 700 × L 500 × P 250, plaque 450 × 650 (plan d'implantation rév. E, 17 déc.). Arrivée 230 V par câble fixe (rallonge T12 coupée, presse-étoupe).
- Q0 (TC-LW26-20) sur le flanc droit. Dans un pupitre séparé (boîte 5 ou 6 trous à choisir, câble W5) : Marche XB5AA31, Arrêt XB5AA42 (= fin de séance), sélecteur broche S3 XB5AD21 + ZBE101 (S3-1 dans le circuit de commande, S3-2 → IN9 `safety_door_pin`). AU Pizzato 2 NF dans son boîtier jaune à part, câble W7 (electronique/arret_urgence_separe/).
- K1 Finder 22.32.0.024.4320 + bloc auxiliaire Finder 022.33 (13-14 auto-maintien, 23-24 en série avec S0 21-22 → IN8). Le relais KA1 (38.51) a été retiré.
- F1 = ABB SN201-C10 1P+N, pas de FI dans l'armoire (FI 30 mA de l'installation ; type F/B si le VFD le fait déclencher).
- Ventilation : Elmeko LV 80 24 V en bas d'un flanc, grille GV 80 en haut de l'autre.
- Pendant : FluidNC maison rév. B (`electronique/pendant/`), sans AU. L'AU reste câblé en dur sur K1.
- À rediscuter au montage (notes du 13 déc.) : tester S3 / safety_door à vide ; C14 10 A juste si le VFD tire à fond (sinon C20 16 A) ; K1 sans diode ni pont (varistance intégrée) ; AU NF : pas de `:low` dans FluidNC ; sens de ALM des iCL57 à tester (folio 12 du QET). Schéma de référence : `electronique/qet/` ; relecture externe : `electronique/dossier_revue_llm/`.

## Sécurité
- L'arrêt d'urgence coupe toujours la bobine de K1 en direct.
- Le câblage 230 V doit être contrôlé par un électricien avant la première mise sous tension.

## Achats
- Commandé : panier JLCMC + JLCCNC, PiBot. Électrique : surtout Conrad.ch ; Rittal, rail DIN et LiYCY chez Galaxus ; borniers et pince AliExpress ; C10 en quincaillerie. Détail et prix : `achats/liste_achat_v2.md` (ou `.html` dans un navigateur).
