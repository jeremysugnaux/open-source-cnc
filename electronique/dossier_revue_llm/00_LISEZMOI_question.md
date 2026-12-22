# Revue du schéma électrique d'une armoire de CNC (à donner à un autre LLM)

Contexte : CNC DIY (portique, 4 moteurs pas à pas Leadshine iCL57-23 en 36 V, broche 2,2 kW sur variateur Vevor (AT1-2200X à confirmer), contrôleur PiBot V5.88 Ultra / FluidNC en 24 V, Raspberry Pi 4 avec CNCjs). Alimentation 230 V monophasée, Suisse. Coffret Schneider S3D 600 × 500 × 250.

## Fichiers

| Fichier | Contenu |
|---|---|
| `armoire_CNC_apercu.pdf` | **Référence** : schéma QElectroTech, 11 folios (rév. F + contrôle du 14 déc. : Pi A2, alim 5 V G3, traversée RJ45 X4, thermostat B8 du ventilateur, fils numérotés ; folio 10 : Pi A2 et options en pointillés S4/H4/K2/R1/X5 ; nomenclature folio 11) |
| `synthese.png` | Folio 2 : synthèse de toute l'armoire sur une page |
| `schema_armoire_CNC.png` | Schéma d'ensemble rév. F (générateur SVG ; n'a pas encore A2 / G3 / X4, le PDF fait foi) |
| `implantation_armoire_CNC.png` | Plan d'implantation à l'échelle dans le coffret (rév. D) |
| `commande_marche_arret.md` | Logique marche / arrêt / arrêt d'urgence / sélecteur broche S3, config FluidNC |
| `armoire_CNC.qet` | Fichier source QElectroTech (XML), si le LLM peut lire du XML |

## Points à vérifier en priorité

1. **Circuit AU** : contact NF S0, contacteur K1 (Finder 22.32.0.024.4320, bobine AC/DC sur 24 V DC), bloc auxiliaire Finder 022.33 (13-14 auto-maintien, 23-24 en série avec S0 21-22 vers l'entrée IN8 de la PiBot). La coupure de puissance est-elle bien assurée par K1 ? Faut-il une diode sur la bobine ?
2. **Calibres** : embase C14 10 A, interrupteur Q0 20 A, disjoncteur F1 C10 1P+N, fils 1,5 mm² / 0,75 mm². Variateur 2,2 kW à pleine charge : courant d'entrée ? (peut exiger C14 → C20 16 A et F1 C16)
3. **Alimentations** : G2 24 V avant K1 (toujours sous tension : PiBot, Pi, capteurs), G1 36 V moteurs et VFD après K1. Polarités, protections, 0 V relié au PE en un seul point.
4. **Terre** : PE sur toutes les masses, tresse de porte, blindages.
5. **Entrées PiBot** : IN8 (AU, NF, sans `:low` dans FluidNC) et IN9 (sélecteur broche S3 → `safety_door_pin`) : niveaux, logique, câblage.
6. **Cohérence** : incohérences entre folios, repères en double, bornes non reliées, renvois faux.

## Ce qu'on attend

Réponds par une liste d'**erreurs certaines**, puis de **doutes**, avec le folio concerné. Dis clairement ce que tu ne peux pas vérifier sur une image.
