# Pendant FluidNC maison : nomenclature et prix (rév. B, 9 déc. 2026)

Prix en CHF TVA comprise, port en plus. **« vérifié »** = prix lu sur la page du vendeur le 9 déc. 2026 ;
**« estim. »** = ordre de grandeur (AliExpress / JLC), à confirmer au moment de commander.

## 1. Électronique (commune aux deux boîtiers)

| Repère | Article | Qté | Où | Prix | Statut |
|---|---|---|---|---|---|
| U1 | Écran **ESP32-8048S043C** (ESP32-S3, 4,3" IPS 800×480, tactile capacitif GT911, livré avec câbles) — vendu par Sunton / Guition / Makerfabs | 1 | AliExpress (chercher « ESP32-8048S043C ») | 30–40 | estim. |
| — | Volant **MPG 60 mm, 100 PPR, 5 V, 4 bornes** (+5V, 0V, A, B) | 1 | AliExpress | 12–18 | estim. |
| — | Câble **PUR highflex 8 × 0,14 mm²**, Ø 4,1 (Kabeltronik 212081400) | 5 m | [Conrad 486525](https://www.conrad.ch/de/p/kabeltronik-purtronic-highflex-steuerleitung-8-x-0-14-mm-grau-212081400-1-meterware-486525.html), 4.07 HT/m | ≈ 22 | vérifié (HT) |
| — | Presse-étoupe M16 | 2 | lot AliExpress de l'armoire | ≈ 1 | — |
| — | Fiche RJ12 6P6C, ou câble RJ12 droit coupé + bornier | 1 | Conrad / Ali | 5–15 | estim. |
| U2 | Convertisseur **Traco TSR 1-2450** (24 → 5 V, 1 A) | 1 | Conrad 156673 / Distrelec | 8–12 | estim. |
| — | Borniers 3,5 mm, barrettes, 74LVC2G17, USBLC6-2SC6, SMBJ33A, SS34, PTC, R/C, LED | lot | LCSC / JLC PCBA | 8–12 | estim. |
| — | **PCB PND-B** 60 × 45, 2 couches, 5 ex. | 5 | JLCPCB (≈ 2 USD + port 15–20 USD) | 15–25 | estim. |

**Sous-total électronique ≈ 100–145 CHF.** Sans PCB (montage sur plaque à pastilles) : ≈ 85–120 CHF.

## 2. Boîtier imprimé 3D

| Article | Qté | Prix |
|---|---|---|
| PETG ou ASA (≈ 130 g) | — | ≈ 4 |
| Inserts à chaud M3 + vis M3 × 25 (assemblage), M3 × 6 (écran, carte) | lot | ≈ 8 |
| Aimants néodyme Ø 10 × 3 | 4 | ≈ 4 |

**≈ 16 CHF → pendant complet imprimé ≈ 115–160 CHF.**

## 3. Boîtier alu usiné sur la CNC

Alu 6082, bruts 140 × 220 :

| Pièce | Brut | Masse brute | Prix |
|---|---|---|---|
| Face avant | tôle 5 mm | 0,42 kg | estim. 10–15 |
| 2 cadres | plaque 15 mm | 2 × 1,25 kg | estim. 40–60 |
| Dos | tôle 4 mm | 0,33 kg | estim. 8–12 |
| Vis M3 × 35 inox + taraud M3 | 6 | — | ≈ 8 |

**≈ 65–95 CHF.** Variante hybride (face et dos alu, cadre imprimé) ≈ 25–35 CHF.

## Détail du chiffrage rév. B (≈ 115–160 CHF) et version économique

Le volant s'appelle en anglais **« MPG handwheel »** (*manual pulse generator*), ou « CNC electronic handwheel ».

| Poste | Rév. B complète | Version éco (≈ 45–60 CHF) | Ce qu'on sacrifie |
|---|---|---|---|
| Écran | ESP32-8048S043C 4,3" : 30–40 | **même écran : 30–40** (ou 3,5" ESP32-3248S035C : ≈ 20) | rien (ou écran plus petit) |
| Volant | MPG 60 mm 100 PPR : 12–18 | **encodeur EC11 + gros bouton alu Ø 40 : 2–4** | 20 crans/tour au lieu de 100, toucher moins « machine » |
| Câble | PUR 8 × 0,14, 5 m : ≈ 22 | **reste du LiYCY 4 × 0,25 de l'armoire : 0** (+24 V, 0 V/GND, TX, RX) | moins souple, pas de fil de réserve |
| Fiche RJ12 | 5–15 | **câble RJ12 coupé : ≈ 3** | — |
| 24 → 5 V | Traco TSR 1-2450 : 8–12 | **module buck mini (MP1584 / Mini-360), lot de 5 : ≈ 3** | qualité / bruit, à régler à 5,0 V avant de brancher |
| Composants + PCB | 23–37 (PND-B JLCPCB) | **plaque à pastilles + bornier : ≈ 3** (pas de mise à niveau : l'EC11 est passif, pull-up 3,3 V) | pas de protection ESD, câblage moins propre |
| Presse-étoupe | ≈ 1 | ≈ 1 | — |
| Boîtier imprimé | ≈ 16 (inserts, aimants) | **≈ 7** (PETG + vis autotaraudeuses, sans aimants) | pas de fixation aimantée |
| **Total** | **≈ 117–161** | **≈ 49–64** (≈ 39–44 avec l'écran 3,5") | |

Pièce imprimée pour la version éco : `boitier/impression3d_face_avant_eco_EC11` (perçage Ø 7,2 pour l'EC11
au lieu de la découpe Ø 62 du MPG), même coque arrière. On peut toujours passer au vrai volant plus tard.

**Encore moins cher, sans écran :** volant 60 mm + 2 boutons + ESP32 ≈ 35–45 CHF livré (`option_sans_ecran/README.md`), ou volant MPG à main AliExpress + ESP32 DevKit ≈ 45–50 CHF port compris,
voir `option_mpg_aliexpress/README.md`.

## Pour comparer

Le **PiBot CNC Pendant V4.0** tout fait : 79.99 USD (ESP32 classique, écran 3,2" 320×240 capacitif,
volant, potentiomètre, sélecteur, 18650, RJ12 ou Bluetooth ; firmware ESP3D-X ou FluidDial).
