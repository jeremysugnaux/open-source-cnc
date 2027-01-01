# Porte-feutre à ressort sur la plaque de broche MP-014 (rév. A, 23 déc. 2026)

Pour dessiner avec la CNC avant d'avoir la broche. Le feutre est tenu dans un coulisseau, un ressort de stylo à bille le pousse vers le bas. **Pas encore imprimé ni essayé.**

> **Version simple conseillée pour un premier essai : [`leger/`](leger/README.md)**, une seule pièce, ≈ 44 min et 13,5 g en PLA sur la MK3S.

![vue](vue_ensemble.png)
![coupe](coupe_ressort.png)

**Modèle réglable en ligne** (curseurs, export STL / STEP / 3MF) : <https://claude.ai/artifact/5t7ZPbZtfbTMcyNAmwbPSz>

## Fichiers

| Fichier | Contenu |
|---|---|
| `porte_feutre_MK4.3mf` | Les 3 pièces posées sur un plateau 250 × 210 (MK3S ou MK4) |
| `corps.stl`, `coulisseau.stl`, `chapeau.stl` | Les mêmes pièces, une par une, dans le sens d'impression |
| `porte_feutre_assemblage.step` | Assemblage pour Fusion, avec une plaque MP-014 simplifiée |
| `fusion_porte_feutre/` | **Script Fusion** : redessine les 3 pièces avec esquisses, historique et paramètres |
| `sources/` | Fichiers du modèle paramétrique (langage Partdown) |

Les STL, le 3MF et le STEP correspondent aux **valeurs par défaut** ci-dessous. Pour un autre feutre, changer le réglage dans le modèle en ligne et exporter à nouveau **le corps, le coulisseau et le chapeau** (les trois changent).

## Modifier dans Fusion (script)

Le STEP n'a pas d'historique. Pour des pièces entièrement modifiables :

1. Copier le dossier `fusion_porte_feutre` sur le PC (sans renommer les fichiers).
2. Fusion : Utilitaires > Compléments > Scripts et compléments (Maj+S) > « + » > Script existant > choisir ce dossier > Exécuter.
3. Le script ouvre un nouveau document et dessine Corps, Coulisseau et Chapeau.
4. Modifier > Modifier les paramètres : changer `feutre`, `ressort_d`, `ressort_libre`, `precharge`, `course`, `descente` ou `jeu` (commentaire « RÉGLAGE »). Les autres paramètres sont calculés.

Contrôle : script exécuté sur un simulateur de Fusion (CadQuery), volumes et encombrements identiques au modèle en ligne, et 6 changements de paramètres rejoués. **Pas encore exécuté dans le vrai Fusion.**

## Réglages

| Réglage | Défaut | Plage |
|---|---|---|
| Diamètre du feutre | 12 mm | 8 à 18 |
| Diamètre extérieur du ressort | 4,5 mm | 3 à 8 |
| Longueur du ressort au repos | 25 mm | 18 à 40 |
| Précharge du ressort | 4 mm | 1 à 6 |
| Course du feutre | 10 mm (réduite toute seule si le ressort est trop court) | 4 à 15 |
| Descente sous MP-014 | 92 mm | 75 à 115 |
| Jeu de glissement par côté | 0,2 mm | 0,1 à 0,4 |

## Impression

PETG (ou PLA pour un essai), couche 0,2 mm, 4 parois, 20 % (corps) ou 40 % de remplissage, **sans support**, ≈ 154 g pour le tout. Corps et coulisseau debout, chapeau à l'envers. Imprimer d'abord le **coulisseau** seul pour essayer le feutre dedans.

L'imprimante est une **MK3S** (et non une MK4) : les G-code MK4 ont été retirés. Le 3MF ne contient que les pièces, à trancher avec le profil MK3S. Compter plus de 7 h avec les réglages ci-dessus.

## Visserie

4 × M6×20 + rondelles (corps sur MP-014), 2 × M3×12 (chapeau), 1 × M4×14 + écrou M4 (serrage du feutre). Ces références sont dans la BOM JLCMC.

⚠️ Pas de M6 plus longue que 20 mm : la vis entre de ≈ 7,4 mm dans les 8 mm de MP-014 et les patins Z sont juste derrière.

## Montage

1. Glisser l'écrou M4 par l'intérieur du tube et le tirer dans son logement avec la vis.
2. Poser le coulisseau dans le corps. Il doit descendre tout seul ; sinon poncer légèrement ou augmenter le jeu.
3. Mettre un ressort dans un des deux trous (deux ressorts pour appuyer plus).
4. Visser le chapeau, sans forcer.
5. Visser le corps sur les deux rangées de trous du bas de MP-014.
6. Glisser le feutre, pointe à ≈ 30 mm sous le corps, et serrer la vis M4 juste assez.

## Utilisation

Mettre le zéro Z quand la pointe touche le papier, dessiner à **Z = −2**, remonter à **Z = +5** entre deux traits. Ne pas descendre au-delà de la course du ressort.

## Ce qui a été contrôlé (sur le modèle)

- Trous relevés sur `MP014_Spindle_Mounting_Plate.step` : 95 mm × pas de 35 mm, premier rang à 9 mm du bas. Les deux bandes en relief de 0,8 mm sont dégagées.
- MP-016 (sous le chariot) reste ≈ 2 mm derrière la face de MP-014 : le corps passe devant.
- Hauteur : pointe à 122 mm sous MP-014. D'après le modèle 3D de la machine (PR #47), MP-014 descend à ≈ 127 mm au-dessus des profilés à plat. **Il faut donc une planche d'au moins ≈ 15 mm** sur la machine pour que la pointe appuie. À vérifier sur la machine réelle.
- Coulissement sur toute la course sans collision, et construction sans erreur pour des feutres de 8, 10, 12, 15 et 18 mm.
- Aucun support nécessaire, paroi la plus fine 1,2 mm.

À essayer : le jeu réel du coulisseau. Avec 0,2 mm par côté, la pointe peut bouger de quelques dixièmes de millimètre quand le trait change de sens (≈ 0,4 mm au pire, calculé).
