# Connecteur PrusaSlicer pour Claude (Windows)

Claude pose lui-même une pièce sur le plateau de PrusaSlicer, dans la fenêtre déjà ouverte. Trancher et lancer l'impression restent des gestes manuels.

## Installer (une fois)

Double-cliquer sur `prusaslicer.mcpb`, puis « Installer » dans l'app Claude. Si rien ne s'ouvre : app Claude, Réglages, Extensions, Réglages avancés, « Installer l'extension… ».

## Ce qu'il fait

| Outil | Rôle |
|---|---|
| `envoyer_au_plateau` | `fichiers` (chemins complets sur le PC : STL, STEP, 3MF, OBJ), `copies` |
| `etat_prusaslicer` | PrusaSlicer ouvert ou non, titre des fenêtres |

- Le fichier doit déjà être sur le PC (Claude le copie d'abord dans Téléchargements).
- PrusaSlicer pose chaque pièce **au centre** : touche **A** pour les répartir s'il y en a plusieurs.
- Chaque envoi ajoute des pièces ; il ne remplace rien.
- PC allumé et app Claude ouverte, sinon l'outil n'est pas joignable.

## Comment ça marche

`prusa-slicer.exe --single-instance fichier.stl` transmet le fichier à la fenêtre ouverte (code de PrusaSlicer 2.9.3, `InstanceCheck.cpp`). PrusaSlicer reconnaît sa fenêtre au chemin avec lequel elle a été lancée, donc le connecteur reprend ce chemin dans le programme en cours. Aucun accès réseau, aucune dépendance.

## Modifier

Code dans `source/server/index.js`. Refaire le paquet :

```bash
npx @anthropic-ai/mcpb pack source prusaslicer.mcpb
```
