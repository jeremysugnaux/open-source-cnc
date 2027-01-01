# Arrêt d'urgence dans son propre boîtier (1er janvier 2027)

L'arrêt d'urgence S0 quitte le boîtier de commande et retourne dans son boîtier jaune Pizzato, avec son câble W7. Le vert, le rouge et le sélecteur de broche S3 restent dans le boîtier de commande. Schéma officiel : `../qet/armoire_CNC.qet` rév. P, folios 5 et 12.

![Étape 1](branchement_etape_1.png)

- [Boîtier de commande seul, pour le téléphone](boitier_commande_etape_1.png)
- [Schéma simplifié](schema_au_separe.png) · [branchement complet, objets réels](branchement_complet.png) · [plus tard, avec un 2e AU](schema_au_separe_avec_2e_AU.png)

Sur les dessins : étiquette blanche arrondie « fil N » = numéro imprimé sur le fil ; rectangle bleu « borne N » = vis du bouton ou de K1. Les deux numéros ne correspondent pas : **fil 2 sur borne 3, fil 3 sur borne 4**.

## Câble de l'AU

**UNITRONIC FD CY 5 × 0,34** (Conrad 609288, déjà acheté pour les moteurs), environ 3,5 m, à mesurer. Le contacteur K1 ne demande que ≈ 0,1 A (2,2 W sous 24 V). Le fabricant donne 0,5 mm² au minimum pour les bornes du bloc E2 : mettre un **embout** sur chaque fil et tirer dessus pour contrôler.

Couper d'abord les rallonges des capteurs : sur les 40 m, le calcul prévoit déjà 34 à 40 m. S'il en manque : câble de commande 5 × 0,75 (4 fils numérotés + vert-jaune non utilisé).

Entrées du boîtier jaune : prédécoupes M20 sur les côtés, M16 au fond. Le câble fait 6,8 mm : il va dans un presse-étoupe M16 (5–10 mm), pas dans les M20 achetés (10–14 mm).

| W7 | AU (boîtier jaune) | Armoire | Étape |
|---|---|---|---|
| brun | contact 1, borne 11 | X3:2 (+24 V) | 1 |
| blanc | contact 1, borne 12 | WAGO, avec le fil 1 du 18G0,5 | 1 |
| gris | contact 2, borne 21 | PiBot GPIO 36, signal | 2 |
| jaune | contact 2, borne 22 | K1:23 | 2 |
| vert | libre | libre, isoler les deux bouts | – |
| tresse | coupée, isolée | terre (PE) | 1 |

## Boîtier de commande (18G0,5)

| Fil | Bouton | Armoire | Étape |
|---|---|---|---|
| 1 | rouge, borne 1 | WAGO, avec le blanc de l'AU | 1 |
| 2 | vert, borne 3 (+ pont vers rouge, borne 2) | K1:13 | 1 |
| 3 | vert, borne 4 | K1:14 (pont vers A1 déjà fait) | 1 |
| 4, 5 | réserve pour le 2e AU | isoler | – |
| 6 | S3, 1er contact, borne 3 | PiBot GPIO 48, signal | 3 |
| 7 | S3, 1er contact, borne 4 | PiBot GPIO 48, GND | 3 |
| 8, 9 | S3, 2e contact | commande du variateur, plus tard | – |

Dans l'armoire, étape 2 : K1:24 → PiBot GPIO 36, GND. Le contact 24 V des prises PiBot reste vide.

Ce qui change par rapport à la rév. N : le +24 V n'entre plus dans le boîtier de commande. Le fil 1 arrive **après** l'AU. La LED du bouton bleu sera donc éteinte quand l'AU est enfoncé.

## Tests, à refaire après toute intervention

**A. Prise 230 V débranchée, couvercle jaune vissé, multimètre au bip.** Les blocs de contacts E2 CF sont fixés au fond du boîtier : couvercle enlevé, le bouton n'appuie sur rien et le contact reste fermé.

| Pointes | Geste | Attendu |
|---|---|---|
| X3:2 et K1:13 | rien | bip |
| X3:2 et K1:13 | AU enfoncé | silence |
| X3:2 et K1:13 | AU relâché, rouge appuyé | silence |
| K1:13 et K1:14 | rien | silence (un bip : fil 3 sur la mauvaise borne, K1 collerait seul) |
| K1:13 et K1:14 | vert appuyé | bip |
| gris (prise GPIO 36 débranchée) et K1:23 | rien, puis AU enfoncé | bip, puis silence |

Un résultat différent : ne pas remettre le courant.

**B. Sous tension, armoire fermée.** Trois fois de suite :

1. Vert : K1 colle. AU : K1 retombe, le 36 V disparaît.
2. Tourner l'AU pour le relâcher : **K1 ne doit pas recoller seul.** Il faut le vert.
3. Même chose avec le rouge.

Puis fil coupé : débrancher la prise, sortir le brun de X3:2 et l'isoler, rebrancher, appuyer sur le vert : rien ne doit coller. Débrancher, remettre le brun, refaire A et B.

**C. PiBot**, avec la LED près de chaque prise : GPIO 36 allumée quand K1 est collé, éteinte avec l'AU ou le rouge ; GPIO 48 allumée sur USINAGE, éteinte sur OUTIL.

## Limites

- Si W7 est écrasé, le brun et le blanc peuvent se toucher : l'AU ne couperait plus. Protéger le câble et tester l'AU à chaque séance.
- L'AU coupe l'alimentation du variateur, mais la broche continue sur son élan.
- Le contact 2 est un plus : sans lui, la PiBot voit quand même l'arrêt par K1 23-24. Le contact 1 est celui de la sécurité.
- Pas vu en photo : position des blocs dans le boîtier jaune et des bornes derrière les boutons. Se fier aux numéros gravés (…1-…2 = fermé au repos, …3-…4 = ouvert).

## Plus tard : 2e AU dans le boîtier de commande

Les deux en série, chacun avec 2 contacts fermés au repos :

- contact 1 : entre le fil 1 et la borne 1 du rouge ;
- contact 2 : le jaune de W7 quitte K1:23 et va sur le fil 4 ; le fil 5 va sur K1:23.

Prendre un modèle dont les contacts se fixent **derrière le bouton**, comme les Schneider déjà montés (XB5AS8442 + ZBE102), pas un bloc à fixer au fond. Refaire tous les tests, avec chaque AU séparément.

## Sources

[Boîtiers Pizzato ES](https://cdn.i-pulse.nl/isotron/production/products/636/datasheet-pizzato-es.pdf) · [bloc E2](https://wolfautomation.com/content/pizzato-e2c-single-contactblck-techdata.pdf) · K1 : photo de l'armoire et [fiche Finder 22.32](https://uk.rs-online.com/web/p/contactors/7892708). Images : `python3 sources/schema_au_separe.py .`, `python3 sources/dessin_physique.py .` et `python3 sources/boitier_commande.py .` (SVG), puis export PNG.
