# Simulateur du circuit de l'armoire

Page interactive pour comprendre comment les boutons 24 V coupent le 230 V. Ouvrir `index.html` dans un navigateur (aucune installation).

- Leçon en 11 étapes, puis boutons libres : Q0, S0 à S5, coupure de courant, F1, fil du pupitre arraché, bloc 022.33 retiré.
- Fil gris : pas de tension. Fil de couleur : sous tension. Tirets qui avancent : le courant circule.
- Source : schéma `../qet/armoire_CNC.qet` rév. N (PR #54), folios 3, 4, 5, 6, 8, 10 et 12. **Si le schéma change, corriger les tableaux `F` (fils), `C` (contacts), `R` (récepteurs) et `S` (sources) de `index.html`.**
- Le courant est calculé (loi des nœuds), pas dessiné à la main. Les résistances sont des ordres de grandeur : seul le chemin compte.
- Simplifié : pas de terre, de capteurs, de palpeur, de ventilateur ni de 0–10 V ; contacteur ralenti ; logiciel FluidNC réduit à ses états. Alarmes moteurs supposées fermées au repos.
- Essais : `node test.js` (avec Playwright).

Outil pour comprendre, pas pour valider le câblage : le 230 V doit être contrôlé par un électricien.
