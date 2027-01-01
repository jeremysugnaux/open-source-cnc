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

# Essai des quatre moteurs (1er janv. 2027)

`essai_xyz.yaml` : X (i2so.2 / 1), Y1 et Y2 comme ci-dessus, Z (i2so.10 / 9). Alarmes des moteurs actives (`fault_pin: gpio.37`). L'arrêt d'urgence, S3 et les capteurs ne sont pas lus par la carte, et il n'y a **aucune limite de course** : ne jamais usiner avec. L'arrêt d'urgence et le bouton rouge coupent le 36 V par K1 (testé 3 fois, dit par jéjé).

1. X et Y au milieu de leur course, cale sous le Z (il peut descendre seul sans courant), plaque du Z vissée au bloc de sa vis.
2. Rouge, envoyer le fichier à côté des autres, `$Config/Filename=essai_xyz.yaml`, `$Bye`, puis `$SS` : `Machine ESSAI 4 MOTEURS`. L'état Alarme est normal sans le 36 V.
3. Vert, LED d'alarme allumée, Déverrouiller.
4. Mode Pas, 1 mm puis 10 mm. Attendu, vu de l'avant : X+ à droite, Y+ vers l'arrière, Z+ vers le haut. Sens faux : `:low` sur le `direction_pin` (pour Y, sur les deux moteurs), à reporter dans `config_machine.yaml`.

Contrôlé dans FluidNC v4.0.3 simulé : 3200 impulsions par moteur pour un aller-retour de 5 mm, démarrage sans 36 V puis déverrouillage, coupure pendant un mouvement (arrêt, ALARM:13). Chargé sans erreur sur la vraie carte le 1er janv. 2027.

Résultat (1er janv. 2027, dit par jéjé) : Z+ monte, c'est bon. De sa place, X+ va à droite et Y+ vient vers lui : **un des deux axes est à l'envers**, et lequel dépend du côté d'où il regarde. L'avant est la face du portique qui porte la broche.

| jéjé est | À inverser | Fichier | Nom lu avec `$SS` |
|---|---|---|---|
| devant | Y, sur les deux moteurs | `essai_xyz_y_inverse.yaml` | `ESSAI 4 MOTEURS Y INVERSE` |
| derrière | X | `essai_xyz_x_inverse.yaml` | `ESSAI 4 MOTEURS X INVERSE` |

**Réponse attendue : ne charger aucun des deux avant**, et ne rien reporter dans `config_machine.yaml`.

## Version rapide (1er janv. 2027)

`essai_rapide_y_inverse.yaml` (`$SS` : `ESSAI RAPIDE Y INVERSE`) et `essai_rapide_x_inverse.yaml` (`ESSAI RAPIDE X INVERSE`, au cas où) : mêmes fichiers, mais X et Y à 5000 mm/min au plus (accélération 200) et Z à 1500 (accélération 100). Ce sont des plafonds choisis par calcul, **pas des vitesses essayées sur la machine**. Toujours aucune limite de course.

- D'abord 1 mm : X+ à droite et Y+ vers le fond, plaque de la broche face à soi. Sinon, ne pas aller plus loin.
- Monter par paliers : 1000, 2000, 3000, puis 5000. Bruit, à-coup ou position perdue : redescendre.
- Changer le plafond jusqu'au prochain redémarrage, sur X **et** Y : `$/axes/x/max_rate_mm_per_min=3000`, `$/axes/y/max_rate_mm_per_min=3000`, puis recharger la page de FigUI. Pour toujours : modifier `max_rate_mm_per_min` dans le fichier.
