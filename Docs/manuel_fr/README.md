# Manuel de montage en français

Traduction française **non officielle** de `Docs/CNC Assembly Manual - V1.0.pdf` (© 2026 Teys Cocset, tous droits réservés).
PDF : [`Docs/CNC Manuel de montage - V1.0 (français).pdf`](<../CNC Manuel de montage - V1.0 (français).pdf>)

- Mêmes numéros de page et de section que l'original : une référence « p. 50 » vaut pour les deux.
- Les étiquettes dans les figures sont traduites aussi.
- Les encadrés bleus « Note du traducteur » sont des ajouts : contradictions de l'original et points constatés au montage de cette machine.

Texte à modifier : `manuel_fr_1.md` (p. 1-27), `manuel_fr_2.md` (p. 28-51), `manuel_fr_3.md` (p. 52-76). Pour refaire le PDF :

```
pip install markdown playwright pillow numpy
python sources/figures.py "../CNC Assembly Manual - V1.0.pdf" images   # seulement si les étiquettes changent
python sources/construire_pdf.py "../CNC Manuel de montage - V1.0 (français).pdf"
```
