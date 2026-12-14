# Chaînes porte-câbles (6 déc. 2026)

La machine a **deux** chaînes (manuel, § 7.8) :

| Chaîne | Réf. BOM auteur | Où | Fixations (manuel) | État |
|---|---|---|---|---|
| Principale (axe Y) | JLCMC BKLR-Q-F50-R100-N22-BKTR, 20 séries, intérieur 20 × 50, R100 | le long de la base, extrémité mobile sur MP-013 | fixe : 2 × M4 × 8 ; mobile : 4 × M5 × 20 + écrous sur MP-013 | commandée chez JLCMC |
| Portique (axe X) | JLCMC BKLL-F37-R75-N28-BKTL, 18 séries, intérieur 18 × 37, R75 | sur le profilé haut du portique → chariot X | 2 × M5 × 10 fraisées dans écrous en T (profilé) ; 2 × M5 × 20 fraisées + rondelles + écrous (chariot) | **non commandée** (devis) → AliExpress |

## Cotes de la BKLL d'origine (fiche JLCMC BKLL/BKTL, vérifié)

- Intérieur 18 × 37 mm, largeur extérieure 47 mm, pas 30,5 mm (33 maillons par mètre).
- R75 : H = 173 mm, D = 117 mm, K = 305 mm ; câble Ø 16 mm max.
- N28 = 28 maillons ≈ 855 mm.
- Embouts BKTL pour F37 : 2 trous Ø 5,3 fraisés (M5), entraxe A = 20 mm.
- Chariot X (MP-017, STEP) : 2 trous Ø 5,2 à 20 mm d'entraxe → correspond aux embouts JLCMC.

## Remplacement 18 × 37 AliExpress

- Section et rayon identiques : une 18 × 37 **R75** convient. Prendre R75, pas R38/R48 (le rayon change la hauteur de la boucle et la contrainte sur le câble de broche).
- Raccourcir à ≈ 855 mm (avec un pas de 33 mm : 26 maillons).
- À vérifier à réception : entraxe des trous des embouts (souvent 25 mm sur AliExpress, fente 5,2 × 7 chez JFLO). S'il diffère de 20 mm, percer un trou Ø 5,2 de plus dans MP-017 (alu) ou dans l'embout. Côté profilé, les écrous en T se placent où l'on veut dans la rainure.
- Estimé (non vérifié) : la boucle D peut dépasser de ≈ 20 mm de plus que l'originale selon le modèle ; contrôler en fin de course X que la chaîne ne touche pas une plaque latérale (MP-006/007).
- Câbles dans cette chaîne : broche Lapp CHAIN 809 CY 4G1 (Ø ≈ 8–9), moteur Z alim 2 × 1 (Ø ≈ 6–7) + signaux LiYCY (Ø ≈ 5), capteur(s) du chariot (Ø ≈ 5), palpeur (Ø ≈ 4–5). Largeur cumulée ≈ 35 mm, remplissage ≈ 30 % : ça passe.
