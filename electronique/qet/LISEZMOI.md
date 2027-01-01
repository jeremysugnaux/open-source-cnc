# Schéma de l'armoire dans QElectroTech

`armoire_CNC.qet` est le schéma électrique de l'armoire au format QElectroTech (projet de 12 folios, en français, rév. H). Il reprend le schéma rév. F (`../schema_armoire_CNC.svg`, coffret Schneider S3D 600×500, sélecteur broche S3) et la liste d'achat v2 (`../../achats/liste_achat_v2.md`), avec les mêmes repères que le plan d'implantation.

## Rév. P : arrêt d'urgence à part (1er janvier 2027)

S0 quitte le pupitre et va dans son boîtier jaune, câble **W7** (5×0,34). Le fil 1 de W5 arrive maintenant après l'AU, les fils 4 et 5 sont réservés à un 2e AU, la LED H4 est alimentée après l'AU. Folios 1, 2, 5, 9, 10, 11 et 12. Branchement illustré et tests : [`../arret_urgence_separe/`](../arret_urgence_separe/README.md). Les lettres O et J ne sont pas utilisées (O se confond avec 0, J = option prises).

## Repérage des fils sur place (20 décembre 2026)

Sur les fils et dans le carnet de câblage, l'apostrophe est remplacée par un K (« après K1 ») : **LK = L'** et **NK = N'** (départs de K1 vers G1 et U1). Le schéma garde les noms L' et N'. Câblage retenu : K1:2 et K1:4 alimentent G1 et U1 en direct, deux fils par borne avec embouts doubles (pas de bornier L'/N' sur X1).

## Lisibilité de tous les folios (14 décembre 2026)

Contrôle visuel des 10 folios exportés (zoom par zones) : plus de croisement entre +24 V et 0 V, plus de texte coupé ou superposé.

- **Folio 6** : +24 V et 0 V de la PiBot redessinés sans croisement (0 V à gauche, +24 V à droite, GND de la PiBot repris au bout du 0 V des capteurs). Textes des capteurs sur deux lignes à côté du symbole, renvois AU/GND décalés de leur fil, numéros de pont « +24 » retirés des ponts.
- **Folio 4** : bornier X3 réordonné (+24 : X3:10, 1, 2 ; 0 V : X3:11, 12, 20), E1 et G3 dessinés en échelle sous les renvois : aucun fil ne traverse un autre potentiel. G3 : −Vin en haut, +Vin en bas.
- **Folios 3 et 5** : repère K1 des contacts écrit à côté de la référence croisée (5-G2), qui se superposait au repère. Textes Terre, Q0, Marche, « 0 V bobines » dégagés des fils.
- **Folios 7, 8, 10** : numéros X.GND des ponts PUL-/DIR-/ENA- retirés, renvois de commande broche remontés au-dessus de S3, désignations raccourcies dans la nomenclature.
- **Folio 2 (synthèse)** : 24 V réorganisé (E1, Pi, capteurs sans croisement), K1 A1-A2 ne croise plus L' N'. Restent deux croisements sans point de jonction entre la ligne violette de commande broche ou des axes et les lignes orange 36 V : normal pour un schéma-bloc, rien n'est relié.

## Relecture complète (14 décembre 2026, 3e passe)

Relecture indépendante de tout le schéma et de la revue Gemini, avec le [brochage officiel de la PiBot V5.88 Ultra](https://wiki.pibot.com/doku.php?id=pibot_cnc_laser_series:v588_ultra:pinout_reference:start), maintenant publié.

**Corrigé (folios 1, 5, 6, 7)** : d'après le wiki PiBot, les entrées sont optocouplées « pull-low » : un contact ou un capteur **NPN** tire l'entrée vers **GND**. Il n'y a pas de borne « COM » isolée. Le palpeur B7, l'AU (S0 21-22 + K1 23-24) et S3-2 sont donc reliés à **GND IN** (0 V) et non plus à une borne « COM » qui n'était reliée à rien d'autre. Ajoutés en notes : capteurs B1…B6 obligatoirement NPN (PNP non compatible), cavalier **SW-VCC** à droite (Vmot-Main 24 V), cavalier **VDD** des sorties drivers sur **5 V** (3,3 V par défaut), sortie relais = carte relais du kit, 0–10 V = GPIO.6 / GND.

Aucun composant changé. Les autres remarques (calibre C14, filtre, dégagement VFD, etc.) sont dans le compte rendu de la relecture, à décider par jéjé.

## Lisibilité du folio 3 (14 décembre 2026)

Sous K1, les départs L' et N' (vers G1 et U1) étaient tracés sur le même trait horizontal : on aurait dit un court-circuit L-N. Ce n'était qu'un défaut de dessin : le contrôle du fichier confirme que L' et N' sont deux potentiels séparés. Maintenant, L' part à gauche et N' à droite, sans aucun croisement. Même défaut et même correction pour les ponts X1:L1 → L2 (tracé par le haut) et X1:N1 → N2 (tracé par le bas). Synthèse : le PE va de X0 directement à la barre PE de X1, et ne passe plus par Q0.

## Thermostat du ventilateur (14 décembre 2026)

Commandé par jéjé : **B8** TRU COMPONENTS TC-NTL42-F01-NO (Conrad 3594056, 5.70 CHF), contact **NO** qui se ferme quand ça chauffe, réglé vers 35 °C. Folio 4 : X3:10 (+24) → B8 → E1 (potentiel **+24T**), retour E1 → X3:20. Ajouté à la nomenclature, au bornier, à la synthèse, au plan d'implantation (rail 1, en haut du coffret), au schéma SVG et à la liste v2.

## Contrôle du 14 décembre 2026 (2e passe)

Contrôle du XML par script (toutes les liaisons, renvois, références croisées) et visuel dans QElectroTech 0.90.

**OK** : aucun fil vers une borne inexistante, aucun renvoi de folio orphelin, bobine K1 liée à ses 3 contacts (pôles, 022.33 13-14 et 23-24). Seules bornes libres : X1:PE1 côté bas et X1:PE9 (réserve), normal. Conforme à la rév. F : S3-1 en série dans FOR, S3-2 sur IN9, S0 21-22 + K1 23-24 entre IN8 et COM, auto-maintien par 022.33 13-14, G2 avant K1, G1 et U1 après K1. Pas de court-circuit entre +24, 0 V, +36 et 0 V 36 ; 0 V 24 V relié au PE en un seul point (X3:11 → X1:PE8). Calibres cohérents entre folios (X0 C14 10 A, Q0 20 A, F1 C10, fils 1,5 mm² / 0,75 mm²) ; renvois et numéros de folio justes.

**Corrigé** :
- Raspberry Pi **A2**, convertisseur **G3** DDR-15G-5 et traversée RJ45 **X4** ajoutés au folio 4 (achetés, au plan d'implantation, mais absents du schéma). G3 sur X3:10 / X3:20 avec le ventilateur (embouts doubles), USB A2 → A1 (renvoi vers le folio 6), aussi dans la synthèse.
- Numéros de fils par potentiel partout : plus de « pont », BN/BU/BK ni fils sans numéro (IN1…IN9, COM, X.STEP…). Potentiels séparés par un organe = numéros différents : L0/N0 avant Q0, L01/N01 entre Q0 et F1, L/N après F1, L'/N' après K1 ; FOR1 (relais PiBot → S3-1) et FOR (S3-1 → variateur).
- Nomenclature : colonne Qté, câbles numérotés W1 (commande VFD), W2 (broche), W3 (alim moteurs), W4 (signaux) au lieu de « W » ; W1 manquait.
- Folio 4 : bornier X3 décrit « rouge = +24 » alors que le folio 9 dit « pas de borniers rouges » ; texte qui sortait du cadre. Folios 2, 6, 8 : textes superposés déplacés.

**Proposé, pas fait** (choix à valider) :
1. **F1 → Q1** : selon la CEI 81346-2:2019 et l'usage français, un disjoncteur est repéré Q (F = fusible). Touche aussi l'implantation et les listes.
2. **Couleurs 24 V** : l'EN 60204-1 recommande le bleu foncé pour la commande en courant continu et réserve le noir à la puissance. Le rouge (+24) / noir (0 V) est admis s'il est documenté (c'est le cas au folio 1) ; à changer seulement si le fil n'est pas encore acheté.
3. **U1** variateur : la CEI 81346-2:2019 dirait T (convertisseur) ; U (ancienne CEI 60750) reste très courant. Garder.
4. S0 (2 contacts) et S3 (2 contacts) sont dessinés comme deux symboles « maître » de même repère : QElectroTech n'a pas de symbole esclave pour ces boutons, donc pas de référence croisée automatique entre eux. Repères justes, rien à corriger.
5. `../schema_armoire_CNC.svg` (rév. F) n'a pas non plus A2 / G3 / X4.

## Mise à jour du 14 décembre 2026

Ajout des points à vérifier notés le 13 décembre (schéma inchangé, seulement des notes) :

- **Folio 1** (points 7 à 10) et **folio 3** : l'embase X0 C14 10 A, le cordon T12 et F1 C10 suffisent seulement si le variateur ne tire pas plus de 10 A. Lire le courant d'entrée sur la plaque du VFD 2,2 kW. S'il dépasse 10 A : embase C20 16 A, F1 C16 et prise 16 A (T23/T25).
- **Folio 5** : K1 Finder 22.32.0.024.4320 a une bobine AC/DC, alimentée ici en 24 V DC. Pas de pont redresseur externe ; une diode seulement si la fiche Finder indique une bobine DC pure.
- **Folio 6** : l'AU est un contact NF (S0 21-22 + K1 23-24). (Corrigé en rév. H : PAS de `:low`, voir plus bas.) La coupure de puissance reste faite par K1. S3-2 → `safety_door_pin` : tester à vide (pause puis redémarrage de la broche par FluidNC) avant le premier usinage.

## Ouvrir le fichier

1. Télécharger `armoire_CNC.qet` (sur GitHub : ouvrir le fichier, puis bouton « Download raw file »).
2. Le copier dans le dossier du projet CNC sur l'ordinateur (n'importe quel dossier : le fichier contient tous ses symboles).
3. Dans QElectroTech : **Fichier > Ouvrir** (Ctrl+O), choisir `armoire_CNC.qet`.
4. Les folios apparaissent à gauche dans « Projets » et en onglets. Double-cliquer sur un folio pour l'afficher.
5. Pour sauver les modifications : **Fichier > Enregistrer**. Pour une image ou un PDF : **Fichier > Exporter** ou **Fichier > Exporter en PDF**.

Testé avec QElectroTech 0.90 (Linux) le 14 décembre 2026 : le fichier s'ouvre sans erreur, les 10 folios s'affichent et s'exportent (images et PDF dans `apercu/`). Les versions plus récentes (0.100…) ouvrent les fichiers 0.90.

## Contenu

| Folio | Contenu |
|---|---|
| 1 | Page de garde, sommaire, points à vérifier, sécurité |
| 2 | **Synthèse** : vue d'ensemble de toute l'armoire sur une page (blocs et liaisons : 230 V, alims, AU/K1, PiBot, moteurs, broche) |
| 3 | Puissance 230 V : câble secteur fixe (X0), Q0, F1, bornier X1, contacteur K1, terre PE1…PE9 |
| 4 | Alimentations G2 24 V (avant K1), G1 36 V (après K1), bornier X3, ventilateur E1 |
| 5 | Commande 24 V : arrêt d'urgence S0 (11-12), Arrêt S2, Marche S1, auto-maintien par le bloc 022.33 de K1 (13-14), bobine K1 ; S0 21-22 + K1 23-24 vers la PiBot |
| 6 | PiBot A1 : alimentation et entrées, capteurs B1…B4, palpeur B7, entrée AU, Pause et Play ; **sortie broche** (RELAIS NO/COM, 0-10V, GND) avec renvois vers U1 au folio 8 |
| 7 | PiBot A1 : sorties drivers, moteurs M2…M5 (iCL57-23), bornier X2 |
| 8 | Variateur U1, broche M1 ; commande X4, COM, VL1 arrivant de la PiBot (renvois du folio 6, câble W1) |
| 9 | Liste des bornes X1, X2, X3 |
| 10 | Bouton Pause S5, bouton Play S4 et sa LED H4, extrait de `config.yaml` |
| 11 | Nomenclature |
| 12 | Câble du pupitre W5 fil par fil (12 fils), alarmes des moteurs (X7 → IN10) |

Les renvois entre folios (petites flèches) sont liés : QElectroTech affiche le folio et la case de l'autre bout (ex. « 3-B2 »). La bobine K1 est liée à ses contacts (pôles et bloc 022.33) (références croisées).

## Limites (à lire)

- **Brochage PiBot V5.88 Ultra** : les noms IN1…IN9, GND IN, RELAIS NO/COM, 0-10V, X STEP… sont des noms logiques, pas la sérigraphie de la carte. Entrées pull-low (NPN ou contact vers GND), cavaliers SW-VCC et VDD : voir le wiki PiBot (pinout reference) avant de câbler.
- **Variateur** : bornes X4, COM, VL1 et réglages P10, P11, P65 du Vevor AT1-2200X ; modèle à confirmer sur l'étiquette.
- **Capteurs** IWF12-04NO-L22 : NPN ou PNP à vérifier ; le symbole utilisé est un capteur inductif 3 fils générique.
- **iCL57-23** : entrées 5 V seulement ; ENA non branché ; sens de ALM à tester.
- **Symboles standard** de la collection QElectroTech pour Q0, F1, K1, S0, S1, S2, S3, bornes, terre, broche, ventilateur, capteurs et renvois. Les appareils sans symbole adapté (câble secteur, alimentations Mean Well, variateur, PiBot, iCL57-23) sont dessinés comme des rectangles avec leurs bornes nommées.
- F1 est dessiné avec le symbole 2 pôles de la collection ; le disjoncteur réel est un 1P+N.
- Les tableaux des folios 8 et 9 sont du texte simple (pas les tableaux automatiques de QElectroTech) : à mettre à jour à la main si le schéma change.
- Schéma de principe, non certifié : tout le 230 V doit être contrôlé par un électricien avant la première mise sous tension.

## Régénérer le fichier

`../sources/qet/build.py` produit le fichier (`qetlib.py` écrit le XML et embarque les symboles de la collection installée) :

```
python3 electronique/sources/qet/build.py electronique/qet/armoire_CNC.qet
```

Il faut QElectroTech installé (la collection est lue dans `/usr/share/qelectrotech/elements`, ou dans le dossier donné par la variable `QET_COLL`). Si le fichier est modifié à la main dans QElectroTech, ne plus le régénérer (les modifications seraient perdues).

## Options du 14 déc. 2026 (folio 10)

Nouveau folio 10 « Raspberry Pi A2 » : le Pi quitte le folio 4. G3 y arrive par deux renvois, +5 V et 0 V. La nomenclature passe au folio 11.
Dessiné en pointillés, à monter plus tard :
- **S4** : bouton « Arrêt Pi », XB5AW36B5. Son contact est entre GPIO3 et GND, sur le circuit 3,3 V. **H4** est la LED 24 V intégrée au bouton.
- **K2** : relais statique slim LCTC SSR-41FDD sur socle rail DIN 41F-1Z-DD (AliExpress 1005008875081250, ≈ 3–7 CHF ; bornes A3+/A4− commande, A2+/A1− sortie), commandé par GPIO17. Le Crydom DRA1-MPDCD3 (Conrad, 77.95) reste l'alternative. **R1** (2,2 kΩ 1 W) n'est à ajouter que si la LED luit faiblement quand K2 est ouvert.
- **X3:21 / X3:22** : 2 bornes en plus.
- **X5** : traversée USB vers le Pi.

X4 (RJ45 Neutrik NE8FDX-P6) est ferme. Script et installation de la LED d'état : `electronique/raspberry_pi/`.

## Rév. G du 20 déc. 2026 : abandonnée

Elle mettait un mini PC (Shuttle DL40N) à la place du Raspberry Pi. jéjé y a renoncé le 22 déc. (PR #51, non fusionnée).

## Rév. H du 22 déc. 2026 : relecture

- **Folio 3, 4** : G2 (Mean Well HDR-60) est de classe II, sans borne de terre. PE2 et PE9 sont libres.
- **Folio 5** : K1 a une varistance intégrée ([fiche Finder](https://cdn.findernet.com/app/uploads/IB2232EN.pdf)) : ni diode ni pont redresseur. Les boutons sont dans le pupitre.
- **Folio 6** : l'AU et S3-2 sont fermés en marche, donc l'entrée PiBot est basse quand tout va bien : **pas de `:low`** dans FluidNC (l'ancienne note disait l'inverse). `:low` est pour un contact qui se ferme quand il agit. IN10 reçoit l'alarme des moteurs (`fault_pin`).
- **Folio 7** : sortie ALM des quatre iCL57 câblée. Câble W4 en 5 × 0,34 : ALM- partage le GND avec PUL-, DIR- et ENA- (changé en rév. L). Un moteur en défaut se met en roue libre ; sur Y, l'autre moteur mettrait le portique de travers.
- **Folio 8** : Vevor à la place du Huanyang, bornes et réglages de l'AT1-2200X ([notice](https://images.thdstatic.com/catalog/pdfImages/ef/ef937054-ec86-5557-9ccb-ccc21d8b8078.pdf)). **Le modèle reste à confirmer sur l'étiquette.**
- **Folio 12 (nouveau)** : câble du pupitre W5 fil par fil, et bornier X7 des alarmes. La notice iCL57 ne dit pas si ALM est ouvert ou fermé au repos : test et câblage dans les deux cas.
- À surveiller : l'entrée PiBot tire ≈ 10 mA (≈ 0,25 W), sous la charge minimale du bloc Finder 022.33 (1 W). En cas de fausses alarmes AU : 470 Ω 3 W entre +24 et IN8.
- Pas mis à jour : `../schema_armoire_CNC.svg` (rév. F) et le plan d'implantation (boutons encore sur le flanc, X7 sur le rail 4 à ajouter).

## Rév. I du 22 déc. 2026 : retour du Raspberry Pi, sans mini PC

- **Folio 3** : X1:L3 / X1:N3 et l'alim G4 supprimées. X1 revient à 13 bornes.
- **Folio 4** : G3 (DDR-15G-5, 24 V → 5 V) revient sur X3:10 / X3:20.
- **Folio 10** : Raspberry Pi A2, réseau vers X4. Le bouton bleu **S4** n'est plus une option : appui court = allumer, appui de 3 s = éteindre (GPIO3). K2 allume sa LED 24 V (GPIO17). La diode V1 et les traversées USB X5 et HDMI X6 sont supprimées. Installation : `../raspberry_pi/`.
- **Folio 12** : les fils 10 et 11 du pupitre vont au Pi (broches 5 et 6).

## Rév. K du 22 déc. 2026 : bouton Pause / Reprise S5

- **Folio 10** : S5 (Schneider XB5AA115, blanc, à rappel, 1 NO) entre **GPIO27 (broche 13)** et le GND du Pi. GPIO17 est déjà pris par la LED de S4.
- **Folio 12** : fil 13 du câble W5 = GPIO27. Le GND passe par un pont S4:14 → S5:14 dans le pupitre. Restent 4 fils de réserve (14 à 17).
- Appui court = pause, appui de 1 s = reprendre, géré par l'interface du Pi. Si le Pi est planté, S5 ne fait rien : **ce n'est pas un arrêt d'urgence**.
- La boîte du pupitre (5 ou 6 trous) n'est pas encore choisie.
- La lettre J est sautée : elle désigne l'option « prises », non retenue.

## Rév. L du 24 déc. 2026 : alarmes moteurs en série, ENA non branché

- **Folio 7** : câble W4 identique sur les 4 moteurs : PUL+, DIR+, GND (sur PUL-, avec un pont PUL- → DIR-), ALM+, ALM-. ENA+ et ENA- ne sont pas branchés : le moteur est toujours actif, on le relâche en coupant le 36 V.
- **Folio 12** : alarmes en série sur X7 : IN10 → X → Y1 → Y2 → Z → GND IN, sans pont. `fault_pin` sans `:low`. Un fil coupé donne aussi l'alarme.
- La notice iCL ne dit pas si ALM est fermé ou ouvert au repos. La [notice du CL57](https://www.steppermotor.fr/images/upload/File/CL57.pdf), de la même famille, dit basse impédance en marche normale : fermé est donc probable, pas prouvé. **Tester un moteur au multimètre (test diode) avant de relier X7.** S'il est ouvert au repos : variante en parallèle, tableau de droite du folio 12, `fault_pin` avec `:low`. Le câblage côté moteur ne change pas.
- Les **4 bornes** de X7 suffisent dans les deux cas. En série, ALM- du moteur Z va directement au GND IN de la PiBot. En parallèle, il faut 2 ponts et 2 embouts doubles.
- **Chute de tension (calculée, pas mesurée)** : chaque entrée PiBot a 2,2 kΩ en série ([wiki](https://wiki.pibot.com/doku.php?id=pibot_cnc_laser_series:v588_ultra:pinout_reference:start)). Avec 1,2 V perdus par sortie (hypothèse prudente, la notice ne donne pas la valeur), il reste (24 - 1,2 - 4,8) / 2,2 kΩ ≈ 8 mA, contre ≈ 10 mA sans rien. C'est largement assez, **si le cavalier SW-VCC est sur Vmot-Main (24 V)**. Sur 5 V, l'entrée pourrait ne rien lire.
- En série, l'alarme est aussi active tant que le 36 V est coupé : voir `../commande_marche_arret.md`.

## Rév. M du 24 déc. 2026 : arrivée 230 V par câble fixe

- **Folio 3** : X0 n'est plus une embase C14, mais une rallonge T12 10 A coupée. On garde le côté avec la **fiche mâle**. Le câble entre par un presse-étoupe et va sans intermédiaire à Q0 (brun, bleu) et à X1:PE1 (vert-jaune).
- Laisser le vert-jaune plus long que les deux autres dans l'armoire, mettre des embouts, et vérifier que le presse-étoupe serre bien la gaine.
- **À lire sur la gaine avant de couper** : 3G1 mm² au minimum (F1 est un C10), 3G1,5 convient aussi, 0,75 non. Diamètre donné par jéjé le 25 déc. : 7 mm, donc presse-étoupe M16 (serrage 5–10 mm). Les fils internes de l'armoire restent en 1,5 mm².
- Les limites ne changent pas : fiche T12 et F1 C10 = 10 A pour toute la machine. Tout le 230 V est à contrôler par un électricien avant la première mise sous tension.
- L'embase C14 et le cordon T12 → C13, déjà achetés, ne servent plus.
- **G1** : le schéma indiquait la XDR-240E-36, mais la commande Conrad payée contient la **XDR-480E-36** (36 V, 13,3 A). Corrigé aux folios 2, 4 et 11, le câblage ne change pas.

## Rév. N du 24 déc. 2026 : sans Raspberry Pi, Pause et Play sur la PiBot

La **rév. N est la version à câbler**. L'interface FigUI est dans la PiBot, le laptop s'y connecte en Wi-Fi.

- **Retirés** : Raspberry Pi A2, alim G3 (DDR-15G-5), relais K2, résistance R1, traversée RJ45 X4. La PiBot n'a pas de prise réseau, X4 ne sert donc plus à rien. X5 (USB) n'était plus au schéma depuis la rév. I. Leur place dans l'armoire reste libre.
- **Folio 6** : B5 et B6 ne sont pas montés. IN5 et IN6 vont aux boutons. X3:8, 9, 18 et 19 sont libres.
- **Folio 10** : S5 blanc = Pause (IN5), S4 bleu = Play (IN6), contacts NO vers GND IN. La LED H4 est entre le +24 V et `io.5-MOS-GND`, sortie 24 V de la PiBot qui commute le **côté 0 V** ([wiki](https://wiki.pibot.com/doku.php?id=pibot_cnc_laser_series:v588_ultra:pinout_reference:start)). Elle s'allume en pause.
- **Folio 12** : fil 7 = 0 V vers GND IN (il allait à X3:22), fil 10 = IN5, fil 11 = IN6, fil 12 = LED, fil 13 en réserve. X3:21 et X3:22 disparaissent.
- La sortie io.5 était prévue pour le micro-brouillard (M8). S'il vient un jour, il faudra déplacer la LED ou ajouter un relais.
- **L'antenne Wi-Fi au toit devient obligatoire**, car le coffret en acier bloque le Wi-Fi.
- **Secours USB** : le laptop se branche sur le port CP2102 de la PiBot, armoire ouverte, donc Q0 sur OFF et 5 min d'attente. Si le Wi-Fi décroche souvent, une traversée USB sur le flanc évitera d'ouvrir (Neutrik NAUSB-W, même trou Ø 24 que X4). Rien à acheter avant les essais.
- Numéros GPIO, réglages FluidNC et limites : `../commande_marche_arret.md`.
