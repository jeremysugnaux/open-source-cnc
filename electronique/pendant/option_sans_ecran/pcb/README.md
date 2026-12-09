# PCB du pendant sans écran — carte ESP32 70 × 50 mm (rév. B, 9 déc. 2026)

Carte sur mesure qui remplace la plaque à pastilles de l'option sans écran (`../README.md`) : même brochage que le
programme `../pendant_sans_ecran.ino`, même taille (70 × 50) et mêmes 4 trous (entraxe 64 × 44) que les plots du
boîtier `../boitier/`. Tout en traversant (THT), soudable au fer. **Rien n'est encore fabriqué ni testé.**

**Rév. B (demande de jéjé)** : deux **sélecteurs rotatifs** remplacent les boutons AXE et PAS (on voit la
position sur le bouton, plus besoin des 6 LED) ; il reste un bouton **ZÉRO**, un bouton **PAUSE** facultatif et une
**LED d'état** (FluidNC répond / pause / alarme).

| Dessus | Dessous |
|---|---|
| ![dessus](pcb_dessus.png) | ![dessous](pcb_dessous.png) |

![schéma](schema_pcb.png)

## Fichiers

| Fichier | Pour quoi faire |
|---|---|
| `pendant_pcb_kicad_pour_easyeda.zip` | **À importer dans EasyEDA Pro** (projet KiCad complet : schéma + PCB + bibliothèques locales) |
| `kicad/` | Le même projet décompressé, s'ouvre dans KiCad 7 ou plus récent |
| `fabrication/gerber_jlcpcb.zip` | **À envoyer tel quel à JLCPCB** (Gerber + perçages), pas besoin d'EasyEDA pour commander |
| `fabrication/bom_jlcpcb.csv` | Nomenclature (format JLCPCB, références LCSC quand vérifiées) |
| `schema_pcb.pdf/.png`, `pcb_dessus.png`, `pcb_dessous.png` | Schéma et vues de la carte |
| `sources/` | Générateurs Python (schéma, empreinte ESP32, placement, routage freerouting, DRC, nomenclature) |

## Ce que fait la carte

```
J1 CÂBLE   : +24V · 0V · TX · RX      (vers l'armoire / PiBot ; TX carte -> RX PiBot)
  +24V -> D1 1N5819 (anti-inversion) -> U1 K7805-500R3 ou TRACO TSR 1-2450 (24 -> 5 V, 0,5 A) -> +5V
  JP1 « 5V direct » : à ponter SEULEMENT si le câble amène déjà 5 V (alors ne monter ni D1 ni U1)
  TX GPIO17 -> R9 220 Ω -> J1.TX      RX GPIO16 <- R10 220 Ω <- J1.RX
J2 VOLANT  : +5V · 0V · A · B
  A, B -> BAT43 (cathode côté volant) -> GPIO34 / GPIO35, pull-up 4k7 vers 3,3 V, 1 nF vers 0V (filtre, option)
J3 SÉLECTEUR AXE : X (GPIO18) · Y (GPIO19) · Z (GPIO21) · A (GPIO22) · commun 0V
  1re position du sélecteur non câblée = ARRÊT (volant inactif)
J4 SÉLECTEUR PAS : 0,01 (GPIO23) · 0,1 (GPIO27) · 1 mm (GPIO32) · commun 0V
J6 BOUTONS : ZÉRO (GPIO25) · PAUSE (GPIO26) · LED+ (GPIO33 via R3 330 Ω) · 0V
J5 RÉSERVE : 3V3 · GPIO4 · GPIO13 · GPIO14 · 0V
U2 ESP32-DevKitC V4 38 broches sur 2 barrettes femelles 1×19
Entrées sélecteurs et boutons : pull-up interne de l'ESP32, contact vers 0V.
```

- Les petites pièces (résistances, diodes, condensateurs 1 nF, JP1) sont **sous l'ESP32** : les souder d'abord,
  puis les barrettes femelles. Les borniers sont au bord, entrée des fils vers l'extérieur.
- La rangée du bas de l'ESP32 est **doublée** : rangée extérieure = entraxe 25,4 mm (DevKitC d'origine), rangée
  intérieure = 22,86 mm (clones « étroits »). Souder la barrette dans la rangée qui va à la carte achetée.
- Antenne de l'ESP32 au bord droit, sans cuivre dessous ; prise USB au bord gauche (programmation boîtier ouvert).
- 2 couches, pistes 0,3 mm (alimentations 0,6 mm), plan de masse des deux côtés, perçage mini 0,4 mm :
  options JLCPCB standard.

## Ce qui a été contrôlé

- Schéma → netliste exportée par KiCad 7 et comparée au tableau des liaisons (`sources/check_net.py`) : 0 écart,
  pas de fil seul.
- PCB : DRC KiCad 7 = **0 erreur, 0 avertissement, 0 liaison manquante** (rapport régénéré par `sources/drc.py`).
- Gerber relus dans un autre visualiseur (gerbv) : contour, perçages, sérigraphie et cuivre cohérents.
- Brochage de l'ESP32-DevKitC V4 repris de la doc Espressif (J2 : 3V3, EN, VP, VN, 34, 35, 32… 5V ;
  J3 : GND, 23, 22, TX, RX, 21, GND, 19, 18, 5, 17, 16, 4, 0, 2, 15, D1, D0, CLK).

## Pas vérifié (à contrôler avant de commander / souder)

1. **Import EasyEDA** : le format choisi est celui que la doc EasyEDA Pro annonce (projet KiCad < 10.0 en .zip,
   bibliothèques comprises). L'import n'a pas été essayé dans EasyEDA ; les zones de cuivre y sont recalculées
   (la doc le dit), relancer un DRC dans EasyEDA après l'import.
2. **Brochage du RJ12 de la PiBot** (toujours introuvable en ligne) : savoir quelles broches sont TX, RX, 0V et si
   elle donne du 5 V ou du 24 V. Par défaut la carte prend le **24 V du bornier X3** par le câble.
3. **Clone ESP32 acheté** : vérifier sur la photo que l'ordre des broches est bien celui du DevKitC (rangée qui
   commence par 3V3, EN, VP, VN, 34, 35…). Les DevKit **30 broches ne vont pas**.
4. **Régulateur** : brochage 1 = entrée, 2 = 0V, 3 = sortie (TSR 1-2450 et K7805-500R3) ; relire la fiche du
   modèle reçu.
5. **Borniers** : empreinte KiCad Phoenix MPT 2,54 (trous 1,1 mm) utilisée pour les KF128-2.54 de LCSC ; le pas et
   les trous conviennent, le dessin du boîtier en sérigraphie peut différer de 1 mm.
6. **Sélecteurs rotatifs** : position de l'ergot anti-rotation (7 mm du centre dans le boîtier, à mesurer) et
   réglage de la butée (5 et 3 positions) ; la 1re position du sélecteur d'axe reste non câblée (ARRÊT).
7. **Volant GTRIC** : sortie 5 V, A/B, 100 PPR à confirmer à réception (la diode + pull-up marchent avec une
   sortie NPN ou push-pull).

## Commander le PCB chez JLCPCB (≈ 10 CHF les 5 cartes, port compris)

1. jlcpcb.com → *Order now* → *Add gerber file* → `fabrication/gerber_jlcpcb.zip`.
2. Laisser les options par défaut (FR-4, 2 couches, 1,6 mm, HASL, 5 pièces) ; la taille 70 × 50 est lue du fichier.
3. Port Suisse lu le 9 déc. : *Global Standard Direct Line* **9.63 USD** (10–12 jours ouvrés), DHL Express 18.00.
   Carte : **4.00 USD** au prix web (2.00 USD par l'application JLCONE). Total ≈ 13.6 USD ≈ **11 CHF**.

## Importer dans EasyEDA Pro

1. Ouvrir EasyEDA **Pro** (web pro.easyeda.com ou application), page d'accueil → *Importer* → *KiCad*.
2. Choisir `pendant_pcb_kicad_pour_easyeda.zip` (projet complet). EasyEDA crée le schéma, le PCB et les
   empreintes (ESP32 et bornier 3 pôles dans la bibliothèque `pendant`).
3. Dans le PCB : *Reconstruire toutes les zones de cuivre* puis *DRC*. Depuis EasyEDA on peut ensuite commander chez
   JLCPCB en un clic (même Gerber que ci-dessus).

Pour modifier dans KiCad : ouvrir `kicad/pendant_pcb.kicad_pro` (KiCad 7+). Pour tout régénérer (placement,
routage automatique, DRC) : `sources/build.sh` (KiCad 7, Java, freerouting 1.9).

## Liste d'achat (CHF, prix lus le 9 déc. 2026 ; 1 USD ≈ 0,80 CHF)

AliExpress : les prix de la page de recherche sont souvent des **prix « nouvel acheteur »** ; les pages produit
demandent une vérification anti-robot, donc port et variantes **pas lus**. LCSC : prix catalogue, port non lu.

### Sur la carte

| Pièce | Qté | Où / référence | Prix |
|---|---|---|---|
| PCB 70 × 50, 5 pièces | 1 lot | JLCPCB, `gerber_jlcpcb.zip` | ≈ 11 port compris (lu) |
| ESP32-DevKitC 38 broches USB-C CP2102 | 1 | [AliExpress 1005007820190456](https://de.aliexpress.com/item/1005007820190456.html) (+20 000 ventes, 4,8★) ; variante **32U = antenne externe** si boîtier alu | ≈ 4–5 |
| Bornier KF128-2.54 **4 pôles** (J1, J2, J4, J6) | 4 | LCSC **C474922** | 4 × 0.52 USD (0.42 dès 10) |
| Bornier KF128-2.54 **5 pôles** (J3) | 1 | LCSC **C474923** | 0.58 USD |
| Convertisseur 24→5 V SIP-3 K7805-500R3 (U1) | 1 | LCSC **C19188491** (EVISUN) ; ou TRACO TSR 1-2450 (Conrad, ≈ 8–10, de marque) | 0.92 USD |
| Diode 1N5819 (D1) | 1 (min. 20) | LCSC **C2474** | 20 × 0.037 USD |
| Diode BAT43 (D2, D3) ; BAT85 convient aussi | 2 (min. 5) | LCSC **C2969830** (ST) | 5 × 0.13 USD |
| Résistances 1/4 W : 4k7 ×2, 330 Ω ×1, 220 Ω ×2 | 5 | assortiment AliExpress / tiroir | ≈ 2–3 (assortiment) |
| Condensateurs 10 µF 50 V + 22 µF 25 V (Ø 5, pas 2 mm) | 2 | assortiment / tiroir | ≈ 1 |
| Condensateurs céramique 1 nF pas 2,5 mm (option) | 2 | assortiment / tiroir | < 1 |
| Barrettes femelles 1 × 19 (ou 1 × 20 coupées) + 1 barrette mâle 1 × 5 | 2 + 1 | lot AliExpress | ≈ 1–2 |
| **Sous-total LCSC** | | ≈ 6 USD de pièces **+ port LCSC (non lu)** | ≈ 5 + port |

Moins cher si on évite une commande LCSC juste pour ça : borniers 2,54 mm, 1N5819 et BAT43/BAT85 existent en lots
AliExpress (même empreinte) ; seul le régulateur mérite d'être pris chez LCSC ou Conrad.

### Sur le boîtier et le câble

| Pièce | Qté | Où / référence | Prix |
|---|---|---|---|
| Volant GTRIC 60 mm 5 V 100 PPR 4 bornes | 1 | [AliExpress 1005006353440150](https://de.aliexpress.com/item/1005006353440150.html) (déjà choisi) | 10.29 + port ? |
| **Sélecteur rotatif métal 1P12T** (canon M9 × 0,75, cosses à souder, butée réglable) : AXE réglé sur 5 positions (ARRÊT, X, Y, Z, A), PAS sur 3 | 2 | [AliExpress 1005012177042570](https://de.aliexpress.com/item/1005012177042570.html) « 2PCS 20MM Metall Drehschalter », lot de 2 (+1 000 ventes, 4,9★) ; prendre la variante **1P12T** | ≈ 1.56 le lot (affiché, peut-être prix nouvel acheteur) |
| Bouton à index alu Ø 20 × 15,5, trou 6 mm | 2 | [AliExpress 32862043138](https://de.aliexpress.com/item/32862043138.html) (119 ventes, 5★) | ≈ 1–2 / pièce (0.95 affiché) |
| Poussoir métal Ø 12 mm momentané (ZÉRO ; PAUSE facultatif) | 1–2 | [AliExpress 1005004500892963](https://de.aliexpress.com/item/1005004500892963.html) VaneAims HS12 (+4 000 ventes, 4,6★) | ≈ 1–2 / pièce (0.95 affiché) |
| LED 5 mm + clip de façade (état) | 1 | lot AliExpress / tiroir | < 1 |
| Câble 4 fils : reste du **LiYCY 4 × 0,25** de l'armoire | 2–3 m | déjà acheté | 0 |
| Presse-étoupe M16 | 1 | lot de l'armoire | 0 |

### Options sympas

| Pièce | Pourquoi | Où | Prix |
|---|---|---|---|
| **Câble spiralé PUR blindé 4 conducteurs** | comme un vrai pendant, ne traîne pas dans les copeaux | [AliExpress 1005008479174110](https://de.aliexpress.com/item/1005008479174110.html) (4,9★) ou [1005004710383740](https://de.aliexpress.com/item/1005004710383740.html) | dès 2.68 / ≈ 4.70 (selon longueur) |
| **Fiche RJ12 mâle → 6 bornes à vis** | se branche directement dans le RJ12 de la PiBot, sans couper de câble ni pince à sertir | [AliExpress 1005001641206959](https://de.aliexpress.com/item/1005001641206959.html) | ≈ 2–4 (non lu) |
| **Connecteur aviation GX16 4 broches** (embase + fiche) | pendant débranchable sur le côté de l'armoire ou du boîtier | [AliExpress 1005008193615591](https://de.aliexpress.com/item/1005008193615591.html) (874 ventes, 4,9★) | ≈ 1–3 (0.38 affiché) |
| ESP32-DevKitC **32U** + antenne IPEX | Wi-Fi qui passe encore dans un boîtier alu | même annonce ESP32 (variante 32U) | + ≈ 1–2 |

### Totaux estimés

| | CHF |
|---|---|
| Version plaque à pastilles, 2 boutons + 6 LED (rév. A) | ≈ 35–45 livré |
| **Version PCB + sélecteurs rotatifs, passifs en lots AliExpress** | **≈ 50–60 livré** (PCB ≈ 11, sélecteurs + boutons à index ≈ 5) |
| Version PCB + commande LCSC séparée | ≈ 55–70 (le port LCSC fait la différence) |
| + options (spiralé, RJ12 à vis, GX16) | + ≈ 6–10 |
