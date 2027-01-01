# Broche 2,2 kW + variateur : comparatif des offres (6 déc 2026)

> **Mise à jour du 1er janv. 2027 :** contrôle complet de l'offre A avant commande dans [verification_broche_2027-01-01.md](verification_broche_2027-01-01.md).

But : trouver un kit **broche carrée 2,2 kW refroidie par air, ER20 + variateur (VFD) 230 V monophasé**, pilotable en 0–10 V ou RS485 par la PiBot, livrable en Suisse, qui se monte sur la plaque **MP-014**.

## Ce qu'attend la plaque MP-014 (vérifié)

Mesuré dans `Manufacturing/Step/MP-014 — Spindle Mounting Plate.step` et sur le plan JLCCNC :

- 8 trous **taraudés M6×1** (la plaque est taraudée, la broche se visse par l'avant avec 8 vis M6 × 25 + rondelles, manuel §7.5).
- 2 rangées de 4 trous, **entraxe des rangées 95 mm**, **pas de 35 mm** dans chaque rangée (105 mm d'un bout à l'autre).
- Le manuel dit seulement « 2.2 kW air-cooled » et renvoie à des « purchasing references » qui ne sont pas dans le dépôt.

Une broche **ronde Ø 80 mm** (avec collier) ne se monte **pas** directement : il faudrait un support de collier vissé sur MP-014 (pièce en plus, et on perd de la course en Z).

## Taux et taxes utilisés

- EUR → CHF : **0,9234** (cours du 4 déc 2026, tradingeconomics). La banque ou la carte ajoute souvent 1 à 2 %.
- Depuis le 1er janv. 2025, **eBay et AliExpress perçoivent eux-mêmes la TVA suisse (8,1 %)** à l'achat (plateforme = « fournisseur réputé »). En principe pas de TVA ni de frais de dédouanement à payer au livreur. **Estimé** : le montant exact n'apparaît qu'au paiement.
- Droits de douane : la Suisse a supprimé les droits sur les produits industriels (moteurs inclus) au 1er janv. 2024 → 0 CHF.

## Les offres

| # | Offre | Prix article | Port vers CH | Total livré estimé | Bride MP-014 | Variateur | Délai | Retour / SAV |
|---|---|---|---|---|---|---|---|---|
| A | [eBay.de – Powace / RATTM, broche carrée + VFD HY, stock Allemagne](https://www.ebay.de/itm/117203072284) | 297,28 EUR TTC (TVA DE 19 %) **vérifié** | 8,65 EUR DHL Paket International **vérifié** | **≈ 257 à 305 CHF** (voir calcul) + jeu de pinces ER20 si absent | Pas de 35 mm **vérifié sur le plan du vendeur** ; corps 80 mm ; entraxe des rangées non coté → **à demander** | **Huanyang** 2,2 kW (HY02D223B), entrée 1 ou 3 × 220 V, RS485 + 0–10 V ; courant annoncé 10 A | Livraison annoncée 10–15 déc à 1066 **vérifié** | 30 jours, retour à la charge de l'acheteur ; garantie UE 2 ans ; vendeur 99,6 % (4 630 avis) |
| B | [AliExpress – HLTNC, broche carrée + VFD YL620 ou HY, depuis la Chine](https://de.aliexpress.com/item/1005001821647790.html) | 318,19 CHF TTC (220 V, VFD YL620) ; 349,19 CHF (autres variantes, VFD HY) **vérifié** | 189,34 CHF **vérifié** (variante YL620) | **≈ 508 CHF** (YL620) | Broche carrée, plan de bride non trouvé sur la page → **à demander** | YL620 ou Huanyang selon variante, 220 V, RS485 | 15–22 déc **vérifié** | Protection acheteur AliExpress ; retour vers la Chine coûteux |
| C | [AliExpress – G-Penny « with flange », depuis la Chine](https://de.aliexpress.com/item/1005011699445300.html) | 177,99 CHF TTC (roulements acier, 220 V) **vérifié** | 178,49 CHF **vérifié** | **≈ 356 CHF** | Carrée avec bride, plan non lu → **à demander** | Marque G-Penny (générique) ; protocole RS485 inconnu, donc pas sûr que la PiBot le pilote en RS485 (0–10 V reste possible) | 15–22 déc **vérifié** | Idem B |
| D | Annonce AliExpress vue par jéjé (lien non retrouvé) | 325,99 CHF | 130,26 CHF express | **≈ 456 CHF** | Non vérifiée | Inclus | Express | AliExpress |
| E | [Sorotec – kit Mechatron HFSAC-8022 + Omron 3G3M1](https://www.sorotec.de/shop/Complete-Set-MT-HFSAC-8022-24-ER16-LC-EN.html) (référence haut de gamme) | 1 620 EUR TTC DE **vérifié** | non lu | **≈ 1 360 CHF + port** (TVA DE retirée, TVA CH ajoutée, estimé) | **Ronde Ø 80 mm, ER16 → incompatible** sans support de collier | Omron 230 V monophasé + filtre secteur | 2 semaines | Revendeur allemand sérieux |

### Calcul de l'offre A

- Article + port : 297,28 + 8,65 = 305,93 EUR = 282,49 CHF.
- Si eBay remplace la TVA allemande par la TVA suisse : 305,93 / 1,19 × 1,081 = 277,91 EUR ≈ **257 CHF**.
- Si le prix reste TTC allemand et qu'eBay ajoute la TVA suisse : 305,93 × 1,081 = 330,71 EUR ≈ **305 CHF**.
- Le contenu annoncé est : broche, VFD HY, câble, manuel. Les **pinces ER20** ne sont pas listées dans le colis : compter un jeu de pinces ER20 en plus (**estimé** 15–25 CHF) si le vendeur confirme qu'elles manquent.

## Ce qui a été écarté (vérifié)

- **AliExpress avec entrepôt en Pologne** : la page HLTNC « Poland Warehouse » ([1005013679383955](https://de.aliexpress.com/item/1005013679383955.html)) affiche « ne peut pas être envoyé à votre adresse » pour la Suisse. Les entrepôts UE d'AliExpress ne livrent en général pas la Suisse.
- **eBay.de VEVOR (stock tchèque)** [178052586868](https://www.ebay.de/itm/178052586868) : 143,82 EUR mais « pas d'envoi en Suisse ».
- **eBay.de Powace avec 14 pinces** [117160015040](https://www.ebay.de/itm/117160015040) : 322,14 EUR, carrée, mais « pas d'envoi en Suisse ».
- **eBay.de RATTM 80 mm rondes** [117164303319](https://www.ebay.de/itm/117164303319), [257482448198](https://www.ebay.de/itm/257482448198) : broche ronde avec collier, et pas de retour pour la seconde.
- **Sorotec HF-Motorspindel 8022 seule** : 1 095 EUR, ronde, sans variateur.
- **Amazon.de** : pas consultable depuis le navigateur utilisé (site bloqué), non comparé.

## Recommandation

**Offre A (eBay.de, Powace / RATTM, stock Allemagne)** : c'est la seule broche carrée + VFD Huanyang trouvée qui est livrable en Suisse depuis l'UE, pour ≈ 257–305 CHF livrés, soit à peu près le budget de 265 CHF de la liste et environ 150 à 250 CHF de moins que les envois depuis la Chine (B, D). Le VFD Huanyang est piloté en RS485 par FluidNC/PiBot, et le 0–10 V reste en secours.

Avant d'acheter, envoyer un message au vendeur (via eBay) :

1. Entraxe des deux rangées de trous de la bride (attendu **95 mm**), et filetage ou passage (**M6**) : la plaque MP-014 est taraudée M6, la broche doit donc avoir des trous de passage Ø 6,5 ou des lamages.
2. Pinces ER20 et écrou inclus ou non.
3. Référence exacte du VFD (HY02D223B ?) et courant d'entrée en monophasé 230 V.

Si l'entraxe n'est pas 95 mm : modifier MP-014 avant l'usinage n'est plus possible (plaques déjà commandées) ; il faudrait percer/tarauder 8 nouveaux trous M6 dans MP-014 à l'entraxe de la broche, si la matière le permet entre les trous des patins.

## Point électrique à vérifier

Un VFD 2,2 kW monophasé peut tirer plus de 10 A à pleine charge (redresseur à condensateurs). L'armoire est prévue en **C10** derrière une fiche T12 (10 A). En usage normal (alu, bois) la broche est loin de 2,2 kW, mais il faut régler dans le VFD le courant nominal du moteur et, si possible, limiter le courant pour rester sous 10 A, ou prévoir une alimentation 16 A. **Estimé, à confirmer avec la notice du VFD reçu.**
