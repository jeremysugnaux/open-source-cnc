# Trouver les limites de la machine à vide (2 janvier 2027)

Vitesse, accélération et tenue dans la durée, sans broche, avec le stylo comme témoin. **Pas encore essayé sur la machine**, ni passé dans FluidNC simulé : fichiers relus par `sources/generer.py` (zone, vitesses, stylo levé pendant les trajets rapides, durée).

Une croix est tracée avant chaque série, puis repassée après. **Croix simple = aucune position perdue. Croix double = limite dépassée.**

| Fichier | Ce qu'il fait | Zone X / Y autour du zéro | Durée calculée |
|---|---|---|---|
| `1_vitesse_xy.nc` | 2000, 3000, 4000, 5000, 6000 mm/min, pause avant chaque nouveau palier | ±70 mm | 5,5 min + pauses |
| `2_acceleration_300.nc`, `_400`, `_500` | allers-retours secs de 50 mm en X, Y et diagonale, à 4000 mm/min | ±40 mm | 1,5 min chacun |
| `3_endurance.nc` | 240 trajets en `G0` à la vitesse réglée, 4 blocs, même croix repassée 4 fois | ±50 mm | 6 min à 3500 |
| `4_vitesse_z.nc` | Z à 1000, 1500, 2000, 2500 mm/min, pause avant chaque nouveau palier | Z monte à 35 mm | 1 min + pauses |

Place des croix, à partir du centre de la feuille :

- test 1 : Y +60, de X −60 à X +60 (2000 du côté X−, 6000 du côté X+) ;
- test 2 : Y +30, X −30 / 0 / +30 pour 300 / 400 / 500 ;
- test 3 : au centre.

## Préparer

1. X et Y **au milieu de leur course**, au moins 100 mm libres de chaque côté, chaînes et câbles compris, et 50 mm libres au-dessus du Z. **Rien n'arrête les axes au bout** : pas de capteurs ni de limites dans le fichier d'essai.
2. Feuille A4 scotchée sous le stylo. Zéro X et Y **au centre de la feuille**, zéro Z pointe au contact. Ce zéro au centre n'est pas celui des autres dessins. Les trajets étant symétriques, le sens des axes n'a pas d'importance.
3. Programmes sur la carte SD. Rester à côté, main sur l'arrêt d'urgence.
4. Pour les mesures de départ, taper dans le Terminal :

```
$/axes/x/max_rate_mm_per_min=6000
$/axes/y/max_rate_mm_per_min=6000
$/axes/x/acceleration_mm_per_sec2=200
$/axes/y/acceleration_mm_per_sec2=200
```

Ces réglages s'effacent au redémarrage. Sans les deux premières lignes, la carte plafonne sans prévenir à la vitesse du fichier chargé (3500 au dernier relevé) et les paliers 4000 à 6000 seraient faux. Pour relire une valeur, taper la ligne sans `=6000`. Si la carte refuse 6000, mettre 5000 et s'arrêter à ce palier.

Ne pas monter au-dessus de 6000 : c'est 1200 tr/min aux vis et 32 000 impulsions par seconde, avec des impulsions de 10 µs. À 6000 et accélération 200, il faut 25 mm pour s'arrêter.

## Ordre

1. **Test 1.** À chaque pause, regarder et écouter, puis reprendre ou arrêter.
2. **Test 2**, avec la même ligne d'accélération que le nom du fichier, tapée **avant** pour X et pour Y. 300, puis 400, puis 500.
3. Régler environ **70 %** de la dernière vitesse et de la dernière accélération propres, puis **test 3**. Toucher ensuite les 4 moteurs : tièdes ou chauds, c'est normal ; si on ne peut pas garder la main dessus, s'arrêter là.
4. **Test 4**, après `$/axes/z/max_rate_mm_per_min=2500`. À la dernière pause, le stylo doit juste toucher le papier, comme au départ.

## Quand s'arrêter

Grognement, sifflement fort, claquement, portique qui tremble, croix double ou alarme : la limite est le palier d'avant. En cas d'alarme moteur ou d'arrêt d'urgence, la position est perdue : couper et remettre le 36 V, Reset, déverrouiller, remettre les axes au milieu et refaire les zéros.

## Résultats

| | Dernier palier propre | À garder (≈ 70 %) |
|---|---|---|
| Vitesse X / Y | | |
| Accélération X / Y | | |
| Vitesse Z | | |

X et Y gardent la même vitesse, car FigUI prend la plus lente des deux.

## Ce que ces tests ne disent pas

- La broche ajoutera environ 5 kg sur le Z : refaire les tests 2, 3 et 4 quand elle sera montée. Le résultat du Z sans elle est trop optimiste.
- Rien sur la rigidité à l'usinage ni sur la précision au centième : le trait de stylo ne montre qu'un décalage d'environ 0,3 mm ou plus.
- Les courses complètes ne sont pas parcourues : une zone dure en bout d'axe ne se verrait pas.
