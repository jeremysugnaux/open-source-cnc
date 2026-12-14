# Panier Conrad : équivalents moins chers en Suisse

**Mise à jour du 10 décembre 2026** (rév. B) : panier Conrad actuel de jéjé (43 lignes, **746.68 CHF**) comparé à **Galaxus.ch** et **Reichelt.com/ch**. Prix TTC en CHF lus en ligne le 10 déc. Rien n'a été commandé. Le relevé du 7 déc (Galaxus + Distrelec, panier de 42 lignes) est gardé en bas, en annexe.

Comment lire les prix :
- **Reichelt CH** affiche un prix en EUR et son équivalent en CHF avec la TVA suisse 8,1 % : c'est ce prix CHF qui est repris. Pas de douane ni de TVA à l'import en plus (page « Frais de port » Reichelt). Port vers la Suisse : **10.19 EUR (≈ 9.50 CHF) jusqu'à 10 kg** (DPD). Facturé en EUR : prévoir les frais de change de la carte.
- **Galaxus** : port 4.90 CHF sous 50 CHF, gratuit au-delà. Les fiches produit Galaxus ont affiché un captcha le 10 déc : les prix viennent des pages de recherche (titre + prix), à revérifier sur la fiche avant de commander.
- « – » = pas cherché (petit article ou consommable à quelques francs, sans enjeu).

## 1. Recommandation

| Action | Effet sur le total |
|---|---:|
| **XDR-480E-36** (gardée : 4e axe prévu plus tard) : l'acheter chez **Galaxus 95.80** au lieu de Conrad 113.95 | **−18.15** |
| **Disjoncteur C10 1L+N** : [Max Hauri, Galaxus](https://www.galaxus.ch/fr/s4/product/max-hauri-disjoncteur-de-protection-de-ligne-1ln-disjoncteur-47141856) 9.75 au lieu de ABB SN201-C10 33.95. Même fonction (1L+N, courbe C, 10 A, 10 kA), mais **35 mm de large (2 modules)** au lieu de 18 mm : vérifier la place sur le rail. Variante 1 module : Eaton HN-C10 Galaxus 16.50 (−17.45). | **−24.20** |
| Port Galaxus : ces 2 articles vont dans la commande Galaxus déjà prévue (2 rails DIN 13.20 + goulotte 33.80 = 47.00, donc sous 50 CHF). Avec eux la commande dépasse 50 CHF : le port de 4.90 disparaît. | **−4.90** (port évité) |
| **Économie nette** | **≈ −47.25 CHF** |

**Reichelt : pas rentable aujourd'hui.** Les articles moins chers chez Reichelt (DDR-15G-5, ZBE101, XB5AD21, XB5AA31, XB5AA42, Finder 22.32) font gagner 13.60 CHF en tout, soit ≈ 4 CHF net après le port de ≈ 9.50. Ça ne vaut pas une 3e commande. **Ça change si la XDR-480E-36 revient en stock chez Reichelt** (91.18, affichée « prochainement disponible » le 10 déc) : alim + petits articles chez Reichelt = −36.37 − 9.50 de port = **−26.87**, contre −18.15 pour l'alim seule chez Galaxus, soit ≈ 8.70 de mieux.

## 2. Écarts entre le panier et la liste v2 rév. F (à corriger, indépendamment des prix)

1. **Retirer le relais Finder 38.51.0.024.0060** (n° 503116, 17.95) : KA1 a été supprimé en rév. F.
2. **Ajouter le bloc auxiliaire Finder 022.33** (2 NO, n° [504729](https://www.conrad.ch/fr/p/504729.html), 19.95) à clipser sur K1 : auto-maintien (13-14) et retour vers la PiBot (23-24). Il manque au panier. Introuvable chez Galaxus et Reichelt sous cette référence.
3. **Sélecteur S3** : le panier contient la **XB5AD215** (n° 3757295, 17.95), version à **bornes push-in** (fiche Conrad : « push-in »). Le ZBE101 du panier est à **vis**. Pour cette version, Schneider prévoit les blocs push-in ZBE1015 : mieux vaut ne pas mélanger vis et push-in sur le même sélecteur. Le plus simple : remplacer par la **XB5AD21** à vis, n° [449932](https://www.conrad.ch/fr/p/449932.html), 18.95 (celle de la liste). Sinon garder la XB5AD215 et prendre un bloc push-in ZBE1015 à la place du ZBE101.
4. **ZBE101 : 1 pièce suffit.** La XB5AD21 a déjà 1 contact NO : S3-1 (fil FOR du VFD) = contact d'origine, S3-2 (entrée porte PiBot) = le ZBE101. Le panier en a 1 : correct.

Effet des corrections sur le panier Conrad : −17.95 + 19.95 + 1.00 = **+3.00 CHF**.

## 3. Bilan des paniers

| | Avant | Après corrections + recommandation |
|---|---:|---:|
| Conrad | 746.68 | 746.68 + 3.00 − 113.95 (XDR-480) − 33.95 (ABB C10) = **601.78** |
| Galaxus (commande déjà prévue : rails + goulotte) | 47.00 + 4.90 port | 47.00 + 95.80 + 9.75 = **152.55**, port gratuit |
| **Total** | **798.58** | **754.33** (−44.25 CHF, dont +3.00 de corrections) |

## 4. Tableau ligne par ligne (10 déc)

| Qté | Article (n° Conrad) | Conrad | Galaxus | Reichelt CH | Verdict |
|---:|---|---:|---|---|---|
| 1 | Schneider Electric ZBE101 Élément de contact avec élément de (441137) | 5.25 | 5.63 | 3.41 (ZBE101) | Conrad (Reichelt −1.84 seulement avec d'autres articles) |
| 1 | TRU COMPONENTS Thermostat d'armoire TC-NTL42-F01-NO 1 NO (T) (L (3594056) | 5.70 | – | – | Conrad |
| 1 | Schneider Electric XB5AD215 XB5AD215 Sélecteur IP66 (3757295) | 17.95 | 19.45 (XB5AD21) | 17.19 (XB5AD21) | **À corriger** : la XB5AD**215** est à bornes push-in, le ZBE101 est à vis → prendre la XB5AD21 Conrad n° 449932 (18.95) |
| 1 | Schneider Electric PanelSeT S3DB NSYS3D6525P Armoire de commande 500 (2972386) | 135.95 | pas trouvé (autres tailles) | 161.51 | Conrad |
| 1 | Joy-it RB-DIN-Rail Support pour rail DIN Convient pour (kits (1380372) | 4.60 | pas trouvé | pas trouvé | Conrad |
| 1 | Convertisseur CC/CC pour rail (DIN) MEAN WELL DDR-15G-5 5 (2113497) | 25.95 | 24.65 | **17.89** | Reichelt −8.06 (si commande Reichelt) |
| 1 | MEAN WELL XDR-480E-36 Alimentation rail DIN 36 V 13.3 (3431216) | 113.95 | **95.80** | 91.18 (pas en stock, « prochainement ») | **Galaxus −18.15** (Reichelt −22.77 quand il revient en stock) |
| 1 | Bosch Accessories 2607012070 Lame de scie sauteuse Set Metal (3757640) | 13.95 | – | – | Conrad (outillage) |
| 1 | Brüder Mannesmann M54603 Titane HSS Jeu de forets étagés (2138891) | 17.95 | – | – | Conrad (outillage) |
| 1 | TRU COMPONENTS 1565168 Etiquette imprimée Impression A - Z, (1565168) | 5.75 | – | – | Conrad |
| 1 | TRU COMPONENTS 1566879 Etiquette imprimée Impression 1 - 45 (1566879) | 5.75 | – | – | Conrad |
| 1 | ABB 2CSS255101R0104 SN201-C10 Disjoncteur 2 pôles (2321189) | 33.95 | 35.93 (même ABB) ; **Max Hauri 1L+N C10 9.75** | pas de 1P+N C10 simple | **Galaxus Max Hauri −24.20** (2 modules de large) |
| 1 | HELU 905183 Presse-étoupe CEM M20 laiton laiton (1461325) | 6.70 | – | pas trouvé | Conrad |
| 1 | TRU COMPONENTS TC-9206232 Assortiment de gaines thermorétractables noir Taux (2301558) | 6.20 | – | – | Conrad |
| 1 | Embout double d'extrémité de câble TRU COMPONENTS TE15-08BK 1.5 (1571005) | 2.90 | – | – | Conrad |
| 6 | Degson DC2.5-PE-01P-1C-00A(H) Borne pour conducteur de protection borne à (2135350) | 5.70 | – | 2.25 pièce (Phoenix PT 2,5-PE) | Conrad |
| 1 | 100 Rondelles à dents 8,4 MM Toolcraft (815110) | 4.10 | – | – | Conrad |
| 1 | 100 Rondelles à dents 6,4 MM Toolcraft (815144) | 2.60 | – | – | Conrad |
| 20 | TRU COMPONENTS 1583001 Cosse à oeillet Section max.=2.50 mm² (1583001) | 2.60 | – | – | Conrad |
| 1 | TRU COMPONENTS T2010C289 Cosse à oeillet Section max.=2.5 mm² (2380607) | 6.60 | – | – | Conrad |
| 3 | HELU 29146 Conducteur individuel H07V-K 1 G 2.50 mm² (1524361) | 4.05 | – | – | Conrad |
| 16 | Vis à tête fraisée TOOLCRAFT 889799 M5 12 mm (889799) | 1.28 | – | – | Conrad |
| 1 | Pizzato Elettrica E2CF01G2V1 Élément de contact 1 NF (R) (708606) | 4.85 | 14.80 | pas de Pizzato | Conrad |
| 1 | Pizzato Elettrica ES AC31003 Arrêt d'urgence en boîtier 250 (701404) | 26.95 | 27.95 | pas de Pizzato | Conrad |
| 1 | TRU COMPONENTS TC-12888380 Assortiment de cosses à sertir 0.5 (3222095) | 22.95 | – | – | Conrad |
| 1 | Max Hauri 162878 alimentation Cordon électrique noir 3 m (2574083) | 9.95 | – | – | Conrad |
| 15 | LAPP 26130/1 Câble pour chaîne porte-câbles ÖLFLEX® FD CLASSIC (600775) | 21.45 | 10 m à 41.35 (7 déc) | touret 50 m 76.54 | Conrad |
| 2 | TRU COMPONENTS TC-10088384 Connectique pour appareils réfrigérants C14 embase (2522096) | 3.50 | – | – | Conrad |
| 10 | HELU 29130 Conducteur individuel H07V-K 1 G 1.50 mm² (1524575) | 8.50 | – | – | Conrad |
| 10 | HELU 29132 Conducteur individuel H07V-K 1 x 1.50 mm² (1524999) | 8.30 | – | – | Conrad |
| 10 | HELU 29131 Conducteur individuel H07V-K 1 x 1.50 mm² (1524998) | 7.80 | – | – | Conrad |
| 5 | LAPP 1026769/1 Câble pour chaîne porte-câbles ÖLFLEX® CHAIN 809 (609489) | 21.50 | touret 500 m seulement | pas trouvé au mètre | Conrad |
| 1 | BKL Electronic 1502012/10 Fil de câblage H05V-K 1 x (1548822) | 8.40 | – | – | Conrad |
| 1 | BKL Electronic 1502010/10 Fil de câblage H05V-K 1 x (1548742) | 9.70 | – | – | Conrad |
| 15 | N/A TRU COMPONENTS TC-AGR16203 1593300 M16 Polyamide noir (RAL (1593300) | 8.70 | – | – | Conrad |
| 1 | Elmeko GV 80 Filtre d'échappement (l x H x (2267215) | 16.95 | 17.45 | pas d'Elmeko | Conrad |
| 1 | Elmeko LV 80 24V DC Ventilateur à filtre 24 (2267197) | 41.95 | 70.89 | pas d'Elmeko | Conrad |
| 1 | TRU COMPONENTS TC-LW26-20 20GS/04-2 Commutateur à cames 20 A (3758672) | 9.05 | pas trouvé | – | Conrad |
| 1 | Module relais Finder 38.51.0.024.0060 Tension nominale: 24 V/DC, 24 (503116) | 17.95 | 10.80 (dès 2 pièces, 38.51.7) | 12.89 | **À retirer** : KA1 supprimé en rév. F, remplacé par le bloc Finder 022.33 n° 504729 (19.95) |
| 1 | Contacteur Finder 22.32.0.024.4320 22.32.0.024.4320 2 NO (T) 2.2 W (1217470) | 24.95 | 25.45 | 24.79 (stock limité) | Conrad |
| 1 | Schneider Electric XB5AA42 Harmony XB5AA42 Bouton-poussoir actionneur plat 1 (449877) | 10.95 | 11.45 (7 déc) | 10.36 | Conrad (Reichelt −0.59) |
| 1 | Schneider Electric XB5AA31 Harmony XB5AA31 Bouton-poussoir actionneur plat 1 (449790) | 11.95 | 12.45 (7 déc) | 10.76 | Conrad (Reichelt −1.19) |
| 1 | Alimentation rail DIN MEAN WELL HDR-60-24 24 V/DC 2.5 (1894079) | 20.95 | 22.90 | 21.34 | Conrad |
|  | **Total panier** | **746.68** | | | |

Galaxus a aussi un coffret Schneider 700 × 500 × 250 à 139 CHF (port gratuit, 1 pièce en stock, signalé mais pas revérifié le 10 déc). Ce n'est pas le même : il est plus grand que le NSYS3D6525P 600 × 500 choisi (Conrad 135.95), et plus cher. Pas d'intérêt.

---

## Annexe : relevé du 7 décembre 2026 (rév. A)

Relevé du 7 décembre 2026 sur Galaxus.ch et Distrelec.ch (prix TTC en CHF, lus en ligne ce jour). Panier Conrad de départ : 42 lignes, **643.68 CHF**. Rien n'a été commandé.

Toppreise.ch (comparateur) bloque les robots, il n'a pas pu être utilisé. Distrelec affiche ses prix hors TVA : ils sont convertis ici en TTC (× 1,081).

### 1. Ce qui fait vraiment baisser le total

| Article | Prix Conrad | Alternative | Prix alternative | Économie | Compatibilité |
|---|---:|---|---:|---:|---|
| **Doublon d'alimentation 36 V** : XDR-480E-36 (113.95) **et** XDR-240E-36 (53.95) sont tous les deux au panier | 167.90 | Garder une seule alim. La liste v2 a retenu la **XDR-240E-36** → retirer la XDR-480E-36 | 53.95 | **113.95** | 240 W suffit pour 4 × iCL57-23. Garder plutôt la 480 W (et retirer la 240) seulement si l'axe rotatif A est prévu (voir `achats/axe4_rotatif.md`) : l'économie est alors de 53.95. |
| ABB SN201-C10, disjoncteur 1P+N C10 | 33.95 | [Max Hauri disjoncteur 1L+N C10, Galaxus](https://www.galaxus.ch/fr/s4/product/max-hauri-disjoncteur-de-protection-de-ligne-1ln-disjoncteur-47141856) | 9.75 | **24.20** | Même fonction : 1L+N, courbe C, 10 A, 230 V, 10 kA (le SN201 fait 6 kA). **Plus large : 35 mm (2 modules) au lieu de 18 mm** → vérifier la place sur le rail. Variante 1 module : [Eaton xPole HN-C10 1P+N 6 kA, Galaxus](https://www.galaxus.ch/fr/s4/product/eaton-disjoncteur-1pn-c-10a-6ka-ac-xpole-home-hn-c10-disjoncteur-35581258) 16.50 (économie 17.45, livraison annoncée 30 déc.–12 janv.). |
| Finder 38.51.0.024.0060, relais d'interface 24 V | 17.95 | [Finder 38.51.7.024.0050, Galaxus](https://www.galaxus.ch/fr/s4/product/finder-koppelrelais-relai-9910227) | 12.50 | **5.45** | Même relais série 38 (6,2 mm, 1 inverseur 6 A, AgNi, bornes à vis, LED). Seule différence : bobine **24 V DC seulement** (la 0060 accepte AC/DC). Dans l'armoire, il est piloté en 24 V DC → compatible. |
| Frais de port Galaxus (commande < 50 CHF) | – | – | 4.90 | −4.90 | Gratuit dès 50 CHF ([conditions Galaxus](https://www.galaxus.ch/fr/guide/28)). La goulotte Delock prévue sur Galaxus peut aller dans la même commande. |
| **Total** | | | | **≈ 138.70** | Panier Conrad 643.68 → **504.98**, + 27.15 chez Galaxus. Si l'on garde la XDR-480 : économie ≈ 78.70. |

### 2. Gros postes où Conrad reste le moins cher

| Article | Prix Conrad | Meilleure alternative trouvée | Prix | Écart |
|---|---:|---|---:|---:|
| Mean Well XDR-480E-36 | 113.95 | Distrelec n° 305-29-652 (101.02 HT) | 109.20 | −4.75, mais à retirer de toute façon (doublon) |
| Mean Well XDR-240E-36 | 53.95 | Galaxus (revendeur) 54.95 ; Distrelec n° 305-29-648 (51.89 HT) | 56.09 | +1.00 à +2.14 |
| Elmeko LV 80 24 V + filtre GV 80 | 58.90 | [Galaxus LV 80 24V DC](https://www.galaxus.ch/fr/s1/product/elmeko-lv-80-24v-dc-ventilateur-a-filtre-24-vdc-26-w-l-x-h-x-p-80-x-80-x-445-mm-1-ventilateur-daerat-47484651) 51.90 (ventilateur seul) | – | plus cher |
| Ventilateur « maison » (RS PRO 80 mm 24 V + grilles filtre Delock) | 58.90 | Galaxus : ventilateur vendu par 2, grilles par 4 | 70.82 | plus cher, et pas de qualité armoire |
| Pizzato ES AC31003 (+ contact E2 CF01G2V1 4.85) | 26.95 | [Galaxus](https://www.galaxus.ch/fr/s4/product/pizzato-elettrica-interrupteur-darret-durgence-en-boitier-250-vac-6-a-1-contact-a-ouverture-ip67-set-14529102) 27.95 ; Schneider XALK178E 30.90 | 27.95 | +1.00 |
| Finder 22.32.0.024.4320, contacteur 25 A | 24.95 | Galaxus 25.45 | 25.45 | +0.50 |
| Schneider XB5AA42 / XB5AA31 | 10.95 / 11.95 | Galaxus 11.45 / 12.45 | – | +0.50 chacun |
| Mean Well HDR-60-24 | 20.95 | Galaxus 25.35 ; Distrelec 26.81 HT (28.98 TTC) | 25.35 | +4.40 |
| LAPP ÖLFLEX FD CLASSIC 810 2×1 (15 m) | 19.95 | Galaxus 10 m à 41.35 | – | beaucoup plus cher |
| LAPP ÖLFLEX CHAIN 809 CY 4G1 (5 m) | 21.50 | Galaxus : seulement en touret de 500 m | – | – |
| Pince à sertir Toolcraft + assortiment TRU 500 cosses | 22.95 + 22.95 | BGS 360 cosses 19.90 (moins de pièces, autre assortiment) | – | pas d'équivalent clair |
| WAGO 790-108 | 7.05 | introuvable chez Galaxus | – | – |

### 3. À faire dans le panier Conrad

1. Retirer **une** des deux alimentations 36 V (la XDR-480E-36, sauf si l'axe A est prévu).
2. Retirer le disjoncteur ABB SN201-C10 (n° 2321189) et le relais Finder 38.51 (n° 503116) si l'on commande les deux articles Galaxus.
3. Tout le reste : garder chez Conrad.

Les prix des revendeurs tiers sur Galaxus bougent souvent : revérifier avant de commander.
