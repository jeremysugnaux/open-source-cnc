# Électronique et armoire électrique

Ajouts à la CNC Teys Cocset (le dépôt d'origine ne couvre que la mécanique).

| Fichier | Contenu |
|---|---|
| `schema_armoire_CNC.svg/.png` | Schéma électrique rév. F (coffret Schneider S3D 600 × 500, arrivée C14, AU Pizzato 2 NF) : 230 V (Q0, F1, K1, G1, G2, VFD, broche, PE), circuit de commande 24 V (AU, Arrêt, Marche, auto-maintien par le bloc 022.33 de K1), sélecteur broche S3, PiBot V5.88 Ultra et sa commande du VFD (W1), 4 × iCL57-23, 6 capteurs, ventilateur |
| `qet/armoire_CNC.qet` | **Schéma de référence** dans QElectroTech (**rév. N du 24 déc.** : sans Raspberry Pi, boutons Pause et Play sur la PiBot ; rév. M : arrivée 230 V par câble fixe ; rév. L : alarmes moteurs en série, ENA non branché ; rév. K : bouton Pause / Reprise S5 ; rév. I : Raspberry Pi A2 + G3, bouton bleu S4 ; rév. H : variateur Vevor, alarmes moteurs, câble du pupitre ; rév. F + contrôle du 14 déc. : fils numérotés ; 12 folios : synthèse sur une page, puissance, alims, commande/AU, PiBot, moteurs, broche, borniers, nomenclature). Mode d'emploi et limites : `qet/LISEZMOI.md`, aperçus : `qet/apercu/` |
| `implantation_armoire_CNC.svg/.png` | Plan d'implantation rév. K à l'échelle : coffret Schneider 700 × 500 reçu, plaque mesurée 450 × 650, tableau des cotes à percer (4 rails, goulottes, VFD, PiBot, 49 borniers avec X7), flancs (Q0 et ventilateur à gauche, grille à droite ; boutons dans le pupitre), plaque passe-câbles avec le câble 230 V |
| `plan_percage_coffret.svg/.png` | Plan de perçage coté du coffret, rév. H : plaque passe-câbles (14 × M16, 2 × M20, boulon de terre), flancs, toit (`sources/percage.py`) |
| `debrancher_machine.md` | Procédure pour débrancher la machine, la déplacer et la rebrancher une fois |
| `options/prises_machine/` | **NON RETENU** : étude avec prises et boîtier de jonction (22 déc.) |
| `dossier_revue_llm/` | Pack à donner à un autre LLM pour une relecture du schéma : question + PDF QET final, synthèse, schéma, implantation, logique marche/arrêt (14 déc.) |
| `circuit_marche_arret_variantes.png` | Explication illustrée du circuit marche / arrêt / AU et des variantes étudiées |
| `../achats/` | Liste d’achat (v2 : `liste_achat_v2.md` / `.html`), borniers et câbles |
| `commande_marche_arret.md` | Comment marchent Q0, Marche, Arrêt, AU, K1 et le sélecteur broche S3 ; changement de fraise ; variantes étudiées ; config FluidNC (10 déc.) |
| `raspberry_pi/` | **Plus utilisé depuis le 24 déc. (rév. N).** Bouton bleu S4 (allumer / éteindre le Pi) et sa LED, bouton Pause S5 : câblage, script d'installation |
| `raspberry_pi.md` | **Plus utilisé depuis le 24 déc. (rév. N).** Raspberry Pi 4 de l'armoire (A2) : USB vers la PiBot à côté du pendant RJ12, antenne, alim 5 V, place et choix du coffret (10 déc.) |
| `controle_armoire.md` | (historique) Contrôle du 6 déc. : ce qui manque, incohérences, à décider, mises à jour du schéma |
| `dimensions_composants.md` | Cotes (toujours utiles), découpes et dégagements de chaque composant, bilan de place pour le coffret 500 × 400 × 250 |
| `armoire_3d/` | Modèle 3D de l'armoire (STEP, vues PNG, câbles, contrôle des collisions et dégagements), généré par `armoire_3d/assemblage_armoire.py` (10 déc.) |
| `alternatives_suisse_panier_conrad.md` | Équivalents moins chers en Suisse pour le panier Conrad (7 déc 2026) : doublon d'alimentation, disjoncteur C10, relais Finder |
| `fiches_techniques/` | Liens vers les fiches des composants |
| `sources/` | Générateurs Python des deux plans (`python3 schema.py sortie.svg`) et du fichier QElectroTech (`sources/qet/build.py`) |
| `pendant/` | Pendant (télécommande) FluidNC maison rév. B : écran ESP32-S3 4,3" IPS + volant, interface LVGL custom, petite carte 24→5 V, nomenclature CHF, boîtier imprimé + alu (STEP/STL). Variantes : `option_sans_ecran/` (PCB KiCad/JLCPCB, boîtiers alu/bois/imprimé), `option_mpg_aliexpress/` |

L'ancien schéma rév. A (`archive/`) a été retiré le 14 déc. 2026 : il reste dans l'historique git.

**Sécurité :** l'arrêt d'urgence coupe toujours la bobine de K1 en direct. Tout le câblage 230 V doit être contrôlé par un électricien avant la première mise sous tension. Les brochages PiBot, bornes du VFD et type NPN/PNP des capteurs sont à vérifier (voir les notes sur le schéma).
