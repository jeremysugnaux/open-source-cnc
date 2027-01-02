# Clip de câble : modèle Printables 6593, pied raccourci

Base : [2020 Extrusion Zip Tie Clip](https://www.printables.com/model/6593-2020-extrusion-zip-tie-clip). L'original ne tourne pas dans les profilés JLCMC (TXCJ) : son pied fait 11,95 mm de long pour une chambre de 11, et les coins de son col dépassent l'ouverture de 6,2.

Modifications (`sources/raccourcir_pied.py`, à lancer sur `2020-ziptie-clip.stl`) :

- pied raccourci à 10,4 mm, et 0,2 mm de jeu en plus dessous (pointe centrale supprimée) ;
- 2 coins opposés du col arrondis, les 2 autres restent vifs et font butée à 90° ;
- tête et passage du collier (2,5 × 1,1 mm) inchangés.

Simulé sans contact de 90° à 0° dans les deux variantes de rainure du plan JLCMC (lèvre 2,0 ou 1,8), sens horaire. **Imprimé et posé par jéjé le 2 janvier 2027 : il fonctionne.**

Le STL modifié n'est pas dans le dépôt : la licence du modèle d'origine n'a pas pu être vérifiée.

# Support de câble sur 2 têtes de vis M6

Pour tenir un câble contre une plaque du bâti (MP-003, vis en bas à droite), sans démonter de vis.

![En place](clip_vis/clip_vis_en_place.png)

- `clip_vis/clip_cable_2_vis.stl` : PLA, 0,2 mm, 30 %, sans support, posé comme dans le fichier (trous vers le haut). ≈ 15 min, 3 g.
- S'emboîte sur 2 têtes M6 DIN 912 voisines (entraxe 20), à la verticale ou à l'horizontale. Six petites nervures par trou s'écrasent sur la tête et la serrent.
- Collier jusqu'à 3,6 mm de large, câble calé dans le V du dessus.
- Trop lâche ou trop dur : changer `D_NERVURES` dans `sources/clip_vis.py` (9,9).
- Ne va pas sur les vis M5 du bout de la plaque (têtes plus petites).

Contrôlé en 3D sur la plaque, pas encore imprimé.
