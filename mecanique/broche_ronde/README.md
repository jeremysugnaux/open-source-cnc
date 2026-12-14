# Broche ronde Ø 80 à eau sur la plaque MP-014 (proposition, 12 déc 2026)

**Statut : proposition, rien n'est validé ni commandé.** La liste d'achat v2 et le schéma de l'armoire ne sont **pas** modifiés ; les changements à y faire sont listés en fin de document.

## En bref

- **Oui, une broche ronde Ø 80 à eau se monte sur MP-014, mais pas directement** : la semelle du collier (110 mm entre les pattes, 148 mm hors tout) ne tombe pas sur les 2 rangées de trous M6 de MP-014 (95 mm). Il faut une **plaque intermédiaire en alu de 12 mm** (fichiers dans ce dossier), vissée dans les 8 taraudages existants. **MP-014 n'est pas modifiée.**
- **Pas d'impression 3D** pour le support (5 à 6 kg qui vibrent, chaleur, fluage).
- **Pas de perte de course en X** (le collier fait 148 mm, MP-014 164 mm). **La fraise avance d'environ 25 à 30 mm vers l'avant** (axe à 76 mm de MP-014) : la course en Y reste de 520 mm mais elle est décalée. La hauteur de la fraise se règle en faisant glisser la broche dans le collier.
- **Circuit d'eau** : seau de 20 L + pompe 230 V 75 W (fournie avec le kit) + tuyaux de 8 mm + **détecteur de débit** branché sur l'entrée « porte » de la PiBot (pas de débit = pause et broche arrêtée). La pompe est commandée par **K1** : elle tourne dès qu'on appuie sur Marche.
- **Coût** : kit broche à eau livré en Suisse **≈ 190 à 410 CHF** (les frais de port depuis la Chine ne sont pas encore connus) + plaque ≈ 20–60 CHF + circuit d'eau ≈ 60–100 CHF, soit **≈ 270 à 570 CHF, probablement ≈ 320–380 CHF**, contre **≈ 257–305 CHF** pour la broche carrée à air (offre A de `achats/notes_broche.md`). **Surcoût probable : +50 à +150 CHF.**

## 1. Ce que permet la plaque MP-014 (mesuré)

Mesuré dans `Manufacturing/Drawings/MP-014 — Spindle Mounting Plate.step` (le repère du STEP est celui du chariot) :

| Élément | Cote |
|---|---|
| Contour | 164,4 × 140 mm, coins R10, épaisseur 8 mm |
| Face avant | **2 bandes en relief de 0,8 mm**, 26 mm de large, sur toute la hauteur, à 9,75–36 mm de part et d'autre du milieu |
| Trous broche | **8 × M6 taraudés traversants**, 2 rangées à **95 mm**, pas de **35 mm**, à 9 / 44 / 79 / 114 mm du bas |
| Fixation écrou Z (MP-012) | 4 × M6 fraisées, têtes **affleurantes** dans les bandes (entraxe 42 × 20) |
| Patins Z (4 × MGN15) | 16 × M3 fraisées, têtes **affleurantes**, à ±53,65 et ±78,65 mm du milieu |

Toute la face avant est donc plane (vis affleurantes) : une plaque peut s'y poser. Percer de nouveaux trous dans MP-014 est **déconseillé** : derrière, entre ±50 et ±82 mm du milieu, il y a les patins Z.

## 2. Pourquoi une plaque intermédiaire

Collier G-Penny Ø 80 (fiche envoyée par jéjé) : semelle **19 + 110 + 19 = 148 mm**, profondeur 79 mm, semelle de 13 mm, **axe à 64 mm** du pied, hauteur 96 mm.

- Le corps du collier (110 mm) couvre les 2 rangées M6 de MP-014 (95 mm) : les pattes tombent à ±64,5 mm, là où MP-014 n'a pas de trou (et où sont les patins derrière).
- Les vis des pattes se posent **par l'avant**, ce qui permet de monter d'abord la plaque, puis le collier par-dessus.

### Plaque adaptatrice (rév. A)

Fichiers : [`plaque_adaptatrice_MP014_collier80.step`](plaque_adaptatrice_MP014_collier80.step), [plan PNG](plan_plaque_adaptatrice.png) / [SVG](plan_plaque_adaptatrice.svg), générateur `sources/plaque_adaptatrice.py` (OCP + matplotlib).

![plan](plan_plaque_adaptatrice.png)

- Alu 6061 ou 5083, **164,4 × 140 × 12 mm**, même contour que MP-014.
- **8 trous Ø 6,6 fraisés 90° (Ø 12,6)** au même endroit que les taraudages de MP-014 → vis **M6 × 20 DIN 7991** (Torx/6 pans creux) + Loctite 243. Avec 12 mm de plaque, la vis prend les 8 mm de MP-014 et sa pointe arrive au ras de la face arrière : **vérifier qu'elle ne dépasse pas** (les patins sont à 2,6 mm).
- **2 poches arrière 28 × 1,2 mm** sur toute la hauteur, en face des 2 bandes en relief de MP-014 : la plaque appuie à plat sous les vis au lieu de basculer sur les bandes.
- **4 × M6 traversants** pour les pattes du collier, à ±64,5 mm (milieu des pattes de 19 mm). **L'entraxe vertical (50 mm dans le fichier) est une hypothèse** : la fiche G-Penny ne cote pas les trous des pattes. Le plus sûr : acheter le collier d'abord, puis pointer ces 4 trous au travers des pattes (ou corriger `ROWS_COLLIER` dans le script et régénérer). Vis M6 ISO 4762, longueur ≤ semelle + 12 (avec 13 mm : M6 × 25 maximum) pour ne pas toucher MP-014.
- Collier placé **en bas** de la plaque (8 à 87 mm du bas) : la broche est tenue près de son nez, c'est plus rigide.
- Fabrication : plaque découpée à 165 × 140 (Motedis ou alu au détail, ≈ 15–25 CHF) puis perçage/taraudage à la perceuse à colonne (gabarit : MP-014 elle-même), **ou** JLCCNC avec le STEP (≈ 30–60 USD + port s'il est envoyé seul ; à ajouter à une prochaine commande).

Ordre de montage : plaque sur MP-014 (8 vis fraisées, en croix) → collier sur la plaque (4 vis) → broche dans le collier, nez vers le bas, serrage de la vis de pincement → contrôle de la perpendicularité (comparateur en rotation sur le martyr).

## 3. Collisions et courses

| Point | Constat | À faire |
|---|---|---|
| Course X | Collier 148 mm < MP-014 164 mm, broche Ø 80 : rien ne dépasse de la largeur de MP-014 | Rien |
| Position Y de la fraise | Axe à **12 + 64 = 76 mm** de la face de MP-014. Une broche carrée 80 × 80 vissée par le flanc a son axe vers 45–50 mm (estimé, le modèle d'origine n'est pas dans le dépôt). La fraise avance donc de **≈ 25–30 mm** | Placer le martyr et régler les limites logicielles Y en conséquence ; vérifier le dégagement à l'avant avec le capot |
| Porte-à-faux sur les patins Z | Bras de levier ≈ 84 mm au lieu de ≈ 55 mm (+50 %), masse semblable (broche à eau ≈ 5 kg + collier ≈ 1 kg + plaque 0,7 kg ; carrée à air ≈ 6 kg) | Acceptable pour 4 patins MGN15 ; serrage et Loctite soignés |
| Hauteur de la fraise | Réglable en faisant glisser la broche dans le collier (avantage du rond) | Régler pour qu'en Z haut la fraise passe au-dessus de l'étau + pièce, et qu'en Z bas elle atteigne le martyr |
| Haut de la broche | Corps 80 × 230 mm ; le connecteur et les 2 raccords d'eau sont en haut et peuvent dépasser au-dessus de MP-014 en Z haut. Ils sont **devant** MP-014, le moteur Z est derrière | Laisser une boucle de tuyau/câble pour les 100 mm de Z, vérifier sous le capot |

## 4. Broche, collier et kits (prix vus le 12 déc 2026)

Prix AliExpress lus sur la page de recherche depuis la Suisse (CHF, TVA CH comprise) : c'est souvent le prix de la **variante la moins chère**, et **les frais de port n'y figurent pas** (les pages des articles demandaient un captcha, je ne l'ai pas contourné). Pour mémoire, les kits broche + VFD depuis la Chine coûtaient **130 à 190 CHF de port** le 6 déc (`achats/notes_broche.md`).

| Offre | Contenu | Prix affiché | Remarques |
|---|---|---|---|
| [AliExpress G-Penny kit 32985816072](https://de.aliexpress.com/item/32985816072.html) | Broche 2,2 kW ER20 Ø80 à eau + VFD 2,2 kW + collier 80 + pompe | **220.70 CHF** + port | 4,9★ (11 avis), 115 vendus. Probablement l'annonce de la capture de jéjé (collier 148 × 96, pompe 75 W). **Vérifier la marque du VFD** : Huanyang (HY02D223B) pour le RS485 FluidNC ; sinon 0–10 V |
| [AliExpress kit 1005008106526269](https://de.aliexpress.com/item/1005008106526269.html) | Broche 2,2 kW à eau + VFD + pompe + collier 80 | **157.54 CHF** + port | 4,6★ (25 avis), 107 vendus |
| [AliExpress G-Penny broche seule 32803123786](https://de.aliexpress.com/item/32803123786.html) | Broche 80 × 230, 4 roulements céramique | 116.59 CHF + port | 5★ (13 avis). + VFD HY ≈ 79 CHF ([1005004449456860](https://de.aliexpress.com/item/1005004449456860.html)) + collier ≈ 10–25 CHF |
| eBay.de (vendeurs chinois) | Broche à eau seule | 256–263 EUR + 49–84 EUR de port | Plus cher, sans VFD : écarté |
| [Sorotec ZSP.HFSH80](https://www.sorotec.de/shop/Spindel-holder-80mm-4510.html) | Collier seul, alu à ailettes, semelle 140 × 102,5 | 89 EUR + port DE→CH | Collier « premium » ([plan](https://www.upload.sorotec.de/doku/manuals/ZSP.HFSH80.1IS.AL_Zeichnung.pdf)) : 4 trous de passage par l'avant à 125 × 75. Se monte sur la même plaque en changeant les 4 taraudages. Le modèle « Basic » (36.90 EUR, 36 mm de haut, vis par l'arrière) est déconseillé ici |

**Avant d'acheter** : mettre le kit au panier pour voir le port vers la Suisse, et demander au vendeur la marque/référence du VFD et la cote des trous des pattes du collier.

## 5. Circuit d'eau

Principe : seau → pompe → broche (entrée en bas, sortie en haut) → détecteur de débit → (radiateur en option) → retour au seau.

| Élément | Choix | Prix estimé |
|---|---|---|
| Pompe | **230 V 75 W immergée fournie dans le kit** (3200 L/h max, 3,2 m de colonne, sortie 6 mm, tuyau 8 mm) | 0 (sinon ≈ 15–20 CHF) |
| Réservoir | Seau de 20 L avec couvercle (Jumbo/Hornbach). 20 L absorbent ≈ 300 W pendant 1–2 h avec quelques degrés de hausse | ≈ 10 CHF |
| Tuyaux | Kit = 5 m. Il en faut ≈ 2 × 5 m (aller + retour par les chaînes porte-câbles). PU 8 × 6 mm, 10 m en plus | ≈ 10–15 CHF |
| Raccords | Raccords rapides 8 mm G1/4 (détecteur de débit, radiateur) | ≈ 5–10 CHF |
| Détecteur de débit | Contact reed NO, laiton, G1/4, ferme dès 1,5–3 L/min ([AliExpress 1005010343607018](https://de.aliexpress.com/item/1005010343607018.html), 8.37 CHF) | ≈ 8–10 CHF |
| Liquide | Eau + antigel/anti-algues : **glycol à 30 % si l'atelier peut geler** (une broche gelée se fissure) | ≈ 10–40 CHF |
| Radiateur (option) | Radiateur alu 240 mm G1/4 (≈ 9 CHF) + 2 ventilateurs 120 mm 24 V (≈ 10–12 CHF) : seulement pour de longues séances à pleine puissance | ≈ 20 CHF |
| Électrique | Borne à fusible DIN 5 × 20 + fusible 1 A T, presse-étoupe M16 de réserve, câble 2 × 0,25 vers le détecteur | ≈ 8 CHF |

**Total circuit ≈ 60–100 CHF** (+20 CHF avec le radiateur).

Le CW-3000 (refroidisseur tout-en-un, ≈ 100–110 CHF sur AliExpress) est une alternative plus propre mais plus chère ; il ne refroidit pas sous la température ambiante non plus.

## 6. Branchement dans l'armoire (proposition, schéma non modifié)

1. **Pompe sur K1** : la pompe se branche en 230 V **après K1**, en parallèle du variateur, par une **borne à fusible 1 A** sur X1 (L2/N2/PE). Elle démarre à l'appui sur Marche et s'arrête avec Arrêt ou l'AU. Pas besoin d'un relais de plus : **K1 est déjà ce relais**, et l'eau circule avant le démarrage de la broche et pendant son ralentissement. 75 W ne changent rien au C10. Câble de la pompe par un presse-étoupe M16 de réserve.
   - Variante non retenue : relais séparé commandé par la sortie « marche » du variateur ou par M3 ; plus de câblage, et pas d'eau avant le démarrage.
2. **Détecteur de débit en série avec S3-2** sur l'entrée « porte » de la PiBot (IN9) : pas de débit = contact ouvert = FluidNC passe en « Door » (avance en pause, broche arrêtée), exactement comme S3 sur OUTIL. Aucune entrée en plus, aucun changement de config. Le détecteur se place sur le **retour** (il détecte aussi un tuyau pincé dans la chaîne), près du seau ; 2 fils jusqu'à l'armoire.
   - Ne **pas** le mettre en dur dans le fil FOR : la broche s'arrêterait pendant que les axes continuent → fraise cassée.
3. **Ventilateurs du radiateur** (option) : sur le 24 V (G2), 2 × 0,1–0,2 A, la HDR-60-24 suffit.
4. Seau et pompe **au sol, loin de l'armoire**, avec une boucle d'égouttage sur les tuyaux. Câble broche 4G1 blindé inchangé (la broche à eau a le même connecteur 4 broches).

## 7. Comparaison avec la broche carrée à air

| | Carrée à air (prévue) | Ronde à eau (proposée) |
|---|---|---|
| Prix livré CH | **≈ 257–305 CHF** (offre A eBay.de, kit + VFD HY) | **≈ 270–570 CHF**, probablement **≈ 320–380 CHF** (kit 158–221 + port + plaque 20–60 + eau 60–100) |
| Montage MP-014 | Direct, 8 × M6 × 25 (si l'entraxe est bien 95 mm) | Plaque intermédiaire 12 mm + collier |
| Bruit | Ventilateur bruyant à haut régime | **Nettement plus silencieuse** |
| Copeaux / poussière | Le ventilateur souffle sur la pièce | Pas de soufflage |
| Bas régime (alu) | Refroidit mal sous ≈ 8 000 tr/min | Bien refroidie à tout régime |
| Réglage en hauteur | Fixe | Réglable dans le collier |
| Entretien / risques | Aucun | Tuyaux, fuite possible, gel, liquide à changer |
| Porte-à-faux | ≈ 55 mm | ≈ 84 mm |

**Avis** : la broche à eau est le meilleur choix pour un usage alu/bois en atelier (bruit, bas régime), pour un surcoût probable de 50 à 150 CHF et un peu de bricolage. La broche carrée reste plus simple et ne demande aucune pièce en plus.

## Ce qui changerait si c'est validé (non fait)

- Liste v2 : remplacer la ligne « Kit broche carrée 2,2 kW air » par le kit à eau + plaque + circuit d'eau ; ajouter borne à fusible 1 A et détecteur de débit.
- Schéma / QET : pompe sur X1 après K1 avec F2 1 A ; détecteur de débit en série avec S3-2 vers IN9.
- Guide de montage : étape plaque adaptatrice + remplissage et purge du circuit d'eau.
