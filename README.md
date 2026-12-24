# Fork : ma construction de la CNC Teys Cocset

Ce fork ajoute tout ce qui a servi à préparer ma machine (le reste du README est celui du projet d'origine) :

| Dossier / fichier | Contenu |
|---|---|
| [`guide_montage/guide_montage_pas_a_pas.md`](guide_montage/guide_montage_pas_a_pas.md) | **Guide de montage pas à pas** : réception des colis, mécanique (ordre du manuel + écarts du fork), armoire, câblage, contrôles, électricien, mise sous tension, FluidNC, homing, broche, premiers tests |
| [`Docs/manuel_fr/`](Docs/manuel_fr/) | **Manuel de montage traduit en français** (non officiel) : PDF [`Docs/CNC Manuel de montage - V1.0 (français).pdf`](<Docs/CNC Manuel de montage - V1.0 (français).pdf>), mêmes numéros de page que l'original, notes du traducteur |
| [`NOTES_PROJET.md`](NOTES_PROJET.md) | Décisions prises, écarts avec le manuel et la BOM, points à vérifier |
| [`achats/`](achats/) | **Liste d'achat v2** (`liste_achat_v2.md` / `.html`, générées par `sources/liste_v2.py`), checklist finale, BOM JLCMC (`JLCMC_BOM_CNC.xlsx`, `jlcmc_bom_panier.csv`), budget (`frais_CNC.xlsx`), comparatifs : broche, coût vs CNC du commerce, écran tactile 27", aspiration, laser croix / palpeur, laser de gravure, 4e axe, mini-tour à métaux. `liste_achat.md/.html` = ancienne liste v1 avec variantes |
| [`mecanique/`](mecanique/) | Pièces MP001…MP018 pour JLCCNC (`jlccnc/`), plan de taraudage corrigé en RH, chaînes porte-câbles, plateau martyr (`martyr/`), base en profilés alu (`base_alu/`), plateau + capot (`plateau_capot/`, rév. A alu/PC, B 20×20 + plexi, C bois), broche ronde Ø80 à eau (`broche_ronde/`) |
| [`electronique/`](electronique/) | Armoire : **schéma rév. F** (SVG + QElectroTech), implantation rév. D, logique marche/arrêt/AU, Raspberry Pi, modèle 3D, pendant FluidNC maison, **pack de relecture pour un autre LLM** (`dossier_revue_llm/`) |
| [`logiciel/cncjs/`](logiciel/cncjs/) | CNCjs sur PC Windows + simulateur FluidNC (sans machine) |
| [`interface/`](interface/) | **Interface web de contrôle maison** (JavaScript + Node.js) avec simulateur FluidNC intégré et palpage guidé : lancer `interface/demarrer.bat` sur Windows |
| [`outillage/`](outillage/) | Fraises, forets, pinces ER20 : analyse de cncfraises.fr, liste d'achat de départ, paramètres de coupe (paramCoupe), conversion des bibliothèques Fusion 360 vers l'interface |
| [`gcode_tests/`](gcode_tests/) | G-codes de test pour gSender / CNCjs : essai à vide et usinage léger |

---

# Teys COCSET — CNC Machine

**Designed for builders. Built to be shared.**

A DIY CNC machine designed by Teys Cocset, with the ambition of making precision engineering and CNC manufacturing more accessible.

Developed in collaboration with manufacturing partners in Shenzhen, China.

## Downloads

The mechanical design package includes:

- Illustrated 76-page mechanical assembly manual
- Mechanical bill of materials (BOM)
- 3D STEP files

## Technical specifications

- Working area: 700 × 520 × 100 mm
- External dimensions (excluding motors): 940 × 920 mm
- Architecture: Moving gantry
- Frame: Aluminium extrusions
- Linear motion: Linear guide rails
- Transmission: Ballscrews
- Spindle power: 2.2 kW

## Project scope

This project covers the mechanical design of the CNC machine. Electronics, electrical wiring, control systems, commissioning and machine safety are outside the scope of the supplied design package.

## Feedback and contributions

Feedback, documentation corrections and technical improvement suggestions are welcome through GitHub Issues.


## Licensing

Please refer to the applicable licence and usage terms accompanying the downloadable files.
