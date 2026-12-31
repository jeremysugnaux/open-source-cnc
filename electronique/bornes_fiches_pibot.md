# Bornes sur rail et fiches précâblées pour la PiBot

But : remplacer les WAGO volantes par des bornes sur le rail 4 (y 450), reliées à la PiBot par des fiches XH à fil plus gros. État au 31 décembre 2026, **rien n'est commandé**.

## Connecteurs de la carte

- Type **JST XH**, pas 2,5 mm, vendu sous le nom « XH2.54 » : le schéma officiel V5.88 cite `B5B-XH-A`, et la boutique PiBot vend le jeu de câbles « XH2.54 3P ×10, 4P ×7, 5P ×3 ».
- Plus gros fil accepté par un contact XH (fiche JST) : **AWG 22, soit 0,33 mm²**, isolant Ø 1,9 mm au plus. Impossible de monter plus gros.
- Embout conseillé : 0,34 ou 0,5 mm². Les bornes PT2.5 acceptent dès 0,14 mm² (fiche Phoenix de l'original).

## Quantités

| Usage | Bornes | Fiches |
|---|---|---|
| Moteurs X, Y1, Y2, Z : GND, DIR, STEP | 12 | 4 à 4 contacts |
| Capteurs IN1 à IN4 (signal) | 4 | 4 à 3 contacts |
| Pupitre IN5, IN6, IN8, IN9 + un GND commun | 5 | 4 à 3 contacts |
| Palpeur IN7 (signal, GND) | 2 | 1 à 3 contacts |
| Alarmes IN10 (signal, GND) | 2 | 1 à 3 contacts |
| Commande du variateur | 4 | 1 à 5 contacts |
| **Total** | **29, donc 30** | **4 + 10 + 1** |

30 bornes de 5,2 mm = 156 mm. Le plan laisse ≈ 190 mm libres sur le rail 4, à gauche de X7. Les 3 bornes grises des alarmes restent.

## Achats proposés

| Article | Quantité | Lien | Prix vu |
|---|---|---|---|
| Fiches XH2.54 **femelles, un seul bout, 22AWG, 30 cm** : 3P, 4P, 5P | 1 lot de 10 de chaque | [AliExpress](https://de.aliexpress.com/item/1005012606538613.html) | dès 1.92 CHF le lot |
| Bornes PT2.5 grises (même annonce que les actuelles) | 3 lots de 10 | [AliExpress](https://de.aliexpress.com/item/1005009111968715.html) | ≈ 3.50 CHF le lot en décembre |
| Ponts FBS5-5 et FBS2-5, à ne pas couper | 1 lot de 10 de chaque | [AliExpress](https://de.aliexpress.com/item/1005009275898732.html) | dès 2.48 CHF le lot |
| Variante suisse : Phoenix PT 2,5 grises, n° 733311 | 30 | [Conrad](https://www.conrad.ch/fr/search.html?search=Phoenix%20Contact%20PT%202%2C5%203209510) | 0.95 CHF pièce |

Les pages produit AliExpress n'ont pas pu être ouvertes (contrôle anti-robot) : prix « dès », options, port et délai à lire avant de payer. Pas de fiche XH précâblée en 22AWG trouvée chez Conrad ou Galaxus.

## Ponts entiers

X3 : un FBS10-5 sur les 10 bornes +24, un sur les 10 bornes 0 V. X2 : un FBS5-5 sur +36, un sur 0V36. X1 : un FBS2-5 sur L1-L2, un sur N1-N2.

## Câblage

Les couleurs des fiches du commerce ne suivent aucune règle : se fier à la **position** du contact (sérigraphie au dos de la carte), jamais à la couleur.
