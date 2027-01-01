# Vérification de la broche avant commande (1er janv. 2027)

Kit visé : [eBay.de 117203072284](https://www.ebay.de/itm/117203072284), vendeur Powace, broche carrée RATTM 2,2 kW à air, ER20, avec variateur Huanyang HY. Rien n'est commandé et le vendeur n'a pas été contacté.

**Verdict : bon à commander.** Elle convient aussi, sur le papier, pour un magasin d'outils RapidChange plus tard.

## 1. Marche arrière

- Le variateur l'accepte : touche REV en façade, borne REV, et paramètre PD023 = 1 (marche arrière permise) d'usine selon la [notice HY](https://forum.makerforums.info/uploads/short-url/pSNiL9jCRuu61cwBkEpQGZ1xNGd.pdf).
- La broche : moteur triphasé, donc les deux sens sont possibles. L'annonce ne parle pas de la marche arrière de la broche. **Ne jamais usiner en marche arrière** : l'écrou ER20 (pas à droite) peut se desserrer. L'utiliser seulement pour le changement d'outil.
- FluidNC 4.0.3 (lu dans le code) : M4 est accepté avec `10V:` (`forward_pin`, `reverse_pin`) et avec `Huanyang:` en RS485.
- PiBot V5.88 (schéma officiel) : GPIO.7 = avant, sortie Out1 ; GPIO.8 = arrière, sortie Out2 ; GPIO.6 = 0-10 V. La carte a aussi une sortie RS485.
- **À revoir au câblage :** S3 coupe aujourd'hui seulement le fil FOR. Avec un fil REV, S3 doit couper le commun (DCM) des deux. En RS485, l'ordre de marche ne passe plus par FOR : il faut une autre coupure matérielle, à étudier avant de câbler.

## 2. Changement d'outil RapidChange

| Point | Besoin | Notre cas |
|---|---|---|
| Écrou | hexagonal ER20 type A | photo de l'annonce : écrou hexagonal gravé ER20 A |
| Sens | avant et arrière | oui |
| Vitesse | 1 800 tr/min (serrer), 2 100 (desserrer), 2 500 max | oui, après réglage du variateur |
| Couple de la broche | sans importance : c'est l'inertie qui serre | oui |
| Variateur | le fabricant recommande la série Huanyang HY | oui |
| Logiciel | macros FluidNC fournies, PiBot citée | oui |
| Hauteur | 90 mm libres sous l'écrou, 50 mm de descente au moins | ≈ 145 mm entre écrou et martyr, course 120 (modèle 3D, à mesurer) |
| Place | 60 mm de large, 218 à 275 mm de long (4 outils) | bande libre ≈ 175 mm devant le martyr |
| Précision | 0,2 mm entre broche et logement | à vérifier sur la machine |
| Avance Z | 1 500 à 2 000 mm/min | config actuelle 1 000 : à augmenter et à essayer |

- **Piège :** le vendeur conseille PD011 = 150 Hz, soit 9 000 tr/min minimum. Avec ce réglage, M3 S1800 tournerait à 9 000 et casserait le magasin. RapidChange demande PD011 = 0 et PD073 = 0. Ensuite, c'est le programme qui doit éviter l'usinage long sous ≈ 8 000 tr/min (refroidissement).
- Hauteur : avec une fraise qui sort de 50 mm, il reste ≈ 95 mm sous la pointe. C'est juste. Poser le magasin sur la base MDF, 12 mm plus bas que le martyr, aide.
- Prix relevé : magasin linéaire sans électronique 400 USD (4 outils), 500 (6), 600 (8). Suppléments détection et capot non relevés. À ajouter : port et TVA 8,1 %, un écrou et une pince par outil, un capteur de longueur d'outil. Livraison en Suisse : pas confirmée sur le site.
- Sources : [broches et variateurs](https://docs.rapidchangeatc.com/general/spindles-vfds/), [magasins](https://docs.rapidchangeatc.com/general/linear-magazines/), [FluidNC](https://docs.rapidchangeatc.com/fluidnc-automatic-tool-change/), [FAQ](https://rapidchangeatc.com/faq/), [boutique](https://rapidchangeatc.com/shop/).

## 3. Montage

- Plan du vendeur : 2 × 4 trous, pas 35 mm coté. L'entraxe des rangées n'est pas coté, mais le dessin est à l'échelle : mesuré à l'image, il donne **95 mm**. Colle avec MP-014.
- Corps 80 × 75, semelle 110 × 165, épaisseur 12. Diamètre des trous et poids non donnés (≈ 5 kg estimés).
- Vis : M6×20 si la semelle fait bien 12 mm (≈ 6,4 mm de prise dans MP-014, épaisse de 8). **Pas de M6×25** : elles dépasseraient d'environ 3 mm derrière, près des patins. Mesurer la semelle à la réception.
- Variateur : l'annonce donne deux tailles, 125 × 171 × 164 et 147 × 124 × 170. La première prend la place du Vevor prévu (125 × 186 × 126) en étant 38 mm plus profonde ; la profondeur reste bonne (≈ 50 mm libres calculés pour 170). Avec 147 de large, il reste ≈ 8 mm entre le bord de la plaque et la goulotte : juste. Ne percer la plaque alu support qu'après réception.

## 4. Électricité

- Broche 6 A, variateur 10 A en sortie. En entrée 230 V, calcul à pleine puissance : ≈ 13 A pour la broche seule (facteur de puissance 0,65 supposé), plus les alimentations.
- La prise T12, le câble et F1 (C10) sont limités à 10 A. Ils vont pour l'usage normal (≈ 1 kW utile à la fraise), **pas pour 2,2 kW continus**. F1 protège le câble et coupera en cas d'excès.
- Ne pas monter F1 à 16 A sans changer prise et câble (électricien). Régler le courant moteur du variateur (PD142) à 6 A.

## 5. Achat

- 297,28 EUR + 8,65 EUR de port, 3 pièces en stock, livraison annoncée du 7 au 12 janvier à 1066.
- Total estimé **255 à 305 CHF**, selon que la TVA allemande est retirée ou non. eBay encaisse la TVA suisse ; le montant exact s'affiche avant de payer.
- Dans le colis : broche, variateur, câble de rallonge, notice en anglais. **Pinces ER20 pas listées** : compter un jeu en plus.
- Retour 30 jours, à la charge de l'acheteur. Un logo « 3 ans de garantie » est sur la photo, sans conditions écrites dans le texte.
