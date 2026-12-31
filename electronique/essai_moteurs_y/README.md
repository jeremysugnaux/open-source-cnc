# Essai à vide des deux moteurs Y

`essai_y.yaml` : configuration FluidNC v4.0.3 pour la PiBot V5.88 Ultra, **réservée à cet essai**. Ni alarmes moteurs, ni capteurs, ni homing, ni limites de course : ne jamais usiner avec.

| Moteur | Sortie blanche | STEP | DIR |
|---|---|---|---|
| Y1 | « Y » (XWIVP2) | i2so.5 | i2so.4 |
| Y2 | « A » (XWIVP4) | i2so.13 | i2so.12 |

Un seul axe Y à deux moteurs, 320 pas/mm (vis au pas de 5 mm, iCL57 réglés sur 1600 impulsions par tour), 300 mm/min au maximum.

## Charger le fichier depuis le PC (36 V coupé)

1. Télécharger `essai_y.yaml` avant de quitter le Wi-Fi de la maison.
2. Retirer le cavalier de l'essai USB (H1), ne pas brancher l'USB, puis mettre le 24 V.
3. Wi-Fi `FluidNC`, puis `http://192.168.0.1`.
4. Onglet FluidNC, « Local Filesystem » : cliquer sur `config.yaml` pour en garder une copie. **Ne pas l'écraser.**
5. Envoyer `essai_y.yaml` au même endroit.
6. Dans les commandes : `$Config/Filename=essai_y.yaml`, puis `$Bye` (redémarrage).
7. Se reconnecter et taper `$SS` : on doit lire `Machine ESSAI MOTEURS Y A VIDE`.

Retour au réglage d'usine : `$Config/Filename=config.yaml`, puis `$Bye`.

## Avant de mettre le 36 V

- Fiche de Y2 sur la sortie « A », pas sur « X ».
- Polarité 36 V contrôlée sur la fiche de chaque moteur.
- L'arrêt d'urgence **et** le bouton rouge coupent bien K1.
- Les deux accouplements Y desserrés, tresses isolées.
- DIP des deux moteurs identiques, sur 1600.

## Essai

`$J=G91 G21 F100 Y5` : un tour en 3 secondes environ. `$J=G91 G21 F100 Y-5` : retour.
Les deux arbres doivent faire **un tour complet dans le même sens**, vus de l'avant de chaque moteur. Sinon, ne pas resserrer les accouplements : ajouter `:low` au `direction_pin` du moteur à inverser.

`va_et_vient_y.nc` : 5 allers-retours de 50 mm à 300 mm/min (moins de 2 minutes), retour au point de départ. Sans outil, broche coupée, portique au milieu de la course et arrêt d'urgence vérifié avant de lancer, car rien n'arrête l'axe en bout de course.

## À remettre avant tout usinage

`fault_pin` (alarmes, gpio.37), arrêt d'urgence, capteurs, homing et limites de course.

## Contrôles faits

Brochage lu sur la sérigraphie du dos et comparé à la carte `pibot_5_88_ultra_map.h` de grblHAL. Fichier chargé sans erreur dans le code de FluidNC v4.0.3 compilé sur PC, avec une sortie I2S simulée : aller-retour de 5 mm = 3200 impulsions sur chaque moteur. `va_et_vient_y.nc` simulé de même : 160 000 impulsions sur chaque moteur, inversions de sens simultanées, fin normale du programme. Sur la vraie carte (31 déc. 2026), les deux moteurs Y tournent dans le même sens et ensemble.
