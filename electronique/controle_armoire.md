# Contrôle armoire et électronique : a-t-on tout ? (6 déc. 2026)

Relu : `schema_armoire_CNC.svg` (rév. B), `implantation_armoire_CNC.svg`, `achats/liste_achat_v2.md` (état PR #6), `electronique/dimensions_composants.md` (PR #7), et les décisions de jéjé du 6 déc.
Hors périmètre (décidé) : plateau martyr, outillage, fraises, volant/pendant, palpeur.

Légende : ❌ manque (à acheter) · ⚠️ incohérence à corriger · ❓ à décider · ✅ ok

## 1. Ce qui manque encore

| | Article | Pourquoi | Piste |
|---|---|---|---|
| ❌ | **PiBot V5.88 Ultra kit** (antenne, boîtier rail DIN, relay board, câbles XH) | Pas encore commandé. Le cœur de la commande. | pibot.com, 92.95 USD + ≈ 10 % import |
| ❌ | **Presse-étoupe CEM M20 laiton** (broche) | Pas dans le panier AliExpress. | Annonce de la liste v2. Vérifier la plage de serrage contre le Ø du câble 809 CY 4G1 (≈ 8 mm, à lire sur la fiche Conrad 609489). |
| ❌ | **Disjoncteur C10 1P+N (F1)** | Pas encore choisi. | ABB SN201-C10 Conrad 2321189 (33.95, livr. 20 janv.) ou Jumbo/Galaxus ≈ 15. Prendre une **courbe C** (appel de courant du VFD). |
| ❌ | **Goulotte à fentes** ≈ 2 m | Lien manquant : le 6.60 CHF connu est le rail DIN. | Galaxus Delock 30 × 30 × 1 m à fentes, 2 × 12.30. Éviter l'OBO Conrad (9.35 + **17 CHF de colis encombrant**). |
| ❌ | **Fil vert-jaune 2,5 mm²**, ≈ 3 m | Le schéma (PE7) relie le châssis de la machine en ≥ 2,5 mm². Seul le 1,5 mm² est acheté. | HELU H07V-K 2,5 vert-jaune au mètre, Conrad |
| ❌ | **Œillets M6 et M8** (1,5–2,5 mm²) + quelques **rondelles éventail** M6/M8 | L'assortiment Conrad s'arrête à M5. La plaque Schneider est fixée par des vis M8 (fiche NSYMM55) : la liaison PE de la plaque se fait en M8 ; goujons du coffret et châssis en M6/M8 à vérifier. L'éventail mord à travers la peinture. | Sachet Conrad ou Bauhaus |
| ❌ | **Barrette de terre laiton** (6–12 trous) ou 1 sachet de PT2.5-PE en plus | 10 borniers PE achetés, 8 déjà pris (PE1…PE8). Il reste 2 places pour ≈ 6 blindages (4 câbles signaux moteurs, commande VFD, AU) depuis le retrait des étriers WAGO. | Barrette ≈ 5 CHF (AliExpress/Conrad), ou PT2.5-PE (même annonce que les autres borniers) |
| ❌ | **Embouts doubles** (jumelés) 2 × 1,5 mm², ≈ 10 pièces | 2 fils par borne sur K1 (L', N' vers G1 et VFD) et sur F1. La pince est livrée avec des embouts simples. | AliExpress / Conrad, ≈ 3 CHF |
| ❌ | **Gaine thermorétractable** (assortiment) | La liste demande de couvrir les cosses 230 V de l'embase C14 (cosses de l'assortiment isolées seulement sur le fût). Sert aussi aux raccords soudés queues XH ↔ câbles blindés. | Assortiment ≈ 5–8 CHF |
| ❌ | **Chaîne Cloudray 18 × 37 R75** (portique) | Pas dans le panier AliExpress (rappel, côté mécanique). | Annonce de la liste v2 |

## 2. Incohérences dans la liste d'achat

| | Point | Correction |
|---|---|---|
| ⚠️ | **Presse-étoupes M16 en double** : la liste garde « AliExpress M16, 2 sachets de 10 » alors que jéjé prend **14 M16 chez Conrad**. | Retirer la ligne AliExpress. À noter : le schéma prévoit 16 entrées M16 (4 alim, 4 signaux, 6 capteurs, AU, palpeur). Avec 14 : palpeur hors liste pour l'instant, et regrouper 2 capteurs d'un même axe ou percer plus tard. |
| ⚠️ | **Embase C14** : la liste dit « à visser, 2 trous M3 à 40 mm ». La fiche (PR #7) dit **à encliqueter, découpe 27,5 × 19,9 mm** pour une tôle 1,5 mm. | Corriger le texte de la ligne. |
| ⚠️ | **Courant disponible** : prise T12, cordon, C14 et C10 sont tous à **10 A = 2,3 kW max pour toute la machine**. Un VFD monophasé à 2,2 kW tire ≈ 12–15 A au secteur. | Cohérent entre eux (rien ne surchauffe), mais le C10 peut déclencher si la broche force longtemps à pleine puissance. Voir « à décider ». |
| ⚠️ | **Câbles de chaîne « à mesurer »** : l'estimation (25 m signaux) ne compte que 4 moteurs + 6 capteurs. | Ajouter à la mesure : AU déporté (4 fils, 2 NF), commande VFD (≈ 1 m dans l'armoire), palpeur plus tard. |
| ⚠️ | **Borniers** : le schéma demande X1 (12) + X2 (10) + X3 (21) = **43**. Achetés : 20 gris, 20 bleus, 10 PE. | Ça passe si on prend : gris = L + **+24 V** + **+36 V** (17), bleus = N + 0 V 24 + 0 V 36 (17), PE = 9/10. Il n'y a pas de borniers rouges/orange : repérer les + avec les étiquettes. Ponts FBS10 (10 barres), couvercles (10) et butées (10) : ok. |
| ⚠️ | **Fil G1 → X2 (36 V, 6,7 A)** : le schéma dit 1,5 mm², mais seul le 1,5 mm² brun/bleu (couleurs du 230 V) est acheté. | Utiliser une chute du câble FD 810 2 × 1 (fils numérotés, 1 mm² suffit) plutôt que du brun/bleu. Rien à acheter. |
| ⚠️ | **Antenne Wi-Fi PiBot** : un coffret acier bloque le Wi-Fi. | Monter l'antenne à l'extérieur (traversée SMA, trou ≈ Ø 6,5 dans le toit ou un flanc). Vérifier la longueur de rallonge du kit. |
| ⚠️ | **Boîtier de l'AU Pizzato** : il faut aussi un presse-étoupe côté boîtier AU. | Vérifier le taraudage d'entrée du ES AC31003 à réception (M20 ou M16) et prendre le presse-étoupe assorti. |

## 3. À décider

**Mise à jour 6 déc. 18 h :** jéjé a choisi le **Schneider NSYS3D5525P porte pleine** (Conrad 2972338, 125.95 CHF). Liste v2, plan d'implantation (rév. B) et schéma (rév. C) sont à jour, les 11 corrections du § 5 sont faites.

| | Question | Recommandation |
|---|---|---|
| ❓ | **Coffret** : Tibox 500 × 400 × 250 + plaque Rittal (375 × 385 réels) ou plus grand. | **Schneider NSYS3D5525P 500 × 500 × 250, Conrad 2972338, 125.95 CHF** (plaque ≈ 450 × 450 et plaque passe-câbles fournies, pas de majoration encombrant, livr. 8 janv. ; comparatif en PR #7 §6). La Tibox passe « tout juste » avec 30 borniers estimés ; il en faut 43 (≈ 70 mm de rail en plus). Le 600 × 400 reste serré en largeur (plaque 350). Avec un Schneider, la plaque Rittal devient inutile (à retirer de la liste). |
| ❓ | **Porte vitrée ?** | Existe : **NSYS3D5525T** 500 × 500 × 250, porte transparente, IK08 (au lieu de IK10), Conrad [2972344](https://www.conrad.ch/fr/p/2972344.html), 153.95 CHF, **sans plaque** : ajouter la plaque NSYMM55, Conrad [1867433](https://www.conrad.ch/fr/p/1867433.html), 31.95 (livr. 1er févr.). Total 185.90 contre 125.95 pour la version pleine avec plaque. |
| ❓ | **Puissance secteur** : rester en 10 A (prise normale) ou passer en 16 A. | **Rester en 10 A.** Pour l'usage prévu (petites pièces alu, bois, gravure) la broche tire bien moins de 1,5 kW. Passer en 16 A demande une prise T23, un cordon et une embase 16 A (C20/C19), un C16 et revoir les sections : pas utile ici. |
| ❓ | **Broche + VFD** | Attend ton OK sur l'offre eBay.de (notes_broche.md, PR #5). Vérifier à réception que le kit a la fiche aviation côté broche et la notice du VFD. |
| ❓ | **Câbles de chaîne** | À mesurer sur la machine montée (décidé). |
| ❓ | **Câbles des capteurs IWF12** : câble d'origine (pas prévu pour la chaîne) ou rallonge UNITRONIC via un bornier/soudure. | Câble d'origine si les capteurs sont fixes (bâti) ; ceux qui bougent avec le portique en câble de chaîne. Contrôler NPN/PNP au multimètre. |

### Marge avec le Schneider 500 × 500 (plaque ≈ 450 × 450, 6 déc.)

Surface occupée estimée, dégagements compris : VFD + 5 cm dessus/dessous ≈ 145 × 275, rail 1 (G1, G2, F1, K1, KA1) ≈ 190 × 185, PiBot ≈ 160 × 130, 43 borniers + butées ≈ 285 × 60, goulottes 30 mm ≈ 1,6 m. **≈ 160 000 mm² sur 202 500 : ≈ 20 % libres (≈ 4 dm²).** La Tibox (375 × 385 = 144 000 mm²) manquait de ≈ 10 %.
En pratique : ≈ 70 mm de hauteur libre dans la colonne VFD (on peut lui donner ≈ 8 cm dessus et dessous au lieu de 5), ≈ 45 mm dans la colonne de droite, et la place de la carte relais PiBot. Confortable mais pas énorme : pas de deuxième VFD ni de grosse extension.
Profondeur : 250 extérieur, ≈ 215–220 utiles devant la plaque. VFD ≈ 160–175 → reste ≈ 40–50 mm devant : pas de bouton sur la porte en face du VFD (ils sont sur les flancs). L'air du VFD circule de bas en haut, la profondeur ne le gêne pas. Porte vitrée : vérifier à réception que le cadre de la vitre ne mange pas de profondeur.

## 4. Ce qui est ok

✅ Alims XDR-240E-36 et HDR-60-24 (24 V : PiBot, K1, KA1, 6 capteurs, ventilo ≈ 0,6 A sur 2,5 A dispo) · ✅ K1 Finder 22.32 + KA1 38.51 · ✅ boutons Marche/Arrêt XB5 · ✅ AU Pizzato ES AC31003 **+ bloc E2 pour le 2e NF** · ✅ Q0 TC-LW26-20 · ✅ embases C14 × 2 (1 de réserve) + cordon T12 → C13 10 A · ✅ ventilateur LV 80 + grille GV 80 · ✅ câble broche ÖLFLEX CHAIN 809 CY 4G1, 5 m · ✅ fils 1,5 mm² brun/bleu/vert-jaune 10 m · ✅ fils 0,75 mm² rouge/noir 10 m · ✅ assortiment de cosses TC-12888380 · ✅ pince + 1200 embouts · ✅ borniers, ponts, couvercles, butées (voir répartition ci-dessus) · ✅ rail DIN 1 m (≈ 65 cm utiles) · ✅ visserie M4 rails/goulottes (prévoir aussi 4 × M5 pour le VFD dans le même lot Bauhaus) · ✅ colliers + embases, gaine spirale, repères de fils, tresse de porte (vérifier qu'ils sont bien dans le panier AliExpress) · ✅ protections : C10 + protections internes des alims Mean Well, pas besoin d'autre fusible.

## 5. À mettre à jour dans le schéma et l'implantation

✅ Fait le 6 déc. (schéma rév. C, implantation rév. B) :

1. **Cartouche** : « Rittal AX 500 × 700 × 250 » → coffret retenu. Implantation 450 × 675 à refaire à la taille de la nouvelle plaque.
2. **Arrivée secteur** : « câble ÖLFLEX 110 3G1,5 + fiche T12 + presse-étoupe M20 » → **cordon T12 → C13 10 A + embase C14 TRU TC-10088384 (sans fusible ni interrupteur)**, découpe 27,5 × 19,9.
3. **S0** : « Schneider XALK178F » → **Pizzato ES AC31003 + bloc E2 CF01G2V1** : NF 1 coupe K1, NF 2 vers l'entrée AU de la PiBot (numéros de bornes Pizzato à reporter à réception). Câble « 4 × 0,5 » → UNITRONIC FD CY 4 × 0,25.
4. **Zone TBT** : « H05V-K 0,5 mm², rouge +24 / bleu 0 V » → **H05V-K 0,75 mm², rouge +24 / noir 0 V**. « LiYCY » → **UNITRONIC FD CY 4 × 0,25**.
5. **X3** : « rouge +24 × 10 » → borniers **gris** repérés +24 (pas de rouges achetés).
6. **X2** : « fil 1,5 mm² depuis G1 » → chute FD 810 2 × 1.
7. **Broche** : « ≈ 4 m » → **5 m**.
8. **Blindages** : dessiner la barrette de terre (ou les PE en plus) qui reçoit les tresses côté armoire.
9. **Plaque passe-câbles** (implantation) : « 16 × M16 + 2 × M20 » → **14 × M16 + 1 × M20 laiton CEM + découpe C14**, dans la plaque passe-câbles du Schneider (ou percés dans le fond si Tibox, qui n'en a pas).
10. **Antenne PiBot** : ajouter la traversée SMA sur le coffret.
11. **Ventilateur** : bas d'un flanc, hors de la colonne VFD (PR #7) ; grille en haut du flanc opposé.

---
Rappel sécurité : tout le câblage 230 V doit être contrôlé par un électricien avant la première mise sous tension.
