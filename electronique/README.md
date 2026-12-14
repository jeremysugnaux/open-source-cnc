# Électronique et armoire électrique

Ajouts à la CNC Teys Cocset (le dépôt d'origine ne couvre que la mécanique).

| Fichier | Contenu |
|---|---|
| `schema_armoire_CNC.svg/.png` | Schéma électrique rév. D (coffret Schneider S3D 500 × 500, arrivée C14, AU Pizzato 2 NF) : 230 V (Q0, F1, K1, G1, G2, VFD, broche, PE), circuit de commande 24 V (AU, Arrêt, Marche, auto-maintien KA1), PiBot V5.88 Ultra, 4 × iCL57-23, 6 capteurs, ventilateur |
| `implantation_armoire_CNC.svg/.png` | Plan d'implantation rév. B à l'échelle : plaque Schneider 450 × 450 (3 rails, goulottes, VFD, PiBot, 43 borniers), flancs (ventilateur, grille, Q0, Marche, Arrêt, embase C14), plaque passe-câbles (14 × M16 + 1 × M20) |
| `schema_armoire_CNC.svg/.png` | Schéma électrique rév. B : 230 V (Q0, F1, K1, G1, G2, VFD, broche, PE), circuit de commande 24 V (AU, Arrêt, Marche, auto-maintien KA1), PiBot V5.88 Ultra, 4 × iCL57-23, 6 capteurs, ventilateur |
| `qet/armoire_CNC.qet` | Le même schéma dans QElectroTech (10 folios : synthèse sur une page, puissance, alims, commande/AU, PiBot, moteurs, broche, borniers, nomenclature). Mode d'emploi et limites : `qet/LISEZMOI.md`, aperçus : `qet/apercu/` |
| `implantation_armoire_CNC.svg/.png` | Plan d'implantation à l'échelle : plaque de montage 450 × 675 (rails, goulottes, appareils), flancs (Q0, Marche, Arrêt, ventilateur, grille), plaque passe-câbles (16 × M16 + 2 × M20) |
| `schema_armoire_CNC.svg/.png` | Schéma électrique rév. E (coffret Schneider S3D 500 × 500, arrivée C14, AU Pizzato 2 NF) : 230 V (Q0, F1, K1, G1, G2, VFD, broche, PE), circuit de commande 24 V (AU, Arrêt, Marche, auto-maintien KA1), PiBot V5.88 Ultra et sa commande du VFD (W1), 4 × iCL57-23, 6 capteurs, ventilateur |
| `qet/armoire_CNC.qet` | Le même schéma dans QElectroTech (10 folios : synthèse sur une page, puissance, alims, commande/AU, PiBot, moteurs, broche, borniers, nomenclature). Mode d'emploi et limites : `qet/LISEZMOI.md`, aperçus : `qet/apercu/` |
| `implantation_armoire_CNC.svg/.png` | Plan d'implantation rév. C à l'échelle : coffret Schneider 600 × 500 proposé, plaque ≈ 450 × 550 (4 rails dont un pour le Raspberry Pi, goulottes, VFD, PiBot, 43 borniers), flancs (ventilateur, grille, Q0, Marche, Arrêt, embase C14), plaque passe-câbles (14 × M16 + 1 × M20) |
| `../achats/` | Liste d’achat (v2 : `liste_achat_v2.md` / `.html`), borniers et câbles |
| `raspberry_pi.md` | Raspberry Pi 4 (CNCjs) : USB vers la PiBot à côté du pendant RJ12, antenne, alim 5 V, place et choix du coffret (10 déc.) |
| `controle_armoire.md` | Contrôle du 6 déc. : ce qui manque, incohérences, à décider, mises à jour du schéma |
| `dimensions_composants.md` | Cotes, découpes et dégagements de chaque composant, bilan de place pour le coffret 500 × 400 × 250 |
| `fiches_techniques/` | Liens vers les fiches des composants |
| `sources/` | Générateurs Python des deux plans (`python3 schema.py sortie.svg`) et du fichier QElectroTech (`sources/qet/build.py`) |

**Sécurité :** l'arrêt d'urgence coupe toujours la bobine de K1 en direct. Tout le câblage 230 V doit être contrôlé par un électricien avant la première mise sous tension. Les brochages PiBot, bornes du VFD et type NPN/PNP des capteurs sont à vérifier (voir les notes sur le schéma).
