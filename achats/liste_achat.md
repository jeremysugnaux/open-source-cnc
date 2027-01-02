# Liste d'achat CNC (export du 6 déc. 2026)

Export de la page interactive `liste_achat.html`. Prix indicatifs relevés en déc. 2026. « variante » = alternative non retenue.

## Commandes JLC (mécanique)

| Article | Où | Qté | Prix | Statut | Notes |
|---|---|---|---|---|---|
| JLCMC : 56 lignes | [jlcmc.com](https://jlcmc.com) | 1 cmd | 994.43 USD | commandé | Profilés, vis à billes, rails, paliers, chaîne 20 séries, visserie avec marge, 4 moteurs iCL57-23, accouplements, capteurs IWF12-04NO-L22 ×6 + supports L-M12 ×6, extras M5×8 ×48 et M6×10 ×6. 626.26 + port UPS 428.17 − bon 60. |
| JLCCNC : 18 références de plaques alu (22 pièces) | [jlccnc.com](https://jlccnc.com) | 1 cmd | 755.25 USD | commandé | Alu 6061, Threads=Yes sur MP010/011/012/014. Port compris (95.65 USD). |
| TVA 8,1 % + dédouanement UPS | UPS à la livraison |  | calculé | à acheter | À payer au livreur (commandes CPT). TVA calculée sur 1’749.68 USD, + ≈ 30 CHF de frais UPS. |

## Électronique de commande

| Article | Où | Qté | Prix | Statut | Notes |
|---|---|---|---|---|---|
| Contrôleur PiBot V5.88 Ultra + antenne + boîtier | [pibot.com](https://www.pibot.com) | 1 | 172 USD | à acheter | ESP32-S3, 6+1 axes, 10 entrées isolées, 0–10 V et RS485 pour le VFD. Coche le kit de câbles JST XH (+1.99 USD). Montant donné par toi. |
| TVA + frais sur la PiBot | Douane CH |  | calculé | à acheter | Si non payés à l’achat. |
| Alim moteurs Mean Well XDR-240E-36, rail DIN (36 V, 6,66 A, 240 W) | [Conrad.ch](https://www.conrad.ch/de/p/mean-well-xdr-240e-36-hutschienen-netzteil-din-rail-verbrauch-standby-1-2-w-36-v-6-66-a-240-w-inhalt-1-st-3431212.html) | 1 | 53.95 CHF | à acheter | Se clipse sur le rail, dans la même commande que les câbles Conrad. 240 W suffisent en usage normal (les moteurs ne tirent pas tous leur courant max en même temps). |
| Variante : Mean Well RSP-320-36 (36 V, 8,9 A, 320 W, boîtier) | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/RSP-320-36?SEARCH=RSP-320-36) | 1 | 47.34 CHF | variante | Le moins cher avec de la marge, PFC, mais pas en rail DIN. |
| Variante : Mean Well XDR-480E-36, rail DIN (36 V, 13,3 A) | [Conrad.ch](https://www.conrad.ch/de/p/mean-well-xdr-480e-36-hutschienen-netzteil-din-rail-36-v-13-3-a-478-8-w-inhalt-1-st-3431216.html) | 1 | 113.95 CHF | variante | Si tu veux le maximum de marge en DIN. |
| Variante : Mean Well UHP-350-36 (36 V, 9,7 A, 350 W) | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/UHP-350-36?SEARCH=UHP-350-36) | 1 | 75.39 CHF | variante | Les iCL57 acceptent 20–50 V. En stock. |
| Variante : Mean Well UHP-350-36 chez Digitec | [Digitec](https://www.digitec.ch/en/s1/product/meanwell-mean-well-uhp-350-36-90-264-v-350-w-36-v-rohs-62-mm-220-mm-power-inverters-59373474) | 1 | 95.95 CHF | variante | Même alim, 20 CHF plus chère. |
| Variante : Mean Well LRS-350-36 | [Audiophonics](https://www.audiophonics.fr/fr/alimentations-smps/mean-well-lrs-350-36-module-d-alimentation-a-decoupage-smps-36v-97a-350w-p-12169.html) | 1 | 45 CHF | variante | Ni chez Reichelt ni chez Conrad. Boîtier ajouré, pas en DIN. |
| Alim 24 V Mean Well HDR-60-24, rail DIN, 60 W | [Conrad.ch](https://www.conrad.ch/de/p/1894079.html) | 1 | 20.95 CHF | à acheter | Le modèle exact prévu. PiBot, bobine K1, capteurs, ventilo. Conrad n° 1894079. |
| Variante : alim 24 V Mean Well HDR-60-24, rail DIN, 60 W | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/HDR-60-24?SEARCH=HDR-60-24) | 1 | 21.1 CHF | variante | Le modèle exact prévu. PiBot, bobine K1, capteurs, ventilo. Pas de Mean Well AliExpress (contrefaçons). |
| Variante : alim 24 V Mean Well rail DIN 60 W chez Galaxus | [Galaxus](https://www.galaxus.ch/fr/s4/product/meanwell-din-schienennetzgeraet-60-w-24-v-convertisseur-de-tension-55028005) | 1 | 25.35 CHF | variante | Probablement MDR-60-24. |
| Pendant PiBot V4 (RJ12) | [pibot.com](https://www.pibot.com) | 1 | 79.99 USD | option | Volant compatible FluidNC. ≈ 70 USD sur AliExpress. Brochage RJ12 à vérifier. |
| Option : FluidDial (M5Dial ou CYD) ou ESP32 maison | à choisir | 1 | à chiffrer | option | Alternative au pendant, envoie des $J par UART/RJ12. |

## Broche

| Article | Où | Qté | Prix | Statut | Notes |
|---|---|---|---|---|---|
| Kit broche carrée 2,2 kW air + VFD Huanyang + pinces ER20 | [AliExpress (recherche)](https://www.aliexpress.com/w/wholesale-2.2kw-air-cooled-square-spindle-flange.html) | 1 | 265 CHF | à acheter | Vérifie la bride : 8 × M6, 2 rangées à 95 mm, pas 35 mm (plaque MP-014). Fourchette 230–300 CHF. |
| Câble broche Lapp ÖLFLEX CHAIN 809 CY 4G1 blindé, au mètre | [Conrad.ch](https://www.conrad.ch/de/search.html?search=CY%204%20G%201%20mm%C2%B2%20Meterware) | 4 m | 18.4 CHF | à acheter | Spécial chaîne porte-câbles, blindé. 4 m × 4.60 CHF (Conrad n° 609489, + port Conrad). 4G1 suffit pour 2,2 kW (≈ 9 A) ; existe aussi en 4G1,5 à 5.00 CHF/m (n° 609630). |
| Variante : Lapp ÖLFLEX CLASSIC 110 CY 4G1 blindé, 10 m | [Galaxus](https://www.galaxus.ch/fr/s4/product/lapp-10-metres-1135204-oelflex-classic-110-cy-cable-de-commande-blinde-4x1-mm-avec-protection-vert-j-53874903) | 1 | 61.15 CHF | variante | Pas prévu pour la chaîne, et 6 m de trop. |
| Presse-étoupe M20 laiton nickelé (CEM) | [AliExpress](https://de.aliexpress.com/item/1005012866401898.html) | 1 | 9 CHF | option | Pas obligatoire si le blindage est relié au PE du VFD. |

## Armoire électrique

| Article | Où | Qté | Prix | Statut | Notes |
|---|---|---|---|---|---|
| Rittal AX 1057.000, 500 × 700 × 250 (recommandée) | [Galaxus](https://www.galaxus.ch/fr/s4/product/rittal-armoire-electrique-compacte-ax-1-porte-500x700x250-1057000-armoire-de-commande-14543928) | 1 | 163 CHF | à acheter | Plaque de montage ≈ 450 × 675, plaque passe-câbles amovible, IP66. De l’air pour le VFD. Stock à vérifier. Reichelt : 169.89. |
| Variante : Rittal AX 1050.000, 500 × 500 × 210 | [Galaxus](https://www.galaxus.ch/fr/s4/product/rittal-armoire-de-commande-compacte-ax-1-porte-500x500x210mm-105000000-armoire-de-commande-14526668) | 1 | 109 CHF | variante | Pas de boutons de porte devant le VFD en 210 mm. |
| Variante : Rittal AX 500 × 500 × 300 | [Galaxus](https://www.galaxus.ch/fr/s4/product/rittal-armoire-de-commande-compacte-ax-1-porte-500x500x300mm-armoire-de-commande-14555955) | 1 | 155 CHF | variante |  |
| Variante : Tibox 500 × 400 × 250 acier | [Galaxus](https://www.galaxus.ch/fr/s4/product/tibox-coffret-metallique-500x400x250-mm-ip66-armoire-de-commande-37770105) | 1 | 38.5 CHF | variante | Plaque de montage non confirmée (+ 22.45 CHF pour une plaque Rittal). |
| Arrêt d’urgence Schneider XALK178F en boîtier, 2 NF | [Conrad.ch](https://www.conrad.ch/de/p/schneider-electric-xalk178f-not-aus-schalter-im-gehaeuse-120-v-ac-6-a-2-oeffner-ip66-nach-en-60529-ip67-ip69-ip69k-1-1668056.html) | 1 | 41.95 CHF | à acheter | Bouton champignon compris. Un NF coupe K1, l’autre prévient la PiBot. Conrad n° 1668056 (25.21 chez Reichelt). |
| Variante : arrêt d’urgence Schneider XALK178F en boîtier, 2 NF | [Reichelt](https://www.reichelt.com/ch/de/shop/produkt/aufbaugehaeuse_not-halt_not-aus_2_effner_fuer_22_mm-221638) | 1 | 25.21 CHF | variante | Le modèle de ton lien, bouton champignon compris. Un NF coupe K1, l’autre prévient la PiBot. Le même coûte 41.95 chez Conrad. |
| Bouton Marche Schneider XB5AA31, vert, 1 NO, Ø 22 mm | [Conrad.ch](https://www.conrad.ch/de/p/449790.html) | 1 | 11.95 CHF | à acheter | Conrad n° 449790. |
| Bouton Arrêt Schneider XB5AA42, rouge, 1 NF, Ø 22 mm | [Conrad.ch](https://www.conrad.ch/de/p/schneider-electric-xb5aa42-harmony-xb5aa42-drucktaster-betaetiger-flach-1-taste-rot-druckentriegelung-1-st-piece-449877.html) | 1 | 10.95 CHF | à acheter | Sur le flanc de l’armoire, à côté de Marche. Câblé en série avec l’AU : coupe le VFD et les moteurs pour changer d’outil, la PiBot reste allumée et garde sa position. Conrad n° 449877. |
| Variante : bouton Marche Schneider XB5AA31, vert, 1 NO, Ø 22 mm | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/XB5AA31?SEARCH=XB5AA31) | 1 | 10.64 CHF | variante | 10.64 chez Reichelt. |
| Contacteur K1 Finder 22.32.0.024.4320 (2 NO 25 A, bobine 24 V) | [Conrad.ch](https://www.conrad.ch/de/p/1217470.html) | 1 | 24.95 CHF | à acheter | Coupe le VFD et l’alim 36 V. Pas de contact auxiliaire : l’auto-maintien passe par le relais ci-dessous. Conrad n° 1217470. |
| Relais d’auto-maintien Finder 38.51.0.024.0060 (24 V) | [Conrad.ch](https://www.conrad.ch/de/p/503116.html) | 1 | 17.95 CHF | à acheter | En parallèle de la bobine K1, son contact NO shunte le bouton Marche. Conrad n° 503116. |
| Variante : Contacteur K1 Finder 22.32 (2 NO 25 A, bobine 24 V) | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/FIN%2022.32.0%2024V4?SEARCH=FIN%2022.32.0%2024V4) | 1 | 18.2 CHF | variante | Coupe le VFD et l’alim 36 V. Il n’a pas de contact auxiliaire : l’auto-maintien passe par le relais ci-dessous. |
| Variante : Relais d’auto-maintien Finder 38.51 (24 V) | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/FIN%2038.51.0%2024V2?SEARCH=FIN%2038.51.0%2024V2) | 1 | 12.23 CHF | variante | Câblé en parallèle de la bobine K1, son contact NO shunte le bouton Marche. |
| Variante : Port Reichelt (DPD, sans frais de douane) | Reichelt | 1 | 9.5 CHF | variante | EUR 10.30, pas de frais de dédouanement pour la Suisse. |
| Disjoncteur C10 1P+N (F1) | Jumbo / Hornbach | 1 | 15 CHF | à acheter | Reichelt n’a que des C10 unipolaires (ABB S201-C10, 12.52) ou des FI/LS à 55 CHF et plus. |
| Interrupteur principal TRU COMPONENTS TC-LW26-20 (Q0), rouge/jaune, 20 A, 4 pôles | [Conrad.ch](https://www.conrad.ch/de/p/tru-components-tc-lw26-20-20gs-04-2-nockenschalter-20-a-690-v-1-x-90-gelb-rot-1-st-3758672.html) | 1 | 9.05 CHF | à acheter | OFF/ON, 1 × 90°. Se monte sur le flanc de l’armoire : on allume et coupe tout sans ouvrir la porte. On utilise 2 pôles (L et N). 20 A suffisent derrière le C10. Pas cadenassable. Conrad n° 3758672. |
| Variante : interrupteur Kraus & Naimer KG32B (Q0), rouge/jaune, cadenassable | [Conrad.ch](https://www.conrad.ch/de/p/kraus-naimer-kg32b-t203-01-e-lasttrennschalter-absperrbar-32-a-1-x-90-rot-gelb-1-st-piece-703952.html) | 1 | 39.95 CHF | variante | Marque haut de gamme, 32 A, 3 pôles (on en utilise 2 : L et N). Se monte sur le flanc de l’armoire : on allume et coupe tout sans ouvrir la porte, et on peut le cadenasser pendant l’entretien. Conrad n° 703952. |
| Variante : interrupteur ABB E463/3KB (Q0), rail DIN | [Conrad.ch](https://www.conrad.ch/de/p/2319714.html) | 1 | 16.95 CHF | variante | 3 NO, 63 A : on n’utilise que 2 pôles (L et N). Sur rail DIN dans l’armoire : il faut ouvrir la porte pour allumer. Conrad n° 2319714. |
| Variante : interrupteur principal ABB E463 3-KB (Q0), rail DIN | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/E463%203-KB?SEARCH=E463%203-KB) | 1 | 16.92 CHF | variante | 3 NO, 63 A : on n’utilise que 2 pôles (L et N). |
| Câble secteur Lapp ÖLFLEX CLASSIC 110 BLACK 3G1,5, au mètre | [Conrad.ch](https://www.conrad.ch/de/p/lapp-oelflex-classic-black-110-steuerleitung-3-g-1-5-mm-schwarz-1120307-1-meterware-602525.html) | 3 m | 7.2 CHF | à acheter | 2.40 CHF/m (Conrad n° 602525). Fiche T12 à prendre en quincaillerie (pas trouvée chez Conrad). |
| Ventilateur à filtre Elmeko LV 80, 24 V DC, 80 × 80 mm | [Conrad.ch](https://www.conrad.ch/de/p/elmeko-lv-80-24v-dc-filterluefter-24-v-dc-2-6-w-b-x-h-x-t-80-x-80-x-44-5-mm-piece-1-st-2267197.html) | 1 | 41.95 CHF | à acheter | Le VFD chauffe. Branché sur la réserve de X3. Monté en bas du flanc droit, il souffle l’air frais dans l’armoire. Conrad n° 2267197. |
| Grille de sortie avec filtre Elmeko GV 80, 80 × 80 mm | [Conrad.ch](https://www.conrad.ch/de/p/elmeko-gv-80-austrittsfilter-b-x-h-x-t-80-x-80-x-16-mm-piece-1-st-2267215.html) | 1 | 16.95 CHF | à acheter | La sortie d’air assortie au ventilateur LV 80 : même découpe carrée de 68 × 68 mm, filtre G2 fourni, IP54. En haut du flanc gauche, à l’opposé du ventilateur. Conrad n° 2267215. |

## Borniers, presse-étoupes, goulottes

| Article | Où | Qté | Prix | Statut | Notes |
|---|---|---|---|---|---|
| Variante : vrais borniers Phoenix PT 2,5 chez Reichelt | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/PT%202%2C5?SEARCH=PT%202%2C5) | 1 lot | 60.56 CHF | variante | 17 gris à 0.73, 17 bleus à 0.76, 9 PE (PT 2,5/1P-PE) à 2.22, 3 couvercles D-PT à 0.73, 4 ponts FBS 10-5 à 2.05, 6 butées CLIPFIX à 0.81. Plus cher qu’AliExpress mais d’origine, dans le même colis que le reste. |
| Borniers PT2.5 gris, sachet de 10 | [AliExpress](https://de.aliexpress.com/item/1005009111968715.html) | 2 | 7.04 CHF | à acheter | Même annonce pour tous les borniers : même pas, mêmes ponts. Variante « PT2.5-gray ». |
| Borniers PT2.5 bleus, sachet de 10 | [AliExpress](https://de.aliexpress.com/item/1005009111968715.html) | 2 | 7.96 CHF | à acheter | Variante « PT2.5-blue ». |
| Borniers PT2.5-PE vert-jaune, sachet de 10 | [AliExpress](https://de.aliexpress.com/item/1005009111968715.html) | 1 | 7.1 CHF | à acheter | Variante « PT2.5-PE ». |
| Couvercles d’extrémité PT2.5, sachet de 10 | [AliExpress](https://de.aliexpress.com/item/1005009111968715.html) | 1 | 2.47 CHF | à acheter | Variante « End Cover ». |
| Ponts FBS10-5 (à couper), sachet de 10 | [AliExpress](https://de.aliexpress.com/item/1005009111968715.html) | 1 | 6.39 CHF | à acheter | Variante « FBS10-5 ». |
| Butées E/UK, sachet de 10 | [AliExpress](https://de.aliexpress.com/item/1005007374030805.html) | 1 | 3.3 CHF | à acheter |  |
| Presse-étoupes TRU M16 polyamide noir | [Conrad.ch](https://www.conrad.ch/de/p/1593300.html) | 14 | 9.1 CHF | à acheter | 14 pour moteurs et capteurs. Vérifie si le contre-écrou est fourni (sinon taraude la plaque passe-câbles). Conrad n° 1593300. |
| Presse-étoupes TRU M20 polyamide noir | [Conrad.ch](https://www.conrad.ch/de/p/1593301.html) | 2 | 1.1 CHF | à acheter | Broche + secteur. Conrad n° 1593301. |
| Variante : presse-étoupes nylon IP68 M16 (4–8 mm), sachet de 10 | [AliExpress](https://de.aliexpress.com/item/1005002851523297.html) | 2 | 3.78 CHF | variante | 14 utilisés. |
| Variante : presse-étoupes nylon IP68 M20 (6–12 mm), sachet de 10 | [AliExpress](https://de.aliexpress.com/item/1005002851523297.html) | 1 | 2.7 CHF | variante | Broche + secteur. |
| Variante : presse-étoupes Agro Syntec chez Reichelt | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/Kabelverschraubung%20Syntec?SEARCH=Kabelverschraubung%20Syntec) | 16 | 18.56 CHF | variante | 14 × M16 (5–10 mm) à 0.68 et 2 × M20 (7–13 mm) à 0.91, + contre-écrous Lapp 0.43 / 0.60. |
| Pince à sertir auto-réglable + 1200 embouts | [AliExpress](https://de.aliexpress.com/item/1005009515219923.html) | 1 | 16.15 CHF | à acheter |  |
| Variante : pince Electraline + 1200 embouts | [Galaxus](https://www.galaxus.ch/fr/s4/product/electraline-crimpzange-set-inkl-1200-aderendhuelsen-234-mm-pinces-74014269) | 1 | 28.9 CHF | variante |  |
| Goulotte de câblage à fentes Sygonix 25 × 40 mm, gris, 5 × 2 m | [Conrad.ch](https://www.conrad.ch/de/p/sygonix-sy-6801160-verdrahtungskanal-l-x-b-x-h-2000-x-25-x-40-mm-5-st-grau-3400580.html) | 1 lot | 10.9 CHF | à acheter | ≈ 3 m utiles : une goulotte au-dessus et au-dessous de chaque rail, plus les 2 côtés. Une goulotte à part pour le 230 V. Coupe à la scie à métaux, fixe avec des rivets ou des vis M4. Conrad n° 3400580. |
| Variante : rail DIN Phoenix NS 35 × 7,5, 955 mm | [Reichelt](https://www.reichelt.com/ch/de/shop/suche/NS%2035X7%2C5%20955?SEARCH=NS%2035X7%2C5%20955) | 1 | 5 CHF | variante | Assez pour les 2 rails de la plaque de montage (≈ 450 mm chacun). |
| Rail DIN Delock 35 × 7,5 acier, 1 m | [Galaxus](https://www.galaxus.ch/fr/s1/product/delock-profile-chapeau-35-x-75-mm-100cm-en-acier-avec-trous-pour-fentes-armoire-serveur-accessoires-12720155) | 1 | 6.6 CHF | à acheter | Dans la même commande Galaxus que l’armoire Rittal. Assez pour les 2 rails (≈ 450 mm chacun). |

## Câbles

| Article | Où | Qté | Prix | Statut | Notes |
|---|---|---|---|---|---|
| Lapp UNITRONIC LiYCY 4 × 0,25 blindé, 50 m | [Galaxus](https://www.galaxus.ch/fr/s4/product/lapp-unitronic-liycy-cable-de-donnees-50-m-cable-electrique-10389651) | 1 | 54.95 CHF | à acheter | Signaux des 4 moteurs + 6 capteurs (≈ 33 m). |
| Variante : Lapp ÖLFLEX CLASSIC FD 810 2 × 1, spécial chaîne, 10 m | [Galaxus](https://www.galaxus.ch/fr/s4/product/lapp-10-meter-0026130-oelflex-classic-fd-810-steuerleitung-2x1-mm-grau-ohne-schutzleiter-i-hochflexi-53880404) | 2 | 82.7 CHF | variante | Alim 36 V des 4 moteurs (≈ 11–14 m). Marque reconnue, ≈ 28 CHF de plus. |
| Variante : câble moteurs TRVVPS 2 × 1,0 blindé haute flexibilité (chaîne), 5 m | [AliExpress](https://de.aliexpress.com/item/1005004178571358.html) | 3 | 54.6 CHF | variante | Alim 36 V des 4 moteurs. Tronçons : Y1+Y2, X, Z. Option « 17 AWG 1.0mm2, 2 Cores 5M ». |
| Câble moteurs Lapp ÖLFLEX FD CLASSIC 810 2 × 1, spécial chaîne, au mètre | [Conrad.ch](https://www.conrad.ch/de/p/lapp-26130-1-schleppkettenleitung-oelflex-fd-classic-810-2-x-1-mm-grau-meterware-600775.html) | 15 m | 21.75 CHF | à acheter | Alim 36 V des 4 moteurs, même câble que le Galaxus mais au mètre. 15 m × 1.45 CHF (Conrad n° 600775). |
| Variante : Lapp H07V-K 1,5 mm² brun, 100 m | [Galaxus](https://www.galaxus.ch/fr/s4/product/lapp-toron-h07v-k-1-x-150-mm-brau-100-m-cable-electrique-8413477) | 1 | 40.95 CHF | variante | Fil souple certifié, mais 100 m alors qu’il en faut quelques mètres. |
| Variante : Lapp H07V-K 1,5 mm² bleu clair, 100 m | [Galaxus](https://www.galaxus.ch/fr/s4/product/lapp-toron-h07v-k-1-x-150-mm-leger-100-m-cable-electrique-8415432) | 1 | 34.95 CHF | variante |  |
| Variante : Lapp 1,5 mm² vert/jaune (PE), 100 m | [Galaxus](https://www.galaxus.ch/fr/s4/product/lapp-toron-150-mm-vertjaune-toron-de-cuivre-nu-fils-fins-pvc-100-m-cable-electrique-34368693) | 1 | 39.5 CHF | variante |  |
| Variante : fil 230 V Steffen « Fil en T » 1,5 mm², anneaux 20 m (brun, bleu, vert/jaune) | [Galaxus](https://www.galaxus.ch/fr/s4/product/steffen-fil-en-t-15mm-brun-anneau-20m-20-m-cable-electrique-20448124) | 3 | 45 CHF | variante | Fil rigide : OK en armoire fixe, pas pour ce qui bouge. Liens : brun, bleu et vert/jaune. |
| Fil 230 V HELU H07V-K 1,5 mm² au mètre : brun, bleu, vert/jaune | [Conrad.ch](https://www.conrad.ch/de/p/helu-29132-einzelader-h07v-k-1-x-1-50-mm-braun-meterware-1524999.html) | 3 × 5 m | 13 CHF | à acheter | Fil souple certifié, 5 m de chaque : brun 0.90, bleu 0.85, vert/jaune 0.85 CHF/m (Conrad n° 1524999, 1524998, 1524575). Liens : bleu et vert/jaune. |
| Variante : Lapp H05V-K 0,5 mm² jaune (+24 V), 100 m | [Galaxus](https://www.galaxus.ch/fr/s4/product/lapp-toron-h05v-k-1-x-050-mm-jaune-100-m-cable-electrique-8412817) | 1 | 13.45 CHF | variante |  |
| Variante : Lapp H05V-K 0,5 mm² vert (0 V), 100 m | [Galaxus](https://www.galaxus.ch/fr/s4/product/lapp-toron-h05v-k-1-x-050-mm-vert-100-m-cable-electrique-8411010) | 1 | 14.45 CHF | variante |  |
| Fil 24 V HELU H05V-K 0,5 mm² au mètre : rouge (+24 V) et bleu (0 V) | [Conrad.ch](https://www.conrad.ch/de/p/helu-29085-einzelader-h05v-k-1-x-0-50-mm-rot-meterware-1524354.html) | 2 × 10 m | 2.4 CHF | à acheter | 10 m de chaque à 0.12 CHF/m (Conrad n° 1524354 et 1524350). |
| Port Conrad | Conrad.ch | 1 | 9.95 CHF | à acheter | Une seule commande pour tous les câbles Conrad (câble broche compris). |

## Mécanique (hors JLC)

| Article | Où | Qté | Prix | Statut | Notes |
|---|---|---|---|---|---|
| Vis fraisées Torx M5 × 12 (LC-TAU32-M5-L12) | Quincaillerie (Bauhaus, Hornbach, Jumbo) | 16 | 5 CHF | à acheter | 14 fixent les 2 profilés 20×40 sur la plaque arrière du chariot X (MP-018), + 2 de réserve. Une vis fraisée M5×12 DIN 7991 / ISO 10642 (six pans creux) fait le même travail que la Torx. |
| Chaîne porte-câbles BKLL-F37-R75-N28 | [JLCMC (devis)](https://jlcmc.com) | 1 | 15 CHF | à acheter | Sur devis JLCMC, ou équivalent Igus. |

## Plateau martyr

| Article | Où | Qté | Prix | Statut | Notes |
|---|---|---|---|---|---|
| MDF brut 18 mm, 2800 × 2070 (base 615 × 895) | [Hornbach CH](https://www.hornbach.ch/shop/Construction-de-meubles/Panneaux-MDF/S20211/categorie.html) | 1 | 112 CHF | à acheter | Art. 5962314, en magasin. Demande des chutes au comptoir découpe : il te faut 0,55 m². |
| MDF brut 12 mm, 2800 × 2070 (martyr 550 × 650) | [Hornbach CH](https://www.hornbach.ch/de/conf/mdf-roh-2800x2070x12-mm/5962312/) | 1 | 85 CHF | à acheter | Art. 5962312, découpe en ligne, retrait Bienne. 4 à 6 martyrs d’avance. |
| Découpe en magasin (≈ 6 coupes) | Hornbach | 1 | quelques CHF | à acheter | Tarif non affiché. |
| Écrous à frapper M6, fût Ø8 × 15 (Werkstarck), 100 pcs | [Galaxus](https://www.galaxus.ch/en/s4/product/werkstarck-einschlagmuttern-m6-nuts-washers-15867613) | 1 | 16.9 CHF | à acheter | Grille de 42 inserts au pas de 90 × 100 mm, enfoncés par-dessous. |
| Vis CHC M5 × 14 + rondelles (base sur écrous en T) | Surplus JLCMC | 20 | 0 à ≈ 10 | à acheter | Surplus JLCMC, sinon DIN 912 M5 × 16 sur Galaxus. |
| Écrous en T M5 série 20 | [AliExpress (recherche)](https://www.aliexpress.com/w/wholesale-cnc-clamping-kit-m6.html) | 20 | 0 à ≈ 3.55 | à acheter | Réserve JLCMC (TPAE). Secours : lot AliExpress. |
| Vis fraisées nylon PA66 M6 × 30 | [AliExpress](https://de.aliexpress.com/item/1005006710750583.html) | 20 | 3 CHF | à acheter | La fraise peut les couper sans casse. |
| Brides de serrage M6 zamak, lot de 4 | [AliExpress](https://de.aliexpress.com/item/1005013681950057.html) | 1 | 9.99 CHF | à acheter |  |
| Brides latérales « OK » M6 (alu) | [AliExpress](https://de.aliexpress.com/item/1005008487389018.html) | 4 | 17.8 CHF | à acheter | ≈ 4.45 CHF pièce. |
| Tige filetée M6 1 m + 10 écrous à embase + rondelles | Hornbach / Galaxus | 1 | 10 CHF | à acheter |  |

## Outillage

| Article | Où | Qté | Prix | Statut | Notes |
|---|---|---|---|---|---|
| Loctite 243 + 222 | Quincaillerie | 1+1 | 12 CHF | à acheter | Demandé par le manuel. |
| Clés Torx T10 / T25 / T30 | Quincaillerie | 1 jeu | 15 CHF | à acheter |  |
| Tournevis dynamométrique 1–10 N·m | Quincaillerie | 1 | 40 CHF | à acheter |  |
| Graisse lithium NLGI 1–2 (ex. SKF LGMT 2) | Quincaillerie | 1 | 10 CHF | à acheter | Vis à billes et rails. |
| Fraises carbure de départ | AliExpress / Sorotec | 1 lot | 50 CHF | à acheter | 1 dent alu Ø6, 2 dents bois Ø6 et Ø3, fraise en V 60°/90°. |
| Fraise à surfacer Ø25–32 mm | AliExpress / Sorotec | 1 | à chiffrer | à acheter | Pour le martyr, queue selon la pince ER20. |
| Palpeur de longueur d’outil | AliExpress | 1 | 25 CHF | à acheter | Entrée probe de la PiBot, macro FluidNC. |
| Petit étau de fraisage + spray de coupe | AliExpress / Jumbo | 1 | 50 CHF | à acheter |  |
| Comparateur 0,01 mm + base magnétique | AliExpress | 1 | 25 CHF | option | Tramming de la broche avant de surfacer. |
| Équerre de mécanicien | AliExpress / quincaillerie | 1 | 15 CHF | option |  |
| Soufflets de protection | AliExpress |  | 30 CHF | option |  |
| Logiciels : FluidNC, gSender ou CNCjs, Fusion perso ou FreeCAD | Gratuits |  | 0 CHF | à acheter |  |
