# Ma CNC coûte-t-elle moins cher qu'une CNC du commerce ? (10 déc. 2026)

Question de jéjé : le prix total que je paierai est-il quand même avantageux par rapport à une machine du commerce de gamme comparable ?

**Réponse courte : oui, mais l'écart est modéré.** La machine prête à usiner revient à **≈ 2'950–3'200 CHF** livrés en Suisse. Une machine du commerce comparable (vis à billes, rails profilés, surface ≈ 700 × 500, broche ≈ 2 kW) coûte **≈ 3'600–4'300 CHF** livrée, souvent sans broche ou sans électronique complète. L'économie est d'environ **600 à 1'200 CHF (15 à 30 %)**, avec une machine au moins aussi bien équipée. Seules les 6090 chinoises sont au même prix, avec une qualité inférieure.

Taux utilisés : 1 USD = 0,852 CHF (BoE, 7 déc.), 1 EUR = 0,93 CHF (BCE, 9 déc.). Pour un achat en Allemagne ou dans l'UE livré en Suisse, la TVA de l'UE est retirée et la TVA suisse 8,1 % s'ajoute (prix TTC UE ÷ 1,19 ou 1,21 × 1,081). Port et dédouanement des machines du commerce : estimations.

## 1. Coût réel de ma machine (CHF)

| Poste | Montant CHF | Statut |
|---|---:|---|
| JLCMC (56 lignes, port UPS compris) 994,43 USD + JLCCNC (22 plaques usinées) 755,25 USD = 1'749,68 USD | 1'491 | **Payé** (5 déc.) |
| TVA d'importation 8,1 % sur les commandes JLC | 121 | Ferme, à payer à UPS |
| Frais de dédouanement UPS | 30–60 | Estimation |
| PiBot V5.88 Ultra + kit (92,95 USD) + frais d'importation (9,30 USD) | 87 | Ferme (prix donné par jéjé) |
| Liste d'achat v2, sans la broche : armoire Schneider 600 × 500, alims, AU, K1, boutons, borniers, fils, Pi (alim + support), chaîne X, visserie, port Conrad | 731 | Ferme (`liste_achat_v2.md`, total ferme 996,29 moins la broche 265) |
| Broche 2,2 kW + VFD Huanyang (voir § 3) | 250–305 | Estimation, pas encore choisie |
| Câbles de chaîne (≈ 25 m signaux + 15 m alim moteurs) | ≈ 110 | À mesurer sur la machine montée |
| Ports Galaxus et AliExpress (pas dans la liste) | ≈ 30 | Estimation |
| Outillage de montage : frein-filet, graisse, tournevis dynamométrique, pince à cosses, foret étagé (`checklist_finale.md`) | 120–240 | Estimation |
| **Machine prête à usiner** | **≈ 2'950–3'200** | dont ≈ 1'700 déjà engagés |

Différence possible : si jéjé garde l'alim XDR-480E-36 au lieu de la XDR-240 de la liste, il faut compter ≈ +40 à +60 CHF.

Le Raspberry Pi, les pieds et le plateau sont déjà chez jéjé et ne sont pas comptés.

### Options (pas indispensables pour usiner)

| Option | CHF | Source |
|---|---:|---|
| Capot bois (lattes Codourey + vitres) | 510–670 | PR #20 |
| Capot profilés alu + PMMA ou polycarbonate | 790–900 | PR #18 / #19 |
| Base en profilés alu (inutile, jéjé a ses pieds bois) | 900–1'000 | PR #17 |
| Pendant maison sans écran | 50–60 | PR #22 |
| Laser croix, palpeur 3D, touchplate | ≈ 50–100 | PR #13 / #23 |

Avec un capot bois et le pendant, le total monte à **≈ 3'550–3'900 CHF**.

### À prévoir dans les deux cas

Fraises, brides de serrage, martyr, aspiration et logiciel de FAO sont à acheter aussi pour une machine du commerce (sauf l'outillage de montage, compté au-dessus pour le DIY seulement). Ils ne sont pas dans la comparaison.

## 2. Machines du commerce comparables

Ma machine : course 700 × 520 × 100 mm, portique mobile, vis à billes 16 mm, rails profilés 15 mm, plaques alu usinées, 4 moteurs pas à pas en boucle fermée (Leadshine iCL57), broche 2,2 kW, FluidNC, armoire IP66 avec arrêt d'urgence câblé.

| Machine | Course (mm) | Ce qui est fourni | Prix relevé | Livrée CH, broche comprise (estimation) | Rigidité et remarques |
|---|---|---|---|---:|---|
| **Ma CNC (DIY)** | 700 × 520 × 100 | Tout, broche 2,2 kW, armoire complète | voir § 1 | **2'950–3'200** | Vis à billes 16, rails 15, plaques alu 10–15 mm, boucle fermée. Montage et réglages à faire soi-même. |
| [Stepcraft M.700](https://shop.stepcraft-systems.com/CNC-Router-M700-Construction-Kit) (kit) | 479 × 743 × 194 | Électronique USB, sans moteur de fraisage | 2'849 EUR TTC + 799 EUR option vis à billes HIWIN | 3'500–3'900 | Kit à monter aussi. Vis trapézoïdales igus de série, à billes en option. Fraiseuse 43 mm (≈ 1 kW), pas de 2,2 kW. |
| [Sorotec Basic-Line 0605](https://www.sorotec.de/shop/Basic-Line-0605-exhibition-machine--new.html?language=en) | 600 × 500 × 140 | Mécanique seule (sans broche ni commande) | 3'600 EUR TTC (machine d'expo neuve) | 4'200–4'400 | Plus rigide que la mienne (rails 20). Il faut ajouter l'électronique (≈ 730 CHF comme la mienne) et une broche. Sorotec la livre comme « machine incomplète ». |
| [CNC-Step High-Z S-720/T](https://cnc-step.de/wp-content/uploads/preistabelle-high-z.pdf) | 720 × 420 × 110 | Vis à billes, commande Zero3, logiciel CAO/FAO, sans broche | 4'104 EUR TTC | 3'800–4'000 | Montée en usine, garantie. Portique léger, pensée bois/plastique et alu léger. |
| [Shapeoko 5 Pro 4×2](https://eu.robotshop.com/products/carbide-3d-shapeoko-5-pro-4x2-cnc-router-w-o-router) | 1'237 × 623 × 155 | Vis à billes, rails HG15, sans défonceuse | 4'424 EUR TTC (RobotShop UE, marquée « discontinued ») | 4'000–4'300 | Plus grande, même catégorie de guidage. Kit à assembler (quelques heures). |
| [Onefinity Journeyman Elite](https://onefinitycnc.com/product-page/journeymanelite) | 1'222 × 816 × 133 | Vis à billes, sans défonceuse | 3'650,75 USD (promo, 4'295 normal) | 3'900–4'100 | Rails ronds de 20 mm. Vendue et supportée surtout aux États-Unis et au Canada : port et SAV vers la Suisse compliqués. |
| CNC 6090 chinoise 2,2 kW ([exemple vxb](https://vxb.com/products/powerful-usb-cnc-router-engraver-6090-with-22kw-sp)) | 600 × 900 × 150 | Tout : broche 2,2 kW à eau, VFD, commande Mach3 USB | 2'825 USD (US) ; revendeur polonais sur eBay.de : [6'809 EUR](https://www.ebay.de/itm/116729968224) | 3'000–3'400 | Rails ronds Ø 20, moteurs pas à pas sans retour, électrique de qualité inégale (pas de vraie conformité CE). Prix très variables selon le revendeur. |
| Plus petites, pour référence : [Genmitsu PROVerXL 4030 V2](https://sainsmart.com/collections/genmitsu-cnc/products/proverxl-4030-v2) | 400 × 300 × 110 | Vis à billes 1204, broche 400 W | 1'199 USD | ≈ 1'300 | Trop petite et trop faible pour de l'alu sérieux. |

Les prix des machines du commerce ont été relevés le 10 déc. 2026 sur les pages liées. Port vers la Suisse estimé à 100–300 CHF depuis l'Allemagne, 400–800 CHF depuis les États-Unis.

## 3. La broche Vevor proposée par jéjé

[Vevor broche carrée 2,2 kW refroidie par air, ER20](https://eur.vevor.com/spindle-motor-c_10130/vevor-square-air-cooled-spindle-motor-2-2kw-cnc-spindle-motor-220v-er20-collet-p_010648959518) : **153,90 EUR** (≈ 143 CHF). Le colis contient la broche, 2 pinces ER20 et 2 clés. **Le variateur (VFD) n'est pas inclus** : compter ≈ 100–130 EUR de plus pour un Huanyang 2,2 kW, soit ≈ 240–270 CHF au total, à peu près le prix du kit eBay.de (257–305 CHF, `notes_broche.md`).

La page ne donne ni la bride ni l'entraxe des trous, et ne dit pas si Vevor livre en Suisse. Avant d'acheter, il faut vérifier la bride 8 × M6 sur 2 rangées à 95 mm, pas de 35 mm (plaque MP-014).

## 4. Conclusion honnête

**Ce qui est avantageux :**
- ≈ 600 à 1'200 CHF de moins qu'une machine européenne de même catégorie, et plus si on compare à équipement égal (boucle fermée, 2,2 kW, armoire IP66 avec AU, FluidNC sans fil).
- Je connais chaque pièce : réparation, réglage et évolution (4e axe, laser, pendant) sont faciles et bon marché.
- ≈ 1'700 CHF sont déjà engagés (JLC + TVA) : à ce stade, finir la machine coûte ≈ 1'250–1'500 CHF de plus, bien moins que n'importe quelle machine du commerce comparable.

**Ce qui ne l'est pas :**
- **Temps de montage** : il faut compter ≈ 40–80 heures (mécanique, alignement, armoire, mise en service), contre quelques heures pour une Shapeoko et zéro pour une High-Z montée.
- **Pas de garantie ni de SAV** : une plaque JLCCNC mal usinée, une vis à billes défectueuse ou une erreur de câblage sont à régler soi-même (délais Chine 1 à 3 semaines).
- **Risques** : alignement du portique, sécurité électrique 230 V (faire contrôler l'armoire par un électricien, ≈ 100–200 CHF si besoin), réglages FluidNC.
- **Les options font vite grimper le total** : avec capot et pendant, on arrive à ≈ 3'550–3'900 CHF, soit le prix d'une machine du commerce sans capot.

**Verdict :** pour quelqu'un qui aime monter et comprendre sa machine (comme jéjé, qui a déjà construit une LowRider), le prix est avantageux, à condition de ne pas compter ses heures. Si le temps comptait, une CNC-Step High-Z montée en usine serait le choix « sans souci », pour ≈ 600–1'000 CHF de plus, avec garantie mais une broche plus faible et un portique plus léger.
