# Pendant FluidNC maison : nomenclature et prix (rév. A, 9 déc. 2026)

Prix en CHF TVA comprise, port en plus. **« vérifié »** = prix lu sur la page du vendeur le 9 déc. 2026 ;
**« estim. »** = ordre de grandeur (AliExpress / JLC), à confirmer au moment de commander.

## 1. Électronique et commandes (commun aux deux boîtiers)

| Repère | Article | Qté | Où | Prix | Statut |
|---|---|---|---|---|---|
| U1 | CYD capacitif **Guition JC2432W328C** (ESP32, 2,8" 240×320, tactile CST816, livré avec câbles MX1.25) | 1 | AliExpress (chercher « JC2432W328C ») | 15–20 | estim. |
| — | Volant **MPG 60 mm, 100 PPR, 5 V, 4 bornes** (+5V, 0V, A, B) | 1 | AliExpress (« manual pulse generator 60mm 100PPR 5V 4 terminal ») | 12–18 | estim. |
| S1–S3 | Poussoirs métal Ø 16 mm momentanés 1 NO, rouge / jaune / vert | 3 | AliExpress (lot) | 6–9 | estim. |
| S4 | Arrêt d'urgence **Schneider XB5AS8442** (Ø 40, 1 NF, déverrouillage par rotation) | 1 | [Digitec/Galaxus 9734773](https://www.digitec.ch/en/s1/product/schneider-electric-emergency-stop-40mm-turn-to-release-1nc-buttons-switches-9734773) | 19.90 | vérifié |
| — | Câble **PUR highflex 8 × 0,14 mm²**, Ø 4,1 (Kabeltronik 212081400) | 5 m | [Conrad 486525](https://www.conrad.ch/de/p/kabeltronik-purtronic-highflex-steuerleitung-8-x-0-14-mm-grau-212081400-1-meterware-486525.html), 4.07 HT/m | ≈ 22 | vérifié (HT) |
| — | Presse-étoupe M16 (pendant + armoire) | 2 | lot AliExpress déjà prévu pour l'armoire | ≈ 1 | — |
| — | Fiche RJ12 6P6C + petit bornier, ou câble RJ12 droit coupé en deux | 1 | Conrad / Ali | 5–15 | estim. |
| U2 | Convertisseur **Traco TSR 1-2450** (24 → 5 V, 1 A, SIP-3) | 1 | Conrad 156673 / Distrelec | 8–12 | estim. |
| — | Borniers au pas 3,5 mm (2, 3, 4 pts), barrettes 2,54, LED, résistances, condensateurs, 74LVC2G17, USBLC6-2SC6, SMBJ33A, SS34, PTC 1206 | lot | JLC PCBA ou LCSC | 10–15 | estim. |
| — | **PCB carte porteuse** 90 × 80, 2 couches, 5 ex. | 5 | JLCPCB (≈ 2 USD + port 15–20 USD) | 15–25 | estim. |
| — | Option : montage des CMS par JLC (PCBA économique, 2 cartes) | — | JLCPCB | +10–25 | estim. |

**Sous-total électronique ≈ 110–160 CHF** (selon port et PCBA).

## 2. Boîtier imprimé 3D (étape 1)

| Article | Qté | Prix |
|---|---|---|
| PETG ou ASA (≈ 150 g pour face + coque) | — | ≈ 4 |
| Inserts à chaud M3 × 5,7 + vis M3 × 35 BHC (assemblage) + M3 × 6 (CYD, carte) | lot | ≈ 8 |
| Aimants néodyme Ø 10 × 3 (pour coller le pendant sur le portique) | 4 | ≈ 4 |

**Sous-total ≈ 16 CHF → pendant complet imprimé ≈ 125–175 CHF.**

## 3. Boîtier alu usiné sur la CNC (étape 2)

Alu 6082 ou 5083, bruts découpés 130 × 260 (5 mm de surépaisseur par côté pour le bridage) :

| Pièce | Brut | Masse brute | Prix |
|---|---|---|---|
| Face avant | tôle 5 mm 130 × 260 | 0,46 kg | estim. 10–15 |
| 2 cadres | plaque 20 mm 130 × 260 | 2 × 1,83 kg | estim. 60–90 |
| Plaque arrière | tôle 4 mm 130 × 260 | 0,37 kg | estim. 8–12 |
| Insert d'antenne | PETG imprimé ou PC 2 mm | — | ≈ 0 |
| Vis M3 × 45 BHC inox + taraud M3 | 6 | — | ≈ 8 |

**Sous-total ≈ 90–125 CHF.** Variante « hybride » moins chère : face avant et dos en alu, cadre
imprimé (≈ 25–35 CHF). Les prix alu sont des estimations (fournisseur suisse à choisir, découpe à la cote).

## Pour comparer

Le **PiBot CNC Pendant V4.0** tout fait coûte 79.99 USD chez PiBot (≈ 70 USD AliExpress), sans AU ni
volant 60 mm, avec un 18650 et du Bluetooth ([CNX Software, fév. 2026](https://www.cnx-software.com/2026/02/17/pibot-cnc-pendant-v4-0-a-handheld-bluetooth-and-rj12-controller-for-fluidnc-based-cnc-machines/)).
Le pendant maison revient plus cher (≈ 125–175 CHF imprimé) ; il apporte l'AU au poignet, un vrai
volant, un câble robuste, et l'apprentissage KiCad/usinage.
