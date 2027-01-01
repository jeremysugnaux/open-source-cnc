# Réglages FluidNC de la machine complète

`config_machine.yaml` : PiBot V5.88 Ultra, FluidNC 4.0.3 ou 4.1.1, schéma rév. N. **Pas encore essayé sur la vraie machine.** Faire les étapes dans l'ordre et s'arrêter dès qu'un résultat ne correspond pas.

> **Ne pas charger `config_machine.yaml` pour l'instant** : le sens de X et de Y est à confirmer (1er janvier 2027). Un sens faux enverrait l'axe à l'opposé de son capteur pendant l'origine. La place des capteurs Y est aussi à confirmer.
>
> Déjà vérifié sur la machine : Z+ monte, le rouge et l'arrêt d'urgence coupent K1, les alarmes sont fermées au repos sous 36 V.

## 1. Où va chaque fil

![Prises d'entrée](prises_entrees_pibot.png)

Le numéro GPIO est écrit au dos de la carte. Sur chaque prise à 3 contacts : **signal** du côté de la carte SD, **GND** au milieu, **24 V** de l'autre côté.

| Quoi | GPIO | Signal | GND | 24 V |
|---|---|---|---|---|
| Capteur X (à droite) | 42 | blanc | vert | brun |
| Capteur Y1, **côté du moteur branché sur « Y »** | 40 | blanc | vert | brun |
| Capteur Y2, **côté du moteur branché sur « A »** | 39 | blanc | vert | brun |
| Capteur Z (en haut) | 38 | blanc | vert | brun |
| Arrêt d'urgence + K1 | 36 | fil 4 du pupitre | K1:24 | vide |
| Sélecteur broche S3 | 48 | fil 6 | fil 7 | vide |
| Alarmes moteurs | 37 | jaune du moteur X | brun du moteur Z | vide |
| Pause (blanc) | 41 | fil 10 | déjà par le fil 7 | vide |
| Play (bleu) | 3 | fil 11 | déjà par le fil 7 | vide |
| Palpeur, plus tard | 47 | un fil | l'autre fil | vide |

- **Couleurs des capteurs** : celles de la rallonge grise. Sur le capteur : noir → blanc, bleu → vert, brun → brun. Le + et le 0 V peuvent aussi être pris sur X3, comme au schéma : ce sont les mêmes potentiels.
- **Arrêt d'urgence** : le fil 5 du pupitre va sur K1:23.
- **Lampe du bouton bleu** : fil 12 sur `IO.5-MOS-GND` (bornier orange). Jamais de +24 V en direct sur cette borne.
- **Alarmes, bornes grises** : gauche = brun Y2 + jaune Y1 ; milieu = brun X + jaune Y2 ; droite = brun Y1 + jaune Z.
- **Moteurs, prises blanches à 4** : X → « X », Y1 → « Y », Z → « Z », Y2 → « A ».
- Pause et Play peuvent rester débranchés : ils ne bloquent rien. **S3, arrêt d'urgence et alarmes doivent être branchés**, sinon l'entrée est lue comme un défaut.
- Cavaliers : SW-VCC sur VMOT (24 V), niveau des sorties moteurs sur 5 V, GPIO.3 sur « entrée ».

## 2. Pourquoi `:low` ou non

Chaque entrée est tirée à 3,3 V. Quand le contact se ferme vers GND, l'optocoupleur la met à 0 (schéma officiel de la PiBot).

| Entrée | Contact | Au repos | Réglage |
|---|---|---|---|
| 4 capteurs IWF12-04**NO** | se ferme devant le métal | ouvert | `:low` |
| Palpeur, Pause, Play | se ferme quand il agit | ouvert | `:low` |
| Arrêt d'urgence + K1 | s'ouvre quand il agit | fermé | rien |
| S3 | ouvert sur OUTIL | fermé sur USINAGE | rien |
| Alarmes en série | s'ouvre en défaut (vérifié au repos le 1er janvier 2027) | fermé, 36 V présent | rien |

Pour les trois derniers, un fil coupé arrête aussi la machine. **Pour les capteurs, non** : un fil coupé passe inaperçu, d'où le test de la section 5 à refaire après toute intervention.

## 3. Avant de charger le fichier (accouplements desserrés)

1. **Rouge et arrêt d'urgence** : Marche, K1 colle. Rouge : K1 retombe, le 36 V disparaît. Recommencer avec l'arrêt d'urgence. **Si l'un des deux ne coupe pas, s'arrêter là.**
2. **Capteurs, au multimètre (V continu)**, capteur alimenté en 24 V, fil noir pas encore relié à la PiBot, métal devant : brun–noir ≈ 24 V = NPN, bon. Bleu–noir ≈ 24 V = PNP, ne pas le brancher.
3. **Alarmes**, un moteur sous 36 V, fils jaune et brun en l'air, test diode, rouge sur jaune : 0,1 à 1,5 V = fermé, bon. « OL » = ouvert : ne pas câbler en série, voir le folio 12.
4. Polarité du 36 V sur les fiches de X et Z, DIP sur 1600 comme les Y.

## 4. Charger le fichier (36 V coupé)

1. Télécharger `config_machine.yaml`, puis passer sur le Wi-Fi de la PiBot.
2. L'envoyer dans les fichiers de la carte, **à côté** des autres, sans rien écraser.
3. Taper `$Config/Filename=config_machine.yaml`, puis `$Bye`.
4. Se reconnecter et taper `$SS` : lire `Machine CNC COMPLETE V1`, sans ligne `ERR`.

L'état « Alarm » au démarrage est normal. Retour en arrière : `$Config/Filename=essai_y.yaml`, puis `$Bye`.

## 5. Tester chaque entrée à la main (rien ne bouge)

Taper `?` et lire les lettres après `Pn:`. Une petite LED s'allume aussi près de la prise quand le contact est fermé.

| Geste | Attendu |
|---|---|
| 36 V coupé | `R` et `F` |
| Marche, S3 sur USINAGE | plus aucune lettre |
| Rouge, puis arrêt d'urgence | `R` et `F` reviennent à chaque fois |
| S3 sur OUTIL | `D` |
| Métal devant le capteur X, puis Z | `X`, puis `Z` |
| Métal devant chaque capteur Y | `Y` |
| Pause, Play, palpeur (s'ils sont branchés) | `H`, `S`, `P` |
| Débrancher une seule alarme à la fois | `F` pour chacun des 4 moteurs |

**Séparer les deux capteurs Y** : taper `$Limits`. `y` minuscule = capteur Y1, `Y` majuscule = capteur Y2. `!` pour sortir.

## 6. Tester les sens, un moteur à la fois

Axe **au milieu** de sa course, main sur l'arrêt d'urgence. Marche, Reset, puis `$X` pour déverrouiller. Accouplements encore desserrés, on regarde l'arbre ; ensuite serrer l'axe testé et refaire le même petit mouvement.

| Commande | Doit aller |
|---|---|
| `$J=G91 G21 F100 X-5` | vers la gauche |
| `$J=G91 G21 F100 Z-5` | vers le bas |
| `$J=G91 G21 F100 Y-5` | vers l'avant, les deux moteurs ensemble |

- Retour : même commande avec `5` au lieu de `-5`. Avant l'origine, la carte refuse d'aller plus loin que le point de départ dans le sens positif : c'est normal.
- Mauvais sens : ajouter `:low` au `direction_pin` de l'axe. **Pour Y, sur les deux moteurs.** Un sens faux enverrait l'axe dans la butée opposée pendant l'origine.
- **Bon capteur du bon côté Y**, accouplements Y desserrés : tout couper, débrancher la prise « A », remettre en marche, refaire `Y-5`. Le moteur qui tourne est Y1. Le capteur de **ce côté** doit donner `y` minuscule. Sinon, échanger les prises 40 et 39 : croisés, ils mettraient le portique de travers.

## 7. Première origine

1. Régler chaque capteur, 36 V coupé, axe poussé à la main : la LED s'allume alors qu'il reste **au moins 2 à 3 mm** avant la butée. Les plaques en alu sont vues de plus près que l'acier (environ 1 à 2 mm).
2. Portique d'équerre, accouplements serrés, chaque axe à environ 5 cm de son capteur, main sur l'arrêt d'urgence.
3. `$HZ`, vérifier. Puis `$HX`. Puis `$HY`. Un seul à la fois. Si l'axe s'éloigne du capteur ou ne s'arrête pas : arrêt d'urgence.
4. Seulement ensuite `$H`, qui fait Z, X, puis Y. Le recommencer 5 à 10 fois.
5. `ALARM:8` : l'axe n'a pas assez reculé pour quitter le capteur, passer `pulloff_mm` de 3 à 5. `ALARM:9` : capteur pas trouvé.

## 8. Mesurer les courses

Après l'origine, aller lentement vers l'autre bout par petits pas, sans dépasser : X 520, Y 700, Z 120 sont des valeurs du manuel et du modèle 3D, **pas des mesures**. Garder au moins 5 mm avant la butée, contrôler les chaînes, puis corriger `max_travel_mm`. Rien n'arrête l'axe de ce côté, sauf cette valeur.

## Vitesses

| | Départ | Objectif, à confirmer par essais |
|---|---|---|
| X et Y (toujours égales, FigUI prend la plus lente) | 2500 mm/min, accélération 100 | 4000 à 5000, accélération 200 à 300 |
| Z | 1000 mm/min, accélération 100 | 2000 au plus |

## Broche

Le bloc `10V:` est en commentaire : sans lui, `M3` ne commande rien, même si l'écran affiche une vitesse. À activer quand le variateur sera câblé et contrôlé. Il utilise GPIO.6 (0-10 V) et GPIO.7 (marche, sortie `Out1` / `Out Common`), d'après le schéma officiel de la carte. Le schéma rév. N parle d'un relais du kit : à trancher à ce moment-là. S3 reste en série dans le fil de marche.

## À savoir

- `reset_pin` seul n'empêche pas de lancer l'origine arrêt d'urgence enfoncé. C'est l'alarme moteurs (36 V absent) qui la bloque : ne pas enlever `fault_pin`.
- **`$X` ne protège pas d'un 36 V coupé** (vu en simulation, 4.0.3 et 4.1.1). Au démarrage ou après un Reset, il déverrouille même avec `F` affiché : la position à l'écran change alors que rien ne bouge. Seul `$H` reste bloqué. Toujours vérifier que `F` a disparu avant `$X`. Si l'alarme arrive machine déverrouillée, `$X` ne fait rien tant qu'on n'a pas fait Reset.
- Après une coupure du 36 V, la position est perdue : Marche, Reset, puis `$H`.
- Pas de carte SD : simple message au démarrage, rien n'est bloqué.

## Contrôles faits

Fichier chargé sans erreur dans FluidNC 4.0.3 et 4.1.1 compilés sur PC, avec entrées, moteurs et capteurs simulés. Vérifié dans les deux versions : chaque entrée et sa lettre, origine Z puis X puis Y, remise d'équerre de Y1/Y2 (2 mm d'écart au départ, moins de 0,1 mm après), limites de course, Pause / Play et lampe, S3, arrêt d'urgence en mouvement, alarme moteur, capteur absent, bloc broche activé. La simulation ne dit rien du câblage, du sens réel des moteurs, ni du type des capteurs.
