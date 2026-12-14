# STEP constructeur (optionnel)

Déposer ici un STEP téléchargé chez le fabricant, sous le nom ci-dessous, puis relancer
`xvfb-run -a python3 electronique/armoire_3d/assemblage_armoire.py electronique/armoire_3d`.
Le script le pose dans le volume prévu (même centre en largeur/hauteur, collé au rail ou à la plaque).
Si l'orientation est fausse, régler la rotation dans `STEP_CONSTRUCTEUR` (en tête du script), par ex. `[("x", -90)]`.

| Composant | Nom du fichier | Où le trouver |
|---|---|---|
| Coffret Schneider NSYS3D6525P | `NSYS3D6525P.step` | se.com, fiche NSYS3D6525P, onglet « CAD » |
| G1 Mean Well XDR-240E-36 | `XDR-240.step` | meanwell.com, fiche XDR-240, « 3D drawing » |
| G2 Mean Well HDR-60-24 | `HDR-60.step` | meanwell.com, fiche HDR-60 |
| G3 Mean Well DDR-15G-5 | `DDR-15.step` | meanwell.com, fiche DDR-15 |
| K1 Finder 22.32 | `Finder_22.32.step` | findernet.com, série 22, « CAD » |
| A2 Raspberry Pi 4 | `RaspberryPi4.step` | datasheets.raspberrypi.com (il est dans un boîtier DIN : peu utile) |

Ces sites sont bloqués depuis l'environnement cloud qui a généré le modèle (10 déc. 2026) : les composants
sont donc des volumes simplifiés aux cotes des fiches. Ne pas versionner un STEP dont la licence l'interdit.
