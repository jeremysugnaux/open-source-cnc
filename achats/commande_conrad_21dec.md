# Commande Conrad : ce qui reste à acheter (mise à jour du 22 déc. 2026)

Liste unique pour un seul panier Conrad (conrad.ch), sans rien de déjà commandé. Prix et délais lus sur conrad.ch le 22 déc.
Conrad ne reprend pas le câble coupé au mètre : **mesurer avant de commander**.

## À commander

| ☐ | Article | N° Conrad | Qté | Prix | Total | Note |
|---|---|---|---|---|---|---|
| ☐ | Bouton bleu lumineux Schneider **XB5AW36B55** (S4), LED 24 V, 1 NO + 1 NF | [3757293](https://www.conrad.ch/fr/p/3757293.html) | 1 | 20.95 | 20.95 | Allume et éteint le Raspberry Pi. Livré le 18 janv. Le n° 1982312 (27.95) n'est livré que le 17 févr. |
| ☐ | Bouton blanc Schneider **XB5AA115** (S5), à rappel, 1 NO | [3757276](https://www.conrad.ch/fr/p/3757276.html) | 1 | 9.70 | 9.70 | Pause / Reprise. Livré le 14 janv. La fiche Conrad écrit « contact fermé » par erreur, [Schneider](https://www.se.com/it/it/product/XB5AA115) donne 1 NO. En noir : [3757280](https://www.conrad.ch/fr/p/3757280.html), même prix, 21 janv. |
| ☐ | Boîte à boutons vide en plastique, trous Ø 22 : **À CHOISIR** (voir dessous) | 700318 ou 446841 | 1 | 37.95 ou 35.95 | 37.95 | Compté au prix de la 6 trous. |
| ☐ | Câble du pupitre : Lapp ÖLFLEX CLASSIC 110, 18 G 0,5 mm², au mètre | [600185](https://www.conrad.ch/fr/p/600185.html) | ≈ 4 m **(à mesurer)** | 5.35 /m | ≈ 21.40 | Armoire → pupitre, + 0,5 m. 13 fils utilisés, 4 de réserve + vert-jaune (folio 12 du schéma). Ø 10,5 mm. |
| ☐ | Presse-étoupe M20 polyamide TRU COMPONENTS (serrage 10–14 mm) | [1593301](https://www.conrad.ch/fr/p/1593301.html) | 2 | 0.55 | 1.10 | Un à l'armoire, un au pupitre. Perçage Ø 20,5. |
| ☐ | Câble signaux de chaîne Lapp UNITRONIC FD CY **5 × 0,34 mm²**, blindé, au mètre | [609288](https://www.conrad.ch/fr/p/609288.html) | ≈ 14 m **(à mesurer)** | 3.54 /m (dès 10 m) | ≈ 49.55 | 5 fils par moteur iCL57 : PUL, DIR, ENA, 0 V commun, alarme. Y gauche ≈ 1,5 m, Y droite ≈ 2,5 m, X ≈ 3 m, Z ≈ 3,5 m, + 10 %, + 1 m pour la commande du variateur (W1). Ø 6,8 mm : presse-étoupes M16. Remplace le 609214. |
| ☐ | Câble de terre pour les chaînes : Lapp ÖLFLEX FD CLASSIC 810, 3 G 1,5 mm², au mètre | [602051](https://www.conrad.ch/fr/p/602051.html) | ≈ 5 m **(à mesurer)** | 2.90 /m | ≈ 14.50 | Terre de la machine : X1:PE7 → cadre → portique → Z. Seul le fil vert-jaune sert, isoler les deux autres. Aucun fil vert-jaune seul prévu pour les chaînes n'a été trouvé au mètre. |

**Total ≈ 155.15 CHF** + port 9.95, dont ≈ 85.45 pour le câble au mètre.

### La boîte, pas encore choisie

| Boîte | N° | Prix | Livraison | Quand la prendre |
|---|---|---|---|---|
| Eaton **M22-I6**, 6 trous, 252 × 80 × 56 mm, entrées M20 | [700318](https://www.conrad.ch/fr/p/700318.html) | 37.95 (Digitec 26.50) | 30 déc. (Digitec mi-janvier) | L'AU va dedans : AU + S1 + S2 + S3 + S4 + S5 = 6. |
| Schneider **XALD05**, 5 trous | [446841](https://www.conrad.ch/fr/p/446841.html) | 35.95 | 30 déc. | L'AU garde son propre boîtier : S1 à S5 = 5. |

L'AU Pizzato se démonte, mais son 2e bloc de contacts se monte peut-être au fond du boîtier : regarder la photo avant de commander.

Pas de prises entre l'armoire et la machine : les câbles passent par les 15 presse-étoupes M16 et le M20 CEM **déjà achetés**.

Pas dans cette liste : le relais K2 (SSR-41FDD + socle), à prendre sur AliExpress. Retirés le 22 déc. avec le mini PC : traversées HDMI et USB, câbles courts HDMI et USB, diode 1N4148.

## Optionnel

| ☐ | Article | N° Conrad | Qté | Prix | Quand |
|---|---|---|---|---|---|
| ☐ | AU Schneider **XB5AS8442** (coup de poing Ø 40, rotation, 1 NF) + bloc **ZBE102** (1 NF) + étiquette jaune **ZBY9330** | à chercher | 1 + 1 + 1 | ≈ 23 + 5 + 5 | Seulement si l'AU Pizzato ne se démonte pas de son boîtier pour aller dans la boîte choisie. Il faut 2 NF au total (K1 et PiBot). |
| ☐ | Résistance 2,2 kΩ 1 W (R1) | à chercher | 1 | ≈ 0.50 | Seulement si la LED bleue luit faiblement à l'arrêt. |
| ☐ | Pince à sertir pour cosses pré-isolées (rouge / bleu / jaune) | à choisir | 1 | 20–40 | Si tu n'en as pas : nécessaire pour l'assortiment de cosses TRU (checklist finale). |

## Déjà acheté (rappel, ne pas recommander)

ÖLFLEX FD 810 2 × 1 (alim moteurs, livré), câble broche 4G1, embase C14 + cordon T12, fils 1,5 / 0,75, presse-étoupes M16, thermostat B8, RJ45 X4 + câble patch.
