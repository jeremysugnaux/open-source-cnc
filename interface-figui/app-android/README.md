# App Android de pilotage

FigUI dans une app, pour téléphone ou tablette (Android 8 ou plus récent). **Installation et fonctionnement pas encore essayés sur un vrai appareil** ; la page qu'elle contient est essayée au doigt simulé, sur le simulateur.

![Déplacements et macros sur le même écran](../images/app_android.png)

## Ce qu'elle change par rapport au navigateur

- Un appui long reste un appui : pas de menu, de sélection ni de vibration.
- Les macros sont sous les boutons de déplacement (téléphone) ou dans l'onglet Macros (tablette). Ce sont les mêmes que dans FigUI, enregistrées sur la carte. Sur téléphone, elles ne répondent que machine à l'arrêt.
- « Ajouter les macros de base » : Aller au zéro, Zéro X/Y, Zéro Z. Visible tant qu'il n'y a aucune macro.
- L'écran ne s'éteint pas.
- L'app reste sur le Wi-Fi de la machine, même sans Internet et avec les données mobiles allumées.
- La page est dans l'app : elle s'ouvre aussi pendant un usinage, alors que FluidNC refuse alors de la servir. Plugins et fichiers restent sur la carte.

Bouton ou geste Retour : recharger, réglages Wi-Fi, adresse de la machine, quitter.

## Quand le mode continu s'arrête

Doigt levé, doigt sorti du bouton (12 pixels de marge), geste repris par Android, app en arrière-plan, volet de notifications ouvert, écran éteint, Wi-Fi perdu. Si l'ordre d'arrêt lui-même se perd, la machine n'a que 0,3 s de déplacement d'avance (FigUI envoie de petits morceaux, jamais un long trajet).

**Rien de tout cela ne remplace l'arrêt d'urgence.** « Aller au zéro » monte ou descend à Z 20 puis va à X0 Y0, sans connaître les brides.

« Changement d'outil » et « Sortir la pièce » ne sont pas fournies : elles demandent une prise d'origine, donc les capteurs.

## Installer

Copier `CNC.apk` sur l'appareil, l'ouvrir, accepter l'installation depuis cette source, puis rejoindre le Wi-Fi `FluidNC`. Une mise à jour s'installe par-dessus, sans rien perdre.

## Construire

1. FigUI au commit `96861b1` : `git apply ../modifs-figui/mobile.patch`, `npm ci`, puis `VITE_FIGUI_LOCALE=fr npm run build:esp32`.
2. `./construire.sh …/dist/index.html.gz CNC.apk` (outils et variables en tête du script). Augmenter `versionCode` dans `AndroidManifest.xml` à chaque version.

La page modifiée peut aussi remplacer `index.html.gz` sur la carte : mêmes macros et même arrêt dans le navigateur (154 Ko).

L'APK contient FigUI : il est donc sous GPL-3.0. Sources : [FigUI](https://github.com/figamore/FigUI), `modifs-figui/` et ce dossier.
