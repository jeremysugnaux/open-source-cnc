# Checklist finale : est-ce qu'on a tout ? (6 déc. 2026)

Dernier tour avant de construire et de mettre en route la CNC. Sources : manuel de l'auteur (`Docs/CNC Assembly Manual - V1.0.pdf`, §2.1 outils, annexe A couples / frein-filet / graisse), BOM JLCMC commandée, `achats/liste_achat_v2.md`, `electronique/controle_armoire.md` et `electronique/dimensions_composants.md` (PR #7 et #8).

**Légende** : ✅ commandé / acquis · ❌ pas encore commandé · 🕓 à commander plus tard (longueur à mesurer) · 🛒 à acheter · ❓ à vérifier (peut-être déjà à l'atelier ou déjà dans un panier) · 🔧 outil probablement déjà là (à cocher).
Prix = **estimations prudentes** en CHF (magasin suisse type Jumbo / Bauhaus / Conrad / Galaxus), pas des devis. Fourchette large quand la qualité varie beaucoup.

---

## 1. INDISPENSABLE avant de commencer le montage mécanique

### Outils (manuel §2.1 « Essential Assembly Tools »)

| ☐ | Outil | Pourquoi / tailles | Est. |
|---|---|---|---|
| 🔧 | Clés Allen métriques **1,5 – 2 – 2,5 – 3 – 4 – 5 mm** (droites, + à bout sphérique en appoint) | CHC DIN 912 : M3 = 2,5 · M4 = 3 · M5 = 4 · M6 = 5. 1,5 / 2 pour les vis pointeau des écrous de blocage FK/FF12 et les vis de serrage des accouplements. Serrage final avec la clé droite (manuel). | 15–35 |
| 🔧 | Clés / embouts **Torx T10 – T20 – T25 – T30** | Vis fraisées GB/T 2673 (LC-TAU32) : M3 = T10, M5 = T25, M6 = T30 ; Torx M5×12 DIN 965 Conrad = T25. Contrôler à réception. | 15–30 |
| 🔧 | Clés plates / pipe **7, 8, 10 mm** | Écrous freinés M4 (7) et M5 (8), entretoises hexagonales M5×50 (8). | 15–40 |
| 🔧 | Tournevis plat + cruciforme, pince plate, pince coupante, maillet caoutchouc | Manuel. Maillet : mettre en place profilés et plaques sans marquer. | — |
| 🔧 | Pied à coulisse | Contrôle des cotes, position des rails, longueurs d'entretoises (L50 au lieu de 55, à contrôler au montage). | 20–40 |
| 🔧 | Mètre ruban ≥ 2 m + **règle acier 1 m** | Diagonales du bâti (≈ 1,3 m) et cotes de référence des rails Y (898 mm). | 15–35 |
| 🔧 | Équerre de menuisier/mécanicien (≥ 200 mm) | Équerrage des coins du bâti et du portique. | 15–40 |
| 🛒 | **Frein-filet démontable moyen** (Loctite 243 ou équivalent) | Obligatoire : vis de structure, paliers FK/FF, vis de la broche, supports de chaîne. | 12–18 |
| 🛒 | **Frein-filet faible** (Loctite 222 ou équivalent) | Vis M3 des rails, vis des patins, vis des accouplements. Jamais de 243 sur les M3 des rails (manuel A.2). | 12–18 |
| 🛒 | **Graisse lithium (ou lithium complexe) NLGI 1 ou 2, sans graphite ni MoS₂** | Rails et vis à billes avant toute mise en mouvement motorisée. Ex. du manuel : SKF LGMT 2, Mobilux EP 1/2, Shell Gadus S2 V220. Pas de graisse châssis auto « inconnue », pas de spray seul. Une cartouche ou un tube suffit pour des années. | 10–25 |
| 🛒 | Chiffons non pelucheux + nettoyant/dégraissant (isopropanol ou nettoyant frein) | Dégraisser filetages avant frein-filet (manuel A.2 étape 4), nettoyer rails et surfaces d'appui. | 8–15 |
| 🔧 | Ébavureur + lime douce | Arêtes des plaques JLCCNC et coupes de profilés (manuel : ébavurer avant montage). | 10–20 |
| 🛒 / 🔧 | **Tournevis ou clé dynamométrique petite plage ≈ 1–10 N·m** | Couples du manuel : M3 0,7–1,2 · M4 1,6–2,8 · M5 3,2–5,5 · M6 5,5–9,5 N·m. L'alu se foire vite : c'est l'outil qui protège les taraudages des plaques. Embouts 1/4" Allen + Torx. | 40–90 |

### Poste de travail

| ☐ | Élément | Note |
|---|---|---|
| ❓ | **Table de montage rigide ≥ 1 200 × 1 200 mm**, accessible des 4 côtés | Manuel §2.2. La machine fait ≈ 940 × 920 mm. Plateau qui ne vrille pas. |
| ❓ | Support final de la machine | Doit porter la machine sans vibrer ; place pour l'armoire (500 × 500 × 250), la chaîne, l'aspiration. |
| 🛒 | Boîtes / barquettes étiquetées pour la visserie | Manuel : « fasteners in labelled containers ». Un tri par étape (bâti, portique, X, Z) fait gagner des heures. |
| 🔧 | Bon éclairage + lampe frontale | Contrôle des surfaces de contact et des vis. |
| ❓ | Une 2e personne pour poser le portique | Manuel §2.2 et 2.3. |

### Pièces mécaniques (hors JLC) : état

| ☐ | Pièce | État |
|---|---|---|
| ✅ | JLCMC 56 lignes (profilés, vis à billes, rails, moteurs, capteurs IWF12 + supports, visserie avec marge, 6 × M6×10 fraisées supports chaîne, M6×25 de la broche) | Commandé 5 déc. |
| ✅ | JLCCNC 18 références de plaques (taraudages RH sur MP010/011/012/014) | Commandé 5 déc. |
| ✅ | Vis Torx M5×12 DIN 965 × 16 | Panier Conrad de jéjé. |
| ❓ | **Chaîne du portique Cloudray 18 × 37 R75, 1 m** | Dans le panier AliExpress : confirmer qu'il est bien passé. Entraxe des trous des embouts à vérifier (20 mm sur MP-017, sinon percer Ø 5,2). |
| ❓ | Entretoises M5 L50 (BOM) au lieu de 55 (manuel) | À contrôler au montage (jeu dans l'accouplement). |
| ✅ | Écrous en T en réserve | Manuel : glisser ≥ 4 écrous M5 de plus par rainure des 40 × 40 **avant** de monter les traverses (plateau martyr, brides, chaîne, carters plus tard). |

---

## 2. Pour un alignement précis (fortement conseillé pour l'alu, manuel §2.1 « Precision Alignment »)

Pas obligatoire pour monter, mais c'est ce qui fait la différence pour usiner de l'alu proprement. Peut s'acheter pendant le montage (l'alignement final vient après le pré-montage).

| ☐ | Outil | Usage | Est. |
|---|---|---|---|
| 🛒 | **Comparateur 0,01 mm + base magnétique** | Parallélisme des rails Y, équerrage du portique, alignement des vis à billes, perpendicularité broche (tramming). Base magnétique : tient sur les rails et patins acier. | 35–80 |
| 🛒 | Jeu de cales d'épaisseur (0,05–1 mm) | Jeux, calage. | 8–15 |
| ❓ | Règle de référence vérifiée / plan de référence | Rectitude. Une règle acier rectifiée 500 mm suffit pour commencer. | 30–80 |
| ❓ | Équerre de précision (mécanicien, 150–200 mm) | Équerrage portique / Z. | 25–60 |
| 🛒 | Niveau à bulle 40–60 cm | Pas dans le manuel, mais pratique pour poser le support final de niveau (évite de vriller le bâti). | 15–30 |

---

## 3. INDISPENSABLE pour l'armoire et le câblage (avant la mise sous tension)

### Outils électriques

| ☐ | Outil | Pourquoi | Est. |
|---|---|---|---|
| ✅ | Pince à sertir auto-réglable pour **embouts** + 1 200 embouts | Panier AliExpress. | — |
| 🛒 | **Pince à sertir pour cosses isolées (rouge / bleu / jaune)** | ⚠️ Différente de la pince à embouts : les cosses de l'assortiment Conrad TC-12888380 (fourches, œillets, cosses plates 4,8/6,3) et les œillets M6/M8 se sertissent avec une pince à mâchoires « cosses pré-isolées ». | 20–40 |
| 🛒 / 🔧 | Pince à dénuder automatique 0,2–6 mm² | Fils 0,25 (UNITRONIC) à 2,5 mm² ; dénudage net sans entailler les brins. | 15–30 |
| 🔧 | Couteau à câble / dégaineur rond | Retirer la gaine extérieure des câbles blindés sans couper la tresse. | 10–20 |
| 🔧 | **Multimètre** avec test de continuité (bip) | Repérage des fils, contrôle des 24 V / 36 V, continuité des terres. | 25–60 |
| 🔧 | Tournevis isolés (VDE) plats 2,5 / 3,5 / 5,5 + PH1 / PZ1 | Borniers PT2.5 (push-in : le plat 3,5 ouvre le ressort), Q0, K1, Finder, Mean Well, VFD. | 20–40 |
| 🔧 | Fer à souder + étain | Raccords queues XH du kit PiBot ↔ câbles blindés (prévu dans la liste). | — |
| 🛒 / 🔧 | Pistolet à air chaud (ou briquet en dépannage) | Gaine thermo (cosses 230 V de l'embase C14, raccords soudés). | 20–40 |
| 🔧 | Scie à métaux (+ ébavureur) | Couper le rail DIN (256 + 256 + 420) et la goulotte. | — |

### Outils pour percer et découper le coffret acier (Schneider S3D, tôle ≈ 1,5 mm)

Tout percer et découper **avant** de monter l'électronique (copeaux d'acier = courts-circuits). Protéger avec du ruban de masquage, tracer, pointer.

| ☐ | Outil | Découpes concernées (`dimensions_composants.md`) | Est. |
|---|---|---|---|
| 🛒 | **Foret étagé HSS 4–32 mm** (ou 4–22 + 20–30) | Ø 22,5 boutons Marche / Arrêt · Ø 10 Q0 · Ø 16,2 presse-étoupes M16 ×15 (plaque passe-câbles) · Ø 20,2 M20 CEM · Ø 6,5 traversée SMA antenne. Un seul outil pour presque tout. | 15–35 |
| ❓ | Emporte-pièce Ø 22,5 (option) | Trous de boutons parfaits, sans bavure. Le foret étagé suffit. | 25–50 |
| 🔧 | Forets HSS 3,5 / 4,2 / 6 / 8–10 mm + pointeau | 4 × Ø 4,2 sur carré 48 du Q0 · Ø 3,5 fixation ventilo/grille · Ø 4,2 rails DIN et goulotte sur la plaque · avant-trous dans les coins des découpes carrées. | 10–25 |
| 🛒 / 🔧 | **Scie sauteuse + lames métal fines** (ou grignoteuse) | Découpes 68 × 68 (ventilateur LV 80 et grille GV 80). | lames 8–15 |
| 🔧 | Limes plate et demi-ronde | Finir la découpe 27,5 × 19,9 de l'embase C14 (à encliqueter : ajuster juste) et les carrés 68 × 68. | — |
| 🛒 | Bombe de retouche zinc / peinture | Protéger les chants de tôle découpés contre la rouille (sauf sous les goujons de terre). | 8–15 |
| 🔧 | Perceuse (visseuse) + lunettes | — | — |

### Électronique et électricité : état

| ☐ | Élément | État / action |
|---|---|---|
| ❌🛒 | **PiBot V5.88 Ultra kit** (antenne, boîtier, relay board, câbles XH) | **Pas commandé.** 92.95 USD + ≈ 10 % import. C'est le cœur de la commande : sans lui, rien ne bouge. À commander en priorité (délai d'expédition). |
| ❌🛒 | **Broche 2,2 kW + VFD Huanyang** | **Pas décidée.** Reco : eBay.de, stock DE, ≈ 257–305 CHF livrés (`notes_broche.md`). Vérifier bride 8 × M6, 2 rangées à 95 mm, pas 35 mm (MP-014) avant d'acheter. |
| ✅ | Conrad : coffret S3D 500×500, alims XDR-240E-36 + HDR-60-24, K1, relais, boutons, AU Pizzato + 2e NF, Q0, 2 × C14, cordon T12→C13, ventilo + grille, fils 1,5 / 0,75, câble broche 4G1 5 m, 15 M16, cosses, petit matériel de terre, C10 ABB (livraison annoncée 20 janv.) | Panier de jéjé. Contrôler à réception (liste v2). |
| ❓ | **Presse-étoupe CEM M20 laiton** (câble broche) | jéjé pense l'avoir pris chez Conrad (HELU 905183, n° 1461325), la liste dit AliExpress. Vérifier qu'il y en a **un** et que la plage de serrage colle au Ø du câble 809 CY 4G1. |
| ❓ | Presse-étoupe du **boîtier AU Pizzato** | Vérifier le taraudage d'entrée à réception (M20 ou M16) et prendre l'assorti. |
| ❓ | Panier AliExpress : borniers PT2.5 gris/bleus/PE, couvercles, ponts, butées, pince à embouts, chaîne Cloudray, tresse de masse porte, colliers + embases, gaine tressée, repères de fils | Confirmer que la commande est passée. |
| ❓ | Panier Galaxus : rail DIN Delock 1 m + goulotte Delock 30 × 40 × 2 | Confirmer la commande. |
| ❓ | Visserie de fixation rails DIN / goulotte (M4 × 10 + écrous freinés, ou autoforeuses 4,2 × 13) | Bauhaus, ≈ 5 CHF. Pas vu dans un panier. |
| 🕓 | **Câbles de chaîne** UNITRONIC FD CY 5 × 0,34 (≈ 14 m, Conrad 609288) + ÖLFLEX FD 810 2 × 1 (≈ 15 m) | À mesurer machine montée (≈ 110 CHF). Ajouter à la mesure : AU déporté, palpeur plus tard. Sans eux pas de mise en route : à commander **dès que la mécanique est montée**. |
| ❓ | Rallonge d'antenne SMA du kit PiBot | Le coffret acier bloque le Wi-Fi : antenne à l'extérieur (traversée Ø 6,5 au toit). Vérifier que le kit a une rallonge assez longue, sinon ≈ 5–10 CHF. |
| ❓ | Carte microSD / câble USB-C données | Pour flasher et dialoguer avec la PiBot (selon le modèle, la config est sur la flash interne ; un câble USB-C **data**, pas seulement charge). |
| ❓ | Paramètres du VFD | Le manuel du VFD Huanyang : régler 400 Hz / 24 000 tr/min, tension, accélération, commande 0–10 V ou RS485. Récupérer le PDF chez le vendeur. |

### Contrôles avant la première mise sous tension

| ☐ | Contrôle |
|---|---|
| ☐ | Schéma rév. D imprimé et à jour (corrections listées dans `controle_armoire.md` faites après le choix du coffret) |
| ☐ | Chaque fil repéré aux deux bouts selon le schéma |
| ☐ | Continuité de terre au multimètre : coffret, porte (tresse), plaque de montage, VFD, alims, châssis de la machine (vert-jaune 2,5 mm²), blindages côté armoire |
| ☐ | Pas de court-circuit L–N, L–PE, N–PE, +24/0 V, +36/0 V (multimètre, hors tension) |
| ☐ | **Contrôle du câblage 230 V par un électricien** avant de brancher (mesure d'isolement et de terre : il a l'appareil). À prévoir tôt, c'est souvent ce qui fait attendre. |
| ☐ | Prise murale avec terre, sur un circuit protégé ; si le disjoncteur différentiel (FI 30 mA) déclenche au démarrage du VFD, en parler à l'électricien plutôt que de le contourner |
| ☐ | Première mise sous tension **sans** moteurs ni broche branchés : 24 V et 36 V au multimètre, puis PiBot, puis un moteur à la fois |
| ☐ | Arrêt d'urgence testé : coupe K1 (VFD + 36 V) et la PiBot voit l'alarme |
| ☐ | Graisse sur rails et vis à billes **avant** le premier mouvement motorisé (manuel A.3, 10 allers-retours à la main) |

---

## 4. Logiciels (gratuits, à préparer pendant les livraisons)

| ☐ | Logiciel | Rôle | Note |
|---|---|---|---|
| ☐ | **FluidNC** (ou grblHAL, la V5.88 Ultra accepte les deux) | Firmware de la PiBot | Flasher avec l'installateur web FluidNC (Chrome/Edge + câble USB-C). Partir de la `config.yaml` fournie par PiBot pour la V5.88, puis régler : pas/mm (pas de vis 5 mm, réglage micro-pas des iCL57 par DIP), sens des axes, 2 moteurs Y (gantry « ganged » avec équerrage auto si 2 capteurs Y), capteurs de fin de course / homing, sortie broche 0–10 V ou RS485, entrée AU. Garder une copie de la config dans ce dépôt. |
| ☐ | WebUI FluidNC (intégrée, par Wi-Fi) | Sender / pilotage | Rien à installer : navigateur sur PC ou tablette. Alternatives USB : UGS, CNCjs. |
| ☐ | **CAM** : Fusion (licence personnelle gratuite) ou FreeCAD (module CAM, libre) | Générer le G-code | Fusion perso : quelques limites (p. ex. déplacements rapides, nombre de documents actifs) à relire sur le site d'Autodesk ; post-processeur « grbl » / FluidNC. FreeCAD : sans limite, plus rude. Estlcam (payant, bon marché) est une 3e option simple. |
| ☐ | QElectroTech | Schéma de l'armoire | Déjà installé (fichier `electronique/qet/`, PR #9). |
| ☐ | Calculateur de vitesses de coupe (avance/vitesse) | Premiers essais alu | Les fabricants de fraises donnent des tableaux ; commencer prudemment. |

---

## 5. PLUS TARD (après les premiers mouvements, avant la première vraie pièce)

| ☐ | Élément | Est. |
|---|---|---|
| 🛒 | **Fraises** : 1–2 dents carbure pour l'alu (Ø 3 / 4 / 6), 2 dents pour le bois, une fraise à surfacer pour le plateau martyr | 40–100 |
| ❓ | **Pinces ER20** (jeu 1–13 mm) + clé d'écrou ER20 | Souvent livrées avec le kit broche : vérifier. Sinon 25–50. |
| 🛒 | **Plateau martyr** (MDF 19–25 mm ou panneau multiplis) + vis/inserts + écrous en T (déjà en réserve) | 30–60 |
| 🛒 | Bridage : brides, étau de fraisage 75–100 mm, butées | 40–120 |
| 🛒 | **Palpeur Z** (plaque de touche) + presse-étoupe M16 (prévu au schéma) | 15–40 |
| ❓ | Volant MPG / pendant PiBot | Option ; pratique pour le dégauchissage et le zéro pièce. |
| 🛒 | Aspiration : aspirateur d'atelier + sabot d'aspiration (dust shoe) pour broche carrée Ø 80 | 30–60 (sabot) |
| ❓ | Carters / caisson (copeaux, bruit) | Le manuel le recommande pour l'usage. |
| ❓ | Lubrification alu : pulvérisateur de micro-lubrification ou alcool / huile de coupe | 15–40 |

---

## 6. Petites choses qui simplifient la vie

| ☐ | Élément | Pourquoi | Est. |
|---|---|---|---|
| 🛒 | **Lunettes de protection** (plusieurs paires) + **casque anti-bruit** | Perçage du coffret, ébavurage, puis broche + fraise dans l'alu : très bruyant. | 20–40 |
| 🛒 | **Extincteur CO₂ 2 kg** (ou à poudre ABC) près de la machine et de l'armoire | Feu électrique / copeaux de bois chauds. Le CO₂ ne salit pas l'électronique. | 40–80 |
| 🔧 | Étiqueteuse (ou repères + marqueur indélébile fin) | Fils, borniers, câbles aux deux bouts, prises. | 25–50 |
| 🔧 | Ruban isolant + ruban de masquage + marqueur | Traçage des découpes, repérage provisoire. | 10 |
| ✅ | Colliers + embases à visser, gaine tressée | Dans le panier AliExpress. | — |
| 🛒 | Bande ou rampe LED 24 V sur le portique / au-dessus de la machine | Voir la fraise et la pièce ; peut se brancher sur le 24 V s'il reste de la marge (60 W). | 10–30 |
| 🔧 | Tige aimantée télescopique + aimant de ramassage | Vis et écrous en T tombés dans les profilés. | 10 |
| 🛒 | Gants nitrile | Graisse, frein-filet, dégraissant. | 8 |
| 🔧 | Soufflette / pinceau, aspirateur | Nettoyage — sans souffler dans les patins et écrous à billes (manuel). | — |
| ☐ | Imprimer : schéma rév. D, implantation rév. B, tableau des couples (manuel A.1) affiché à l'établi | Avoir les couples sous les yeux évite de foirer l'alu. | — |
| ☐ | Photos à chaque étape + noter les réglages (pas/mm, offsets, paramètres VFD) dans ce dépôt | Dépannage et remontage. | — |
| 🛒 | Multiprise avec interrupteur pour l'aspirateur et la lumière (pas sur l'armoire de la CNC) | Garder la chaîne 10 A de la CNC pour la CNC. | 15–25 |

---

## Résumé : ce qui bloque vraiment

1. **PiBot V5.88 Ultra kit** : pas commandée → à commander en premier (délai d'expédition).
2. **Broche + VFD** : pas décidée → vérifier la bride puis commander (reco eBay.de).
3. **Frein-filet 243 + 222, graisse NLGI 2, tournevis dynamométrique 1–10 N·m** : à acheter avant le montage (≈ 75–150 CHF).
4. **Pince à sertir cosses isolées + foret étagé + lames métal** : à acheter avant l'armoire (≈ 45–90 CHF).
5. **Comparateur + base magnétique** : conseillé pour l'alignement final (≈ 35–80 CHF).
6. **Câbles de chaîne** : à mesurer puis commander dès la mécanique montée.
7. **À confirmer** : M20 CEM (Conrad ou AliExpress ?), presse-étoupe du boîtier AU, paniers AliExpress et Galaxus passés, visserie Bauhaus des rails DIN, rallonge SMA.
8. **Électricien** : prendre rendez-vous tôt pour le contrôle 230 V.
9. **Plus tard** : fraises, pinces ER20 (si pas dans le kit), plateau martyr, bridage, palpeur, aspiration, EPI et extincteur avant la première coupe.
