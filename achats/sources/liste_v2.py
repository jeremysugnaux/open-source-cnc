# -*- coding: utf-8 -*-
"""Génère achats/liste_achat_v2.md et achats/liste_achat_v2.html.

Usage : python3 achats/sources/liste_v2.py   (depuis la racine du dépôt)
Toutes les lignes sont dans DATA : modifier ici puis relancer.
Prix = prix total de la ligne. None = à compléter.
"""
import html, os

CONRAD = "Conrad.ch"
ALI = "AliExpress"
GALAXUS = "Galaxus"
BORN = "https://de.aliexpress.com/item/1005009111968715.html"
PE_ALI = "https://de.aliexpress.com/item/1005002851523297.html"

# (article, fournisseur, lien, quantité, prix, devise, notes)
DATA = [
("Électronique de commande", "", [
 ("Contrôleur PiBot V5.88 Ultra + antenne + boîtier + relay board + câbles", "PiBot", "https://www.pibot.com", "1 kit", 92.95, "USD",
  "Montant total donné par jéjé pour le kit complet. ESP32-S3, 6+1 axes, 10 entrées isolées, sortie 0–10 V et RS485 pour piloter le VFD de la broche."),
 ("Frais d'importation PiBot (estimation 10 % du prix)", "Douane CH / transporteur", "-", "1", 9.30, "USD",
  "Forfait de 10 % de 92.95 USD, à ajuster quand la facture du transporteur arrive (TVA 8,1 % + frais de dédouanement)."),
 ("Alim moteurs Mean Well XDR-240E-36, rail DIN (36 V, 6,66 A, 240 W)", CONRAD,
  "https://www.conrad.ch/de/p/mean-well-xdr-240e-36-hutschienen-netzteil-din-rail-verbrauch-standby-1-2-w-36-v-6-66-a-240-w-inhalt-1-st-3431212.html",
  "1", 53.95, "CHF", "Alimente les 4 moteurs iCL57-23. Se clipse sur le rail DIN. 240 W suffisent : les moteurs ne tirent pas tous leur courant max en même temps. Conrad n° 3431212."),
 ("Alim 24 V Mean Well HDR-60-24, rail DIN (60 W)", CONRAD, "https://www.conrad.ch/de/p/1894079.html",
  "1", 20.95, "CHF", "Alimente la PiBot, la bobine de K1, le relais d'auto-maintien, les capteurs et le ventilateur. Conrad n° 1894079."),
]),
("Mini PC de l'armoire (rév. G, 20 déc)", "", [
 ("Mini PC Shuttle DL40N (Intel N150), sans ventilateur, barebone", GALAXUS,
  "https://www.galaxus.ch/fr/s1/product/shuttle-dl40n-n150-65w-ext-intel-n150-barebone-66295228", "1", 204.00, "CHF",
  "Choisi par jéjé le 20 déc à la place du Raspberry Pi (A2). Livré avec bloc secteur 65 W 19 V, 2 équerres VESA 75/100 + vis M4, pads thermiques ; SANS RAM, SANS disque, SANS système. "
  "190 × 165 × 43 mm, 2 × LAN Intel i226 2,5 Gbit/s, 8 USB, HDMI + DP + VGA, 2 × COM RS232, entrée 12 V ±5 % ou 19 V, 0–40 °C, 24 h/24. Galaxus 66295228 (204.–, livré 22–23 déc)."),
 ("RAM DDR5 SO-DIMM 8 Go 4800 MHz (Lexar)", GALAXUS, "https://www.galaxus.ch/fr/s1/product/68608987", "1", 125.00, "CHF",
  "Un seul emplacement, DDR5-4800, 16 Go max. 8 Go suffisent (serveur Node + navigateur). La RAM est chère en déc. 2026 : une barrette DDR5 SO-DIMM de récupération fait l'affaire. Galaxus 68608987."),
 ("SSD M.2 2280 NVMe 256 Go (Klevv CRAS C715)", GALAXUS, "https://www.galaxus.ch/fr/s1/product/66104448", "1", 55.00, "CHF",
  "Ou un SSD 2,5\" SATA de récupération (la baie et son câble sont dans le PC). Galaxus 66104448."),
 ("Alim 12 V Mean Well HDR-60-12, rail DIN (54 W) : G4", GALAXUS, "https://www.galaxus.ch/fr/s1/product/45136912", "1", 18.90, "CHF",
  "230 V → 12 V, sur X1:L3/N3 avant K1 (le PC reste allumé pendant un AU). Régler à 12,0 V (le DL40N accepte 12 V ±5 %). PC ≈ 10–25 W. 52,5 mm de large. "
  "Vérifier sur la fiche que c'est bien la HDR-60-12 (titre Galaxus : « 60 W 12 V 4.5 A rail DIN »). Galaxus 45136912 (18.90, 20 déc)."),
 ("Cordon DC jack 5,5 × 2,5 mm mâle à fils nus, ≈ 0,5–1 m", ALI, "-", "1", 2.00, "CHF",
  "Entre les bornes +V/−V de G4 et la prise DC du PC. 5,5 × 2,5 mm (pas 2,1). Section ≥ 0,5 mm² (2 A). Prix estimé."),
 ("Option : kit rail DIN Shuttle DIR01", GALAXUS, "https://www.galaxus.ch/fr/s1/product/shuttle-dir01-kit-de-montage-sur-rail-din-armoire-serveur-accessoires-14485977", "1", 15.00, "CHF",
  "Seulement si le PC va sur un rail. Sinon, les équerres VESA fournies se vissent directement (plaque ou porte). Galaxus 14485977 (15.–)."),
 ("Option : diode 1N4148 (V1, pour K2 sur le port COM)", CONRAD, "https://www.conrad.ch/fr/search.html?search=1N4148", "1", None, "CHF",
  "Seulement avec S4 / K2. Bloque la tension négative de RTS au repos. Quelques centimes."),
]),
("Broche", "", [
 ("Kit broche carrée 2,2 kW refroidie par air + VFD Huanyang + pinces ER20", "eBay.de (reco, pas encore choisi)",
  "https://www.ebay.de/itm/117203072284", "1", 280.00, "CHF",
  "Pas encore décidé par jéjé. Reco du comparatif achats/notes_broche.md : Powace/RATTM carrée + VFD Huanyang, stock en Allemagne, 297.28 EUR + 8.65 port, "
  "≈ 257–305 CHF livrés (eBay perçoit la TVA suisse) ; 280 CHF = estimation. Vérifier la bride : 8 × M6, 2 rangées à 95 mm (entraxe à demander au vendeur), pas de 35 mm (plaque MP-014). "
  "Les entrepôts UE d'AliExpress ne livrent pas la Suisse."),
 ("Câble broche Lapp ÖLFLEX CHAIN 809 CY 4G1, blindé, au mètre", CONRAD,
  "https://www.conrad.ch/de/search.html?search=CY%204%20G%201%20mm%C2%B2%20Meterware", "5 m", 23.00, "CHF",
  "À quoi il sert : relie le VFD (dans l'armoire) au moteur de la broche, en passant dans la chaîne porte-câbles. "
  "4G1 = 4 fils de 1 mm² : 3 phases (U, V, W) + la terre vert/jaune. « CY » = blindé (tresse de cuivre autour des fils) : "
  "le VFD hache le courant à haute fréquence, et sans blindage ce câble rayonne des parasites qui perturbent les capteurs et la PiBot. "
  "« CHAIN » = prévu pour plier des millions de fois dans une chaîne. 5 m × 4.60 CHF (longueur choisie par jéjé), Conrad n° 609489 (revérifié 6 déc : 110 m en stock, rayon de courbure en mouvement 10 × Ø). Connecteur GX16 pour débrancher la broche : déconseillé, les GX16-5 Conrad (TRU TC-13895608, n° 3473902, 3.35 CHF) sont donnés pour 5 A / 125 V et fils de 0,82 mm² max, trop peu pour une broche 2,2 kW en 230 V."),
]),
("Armoire électrique", "", [
 ("Coffret Schneider Spacial S3D NSYS3D7525P H 700 × L 500 × P 250 mm, acier, IP66, porte pleine, plaque de montage et plaque passe-câbles fournies", CONRAD,
  "https://www.conrad.ch/fr/p/2972386.html", "1", 135.95, "CHF",
  "Reçu le 17 déc. : jéjé a finalement pris le 700 × 500 (au lieu du 600 × 500 NSYS3D6525P, Conrad 2972386, 135.95, choisi le 10 déc ; prix et fournisseur du 700 × 500 à reporter ici, le prix affiché est encore celui du 6525P). Porte pleine. "
  "Plaque fournie mesurée 450 × 650, fixée sur les goujons : rien à percer pour la fixer. "
  "Plaque passe-câbles en bas (≈ 445 × 130, à mesurer) : on y perce les 14 M16 + 1 M20. "
  "Remplace la Tibox 500 × 400 + plaque Rittal (trop justes : 43 borniers). Plan : electronique/implantation_armoire_CNC (rév. E, 700 × 500) et electronique/raspberry_pi.md."),
 ("Arrêt d'urgence en boîtier Pizzato ES AC31003 (1 NF, déverrouillage par rotation, IP67)", CONRAD,
  "https://www.conrad.ch/fr/p/pizzato-elettrica-es-ac31003-arret-d-urgence-en-boitier-250-v-ac-6-a-1-nf-r-ip67-1-set-701404.html",
  "1", 26.95, "CHF",
  "Choisi par jéjé (avec le 2e contact NF ci-dessous). 26.95 CHF, 209 en stock (vérifié 6 déc). Conrad n° 701404. Livré avec 1 seul contact NF : il coupe la bobine de K1. "
  "Le schéma en prévoit un 2e pour prévenir la PiBot : ajouter le bloc ci-dessous (le boîtier accepte jusqu'à 3 blocs)."),
 ("Bloc de contact Pizzato E2 CF01G2V1 (1 NF, montage sur le fond du boîtier ES)", CONRAD, "https://www.conrad.ch/fr/p/708606.html", "1", 4.85, "CHF",
  "2e contact NF de l'arrêt d'urgence, pour que la PiBot sache que l'AU est enfoncé (arrêt du programme, alarme). C'est le même bloc que celui livré dans l'ES AC31003. Conrad n° 708606, 4.85 CHF, 33 en stock (vérifié 6 déc). "
  "Alternative tout montée : Schneider XALK178F, boîtier avec 2 NF d'origine, n° 1668056, 41.95 CHF."),
 ("Bouton Marche Schneider XB5AA31, vert, 1 NO, Ø 22 mm", CONRAD, "https://www.conrad.ch/de/p/449790.html",
  "1", 11.95, "CHF", "Enclenche K1. Conrad n° 449790."),
 ("Bouton Arrêt Schneider XB5AA42, rouge, 1 NF, Ø 22 mm", CONRAD,
  "https://www.conrad.ch/de/p/schneider-electric-xb5aa42-harmony-xb5aa42-drucktaster-betaetiger-flach-1-taste-rot-druckentriegelung-1-st-piece-449877.html",
  "1", 10.95, "CHF", "En série avec l'AU : coupe le VFD et les moteurs en fin de séance. Pas pour changer de fraise (voir le sélecteur S3). La PiBot reste allumée et voit l'arrêt par K1 23-24. Conrad n° 449877."),
 ("Sélecteur S3 « Broche » Schneider XB5AD21, 2 positions fixes, 1 NO, Ø 22 mm", CONRAD, "https://www.conrad.ch/fr/p/449932.html",
  "1", 18.95, "CHF", "Changement de fraise : position OUTIL = le fil FOR du VFD est coupé en dur (la broche ne peut pas démarrer) et FluidNC se met en pause « porte ». "
  "Les moteurs restent sous tension : axes tenus, zéro gardé, VFD pas coupé. Conrad n° 449932 (18.95, 26 en stock, vérifié 10 déc)."),
 ("Bloc de contact Schneider ZBE101 (1 NO) pour S3", CONRAD, "https://www.conrad.ch/fr/p/441137.html",
  "1", 5.25, "CHF", "2e contact du sélecteur S3, vers l'entrée « porte » (safety_door_pin) de la PiBot. Se clipse derrière le XB5AD21. Conrad n° 441137 (5.25, vérifié 10 déc)."),
 ("Contacteur K1 Finder 22.32.0.024.4320 (2 NO 25 A, bobine 24 V)", CONRAD, "https://www.conrad.ch/de/p/1217470.html",
  "1", 24.95, "CHF", "Coupe le VFD et l'alim 36 V. Pas de contact auxiliaire intégré : on clipse le bloc 022.33 ci-dessous. Conrad n° 1217470."),
 ("Bloc auxiliaire Finder 022.33 (2 NO, 6 A) clipsé sur K1", CONRAD, "https://www.conrad.ch/fr/p/504729.html",
  "1", 19.95, "CHF", "Remplace le relais KA1 (Finder 38.51, 17.95, retiré). Contact 13-14 : auto-maintien (shunte le bouton Marche). Contact 23-24 : en série avec le 2e NF de l'AU vers la PiBot, "
  "donc FluidNC sait aussi quand le bouton rouge a coupé la puissance. Conrad n° 504729 (19.95, 128 en stock, vérifié 10 déc)."),
 ("Disjoncteur ABB SN201-C10, 1P+N, 10 A courbe C (F1)", CONRAD, "https://www.conrad.ch/fr/p/2321189.html", "1", 33.95, "CHF",
  "Pris par jéjé chez Conrad le 6 déc (livraison annoncée le 20 janv.). Protège toute l'armoire contre les surintensités et les courts-circuits. Conrad n° 2321189. "
  "1P+N en 1 module : coupe la phase et le neutre. Le Hager NCN 010 a été écarté (1 seul pôle)."),
 ("Interrupteur principal TRU COMPONENTS TC-LW26-20 (Q0), rouge/jaune, 20 A", CONRAD,
  "https://www.conrad.ch/de/p/tru-components-tc-lw26-20-20gs-04-2-nockenschalter-20-a-690-v-1-x-90-gelb-rot-1-st-3758672.html",
  "1", 9.05, "CHF", "Sur le flanc de l'armoire : on allume et coupe tout sans ouvrir la porte. On utilise 2 pôles (L et N). Conrad n° 3758672."),
 ("Embase secteur C14 TRU COMPONENTS TC-10088384, mâle, 10 A, à encliqueter", CONRAD,
  "https://www.conrad.ch/fr/p/tru-components-tc-10088384-connectique-pour-appareils-refrigerants-c14-embase-male-verticale-nombre-total-de-poles-3-10-2522096.html",
  "2", 3.50, "CHF",
  "Choisie par jéjé, 2 pièces (1 de réserve, voulu). Remplace le câble secteur fixe et son presse-étoupe : on branche la machine avec un cordon amovible. "
  "Sans fusible ni interrupteur : pas besoin, l'interrupteur Q0 coupe et le disjoncteur C10 protège. 10 A, comme le C10. "
  "À encliqueter (pas de vis) : découpe 27,5 × 19,9 mm pour une tôle de 1,5 mm (fiche Conrad), en bas du flanc droit. "
  "Découpe dans la tôle : percer aux coins, scier, limer. Conrad n° 2522096."),
 ("Cordon d'alimentation Value 19.99.1220, fiche T12 → C13, 10 A, 1,8 m", CONRAD, "https://www.conrad.ch/fr/p/2341708.html", "1", 4.25, "CHF",
  "Le cordon amovible entre la prise murale suisse (fiche T12) et l'embase C14. 10 A indiqué sur la fiche Conrad (vérifié 6 déc, 91 en stock). Conrad n° 2341708. "
  "Section des fils non indiquée sur la fiche. Plus long : Value T12 → C13 3 m, Conrad n° 2887681, 8.40 CHF (10 A non écrit sur sa fiche, mais sur la version 0,8 m de la même série)."),
 ("Ventilateur à filtre Elmeko LV 80, 24 V DC, 80 × 80 mm", CONRAD,
  "https://www.conrad.ch/de/p/elmeko-lv-80-24v-dc-filterluefter-24-v-dc-2-6-w-b-x-h-x-t-80-x-80-x-44-5-mm-piece-1-st-2267197.html",
  "1", 41.95, "CHF", "Le VFD chauffe : le ventilateur souffle de l'air frais filtré, en bas d'un flanc. Découpe 68 × 68 mm. Conrad n° 2267197."),
 ("Grille de sortie avec filtre Elmeko GV 80, 80 × 80 mm", CONRAD,
  "https://www.conrad.ch/de/p/elmeko-gv-80-austrittsfilter-b-x-h-x-t-80-x-80-x-16-mm-piece-1-st-2267215.html",
  "1", 16.95, "CHF", "La sortie d'air assortie au ventilateur, en haut du flanc opposé. Sans sortie, pas de débit. Conrad n° 2267215."),
 ("Thermostat d'armoire TRU COMPONENTS TC-NTL42-F01-NO, 1 NO, rail DIN (B8)", CONRAD,
  "https://www.conrad.ch/fr/p/3594056.html", "1", 5.70, "CHF",
  "Commandé par jéjé le 14 déc. Contact NO : il se ferme quand ça chauffe et démarre le ventilateur E1. En série dans le +24 V du ventilateur (X3:10 → B8 → E1), "
  "réglé vers 35 °C (plage -10 à 80 °C). Contact donné pour 30 W en 24 V DC (le ventilateur fait 2,6 W). 17 × 83 × 48 mm, au bout du rail 1 (haut du coffret). "
  "Ne pas confondre avec le NTL41 « NC » (chauffage). Conrad n° 3594056."),
 ("Traversée RJ45 Neutrik NE8FDX-P6 (X4), Cat6 blindée, format D, flanc droit", CONRAD, "https://www.conrad.ch/fr/search.html?search=1419447", "1", 18.95, "CHF",
  "Décidé le 14 déc : tout passe par le mini PC A2 (rév. G, 20 déc ; avant : le Pi), le laptop ouvre l'interface dans un navigateur par ce port, sans jamais ouvrir l'armoire. "
  "Perçage : trou Ø 24 + 2 trous M3 (format D Neutrik). Étanchéité IP65 capot fermé avec le couvercle à charnière Neutrik SCDX + joint SCDP-FX (Thomann, ≈ 3 € chacun, pas chez Conrad). "
  "Le câble du laptop est un câble RJ45 standard. Conrad n° 1419447 (18.95, 1086 en stock, 14 déc)."),
 ("Câble patch Digitus DK-1632-A-005S Cat6a F/FTP 0,5 m (mini PC A2 → X4, intérieur)", CONRAD, "https://www.conrad.ch/fr/search.html?search=3409838", "1", 2.65, "CHF",
  "Câble court dans l'armoire, entre le port LAN1 du mini PC et l'arrière de la traversée X4. Conrad n° 3409838 (2.65, 14 déc)."),
 ("Option : poussoir lumineux Schneider XB5AW36B5 (S4), bleu, LED 24 V, 1 NO + 1 NF, Ø 22 mm", CONRAD, "https://www.conrad.ch/fr/search.html?search=1982312", "1", 27.95, "CHF",
  "À monter plus tard, dans le pupitre séparé. Bouton « Arrêt PC » : appui 3 s = arrêt propre du mini PC (rév. G : contact NO entre DTR / broche 4 et DSR / broche 6 du port COM1, ±12 V RS232, jamais de 24 V). "
  "La LED 24 V montre l'état du PC (lent = démarrage, fixe = prêt, rapide = arrêt en cours, éteinte = arrêté), commandée par K2. Alternative bon marché : générique LA38 bleu LED 24 V (AliExpress, 2–4 CHF). Conrad n° 1982312 (27.95, 14 déc). Voir electronique/mini_pc/."),
 ("Option : relais statique slim LCTC SSR-41FDD + socle rail DIN 41F-1Z-DD (K2), commande 3–32 V DC, sortie DC 6 A", ALI, "https://www.aliexpress.com/item/1005008875081250.html", "1", 6.95, "CHF",
  "À monter plus tard, avec S4. Interface PC → 24 V : la ligne RTS du port COM1 (à travers une diode 1N4148, V1) commande la LED 24 V du bouton sans jamais mettre de 24 V sur le PC. "
  "Annonce LCTC dont la photo montre le relais enfiché dans son socle noir 41F-1Z-DD sur rail DIN (bornes A3+/A4− commande, A2+/A1− sortie). Choisir la variante SSR-41FDD + socle, pas 41FDA (sortie AC) ni le relais nu. Prix dès 0.97 dans la recherche du 17 déc, environ 3–7 CHF avec socle : à lire sur la fiche (prix de la ligne = estimation). Remplace l annonce OMCH 1005010449854749, dont la photo ne montrait pas de socle. "
  "Alternative de marque, livrée vite : Crydom DRA1-MPDCD3, Conrad n° 505355, 77.95 CHF (avec elle, R1 obligatoire, 20 mA mini)."),
 ("Option : résistance 2,2 kΩ 1 W (R1, seulement si la LED luit faiblement K2 ouvert)", CONRAD, "https://www.conrad.ch/fr/search.html?search=r%C3%A9sistance%202.2%20kOhm%201%20W", "1", None, "CHF",
  "En parallèle sur la LED de S4 : absorbe le petit courant de fuite du relais statique. À ajouter seulement si besoin (≈ 0.50 CHF)."),
 ("Traversée USB Neutrik NAUSB-W (X5), USB-A femelle des deux côtés, format D", CONRAD, "https://www.conrad.ch/fr/search.html?search=746647", "1", 6.00, "CHF",
  "Rév. G (20 déc) : n'est plus une option. Relie un USB du mini PC au tactile de l'écran 27\" (câble USB de l'écran branché dehors). La PiBot reste branchée en direct au PC, dans l'armoire. "
  "Même perçage et même couvercle que X4. Câble intérieur USB-A mâle/mâle 0,5 m. Conrad n° 746647 (6.00, 14 déc)."),
 ("Traversée HDMI Neutrik NAHDMI-W (X6), HDMI femelle des deux côtés, format D", CONRAD, "https://www.conrad.ch/fr/search.html?search=733854", "1", 16.95, "CHF",
  "Rév. G (20 déc) : sortie vidéo du mini PC vers l'écran tactile 27\". Même perçage (Ø 24 + 2 × M3) et même couvercle SCDX que X4 / X5. Câble intérieur HDMI 0,5 m (à ajouter si tu n'en as pas). "
  "Conrad n° 733854 (16.95, 348 en stock, 20 déc ; version noire NAHDMI-W-B n° 733868, même prix)."),
 ("Rail DIN Delock 35 × 7,5 mm acier, 1 m", GALAXUS,
  "https://www.galaxus.ch/fr/s1/product/delock-profile-chapeau-35-x-75-mm-100cm-en-acier-avec-trous-pour-fentes-armoire-serveur-accessoires-12720155",
  "2", 13.20, "CHF", "Rév. E (700 × 500) : 256 × 3 + 420 = 1188 mm, donc 2 rails de 1 m (420 + 256 + 256 | 256). Dans la même commande Galaxus que la goulotte."),
 ("Port Conrad", CONRAD, "-", "1", 9.95, "CHF", "Une seule commande Conrad pour tout (passée par jéjé dans son propre panier) : coffret, alims, C10, câble broche, cosses, embase C14, cordon, fils, boutons, K1, relais, Q0, ventilateur, grille, AU, presse-étoupes M16, petit matériel de terre, repères. Les câbles de chaîne viendront plus tard (à mesurer)."),
]),
("Borniers, presse-étoupes, goulotte, sertissage", "", [
 ("Borniers PT2.5 gris, sachet de 10", ALI, BORN, "2", 7.04, "CHF", "Même annonce pour tous les borniers (même pas, mêmes ponts). Variante « PT2.5-gray »."),
 ("Borniers PT2.5 bleus, sachet de 10", ALI, BORN, "2", 7.96, "CHF", "Variante « PT2.5-blue » (0 V et neutre)."),
 ("Borniers PT2.5-PE vert-jaune, sachet de 10", ALI, BORN, "1", 7.10, "CHF", "Variante « PT2.5-PE » (terre)."),
 ("Couvercles d'extrémité PT2.5, sachet de 10", ALI, BORN, "1", 2.47, "CHF", "Variante « End Cover »."),
 ("Ponts FBS10-5 (à couper), sachet de 10", ALI, BORN, "1", 6.39, "CHF", "Variante « FBS10-5 »."),
 ("Butées d'arrêt E/UK, sachet de 10", ALI, "https://de.aliexpress.com/item/1005007374030805.html", "1", 3.30, "CHF",
  "Bloquent les rangées de borniers sur le rail DIN pour qu'elles ne glissent pas."),
 ("Presse-étoupes M16 × 1,5 TRU COMPONENTS (choisis par jéjé)", CONRAD, "-", "15", None, "CHF",
  "Pris par jéjé dans son panier Conrad (15, confirmé le 6 déc). Prix à reporter. Remplacent les sachets AliExpress (doublon retiré). "
  "Câbles prévus : 4 alim moteurs + 4 signaux moteurs + 6 capteurs + AU = 15. Palpeur plus tard."),
 ("Presse-étoupe CEM M20 laiton nickelé", ALI, "https://de.aliexpress.com/item/1005012866401898.html", "1", 9.00, "CHF",
  "À quoi il sert : c'est le passe-câble du câble broche blindé. Un presse-étoupe sert à faire entrer un câble dans l'armoire en le serrant : étanche à la poussière et aux copeaux, et le câble ne peut pas être arraché des borniers. "
  "La version CEM en laiton a en plus des lamelles qui pincent la tresse du blindage et la relient à la tôle du coffret mise à la terre, sur 360° : "
  "les parasites du VFD partent à la terre dès l'entrée. Pas indispensable si le blindage est relié au PE du VFD, mais c'est la meilleure solution et ça coûte peu."),
 ("Pince à sertir auto-réglable + 1200 embouts", ALI, "https://de.aliexpress.com/item/1005009515219923.html", "1", 16.15, "CHF",
  "Les embouts se sertissent au bout des fils souples avant de les visser dans un bornier : les brins ne s'écrasent pas et le contact ne se desserre pas."),
 ("Goulotte de câblage à fentes Delock 30 × 40 mm, 1 m", GALAXUS, "https://www.galaxus.ch/fr/s4/product/delock-goulotte-de-cablage-30-x-40-mm-conduite-de-cable-100-cm-goulotte-passe-cables-76473718", "2", 33.80, "CHF",
  "16.90 CHF le mètre (Galaxus, 6 déc), livraison 11–19 déc. La Delock 30 × 30 (12.30) n'avait plus qu'1 pièce en stock. Plan rév. E : goulotte reçue = 35 de large ; 1650 mm (450 + 260 + 490 + 450), 2 m achetés : GT1 + GT3 dans un mètre, GT2 + GV dans l'autre. 40 mm de haut : OK pour la profondeur."),
]),
("Petit matériel d'armoire", "Les petits oublis. Lignes Conrad : prix relevés le 6 déc. Lignes AliExpress / Bauhaus : prix estimés, liens = recherches.", [
 ("Fil HELU H07V-K 2,5 mm² vert-jaune (29146), au mètre", CONRAD, "https://www.conrad.ch/fr/p/1524361.html", "3 m", 4.05, "CHF",
  "Terre du châssis de la machine (PE7 du schéma, ≥ 2,5 mm²). 1.35 CHF/m, Conrad n° 1524361 (6 déc)."),
 ("Cosses à œillet M6, 2,5 mm², bleues TRU T2010C289, 25 pièces", CONRAD, "https://www.conrad.ch/fr/p/2380607.html", "1", 6.60, "CHF",
  "Goujons de terre du coffret, de la porte et du châssis en M6. Conrad n° 2380607."),
 ("Cosses à œillet M8, 2,5 mm², bleues TRU 1583001, à la pièce (min. 20)", CONRAD, "https://www.conrad.ch/fr/p/1583001.html", "20", 2.60, "CHF",
  "Liaison PE de la plaque de montage (vis M8 sur les goujons, fiche NSYMM55). 0.13 CHF/pièce, Conrad n° 1583001."),
 ("Rondelles à dents (éventail) 6,4 mm Toolcraft, 100 pièces", CONRAD, "https://www.conrad.ch/fr/p/815144.html", "1", 2.60, "CHF",
  "Sous chaque cosse de terre M6 : les dents mordent à travers la peinture. Conrad n° 815144."),
 ("Rondelles à dents (éventail) 8,4 mm Toolcraft, 100 pièces", CONRAD, "https://www.conrad.ch/fr/p/815110.html", "1", 4.10, "CHF",
  "Même chose pour les vis M8 de la plaque de montage. Conrad n° 815110."),
 ("Bornes de terre rail DIN Degson DC2.5-PE (vert-jaune, à vis)", CONRAD, "https://www.conrad.ch/fr/p/2135350.html", "6", 5.70, "CHF",
  "À la place d'une barrette de terre (les barres Conrad coûtent 34–52 CHF) : 6 bornes PE de plus sur le rail 3 pour les blindages (4 câbles signaux moteurs, commande VFD, AU). 0.95 CHF pièce, Conrad n° 2135350. Vérifier à réception qu'elles s'alignent avec les PT2.5 (pas 5,2)."),
 ("Embouts doubles 2 × 1,5 mm² TRU TE15-08BK, noirs, 100 pièces", CONRAD, "https://www.conrad.ch/fr/p/1571005.html", "1", 2.90, "CHF",
  "2 fils dans une même borne (K1 : L' et N' vers G1 et VFD ; F1). Se sertissent avec la pince AliExpress. Conrad n° 1571005."),
 ("Gaine thermorétractable TRU TC-9206232, assortiment noir 2:1, 170 pièces", CONRAD, "https://www.conrad.ch/fr/p/2301558.html", "1", 6.20, "CHF",
  "Isoler les cosses 230 V de l'embase C14 et les raccords soudés queues XH ↔ câbles blindés. Conrad n° 2301558."),
 ("Assortiment de cosses à sertir TRU COMPONENTS TC-12888380, 500 pièces, 0,5–2,5 mm² (choisi par jéjé)", CONRAD, "https://www.conrad.ch/fr/p/3222095.html", "1", 22.95, "CHF",
  "Choisi par jéjé le 6 déc. Tout en un, remplace les sachets de cosses 4,8 / 6,3 et l'assortiment d'œillets AliExpress. Contenu (fiche Conrad) : œillets Ø 3,1 / 4,1 / 5,2 mm (M3, M4, M5 ; 50+50+40), "
  "fourches mêmes tailles (50+50+40), cosses femelles 2,8 / 4,8 / 6,3 mm (25+25+20), mâles 2,8 / 4,8 / 6,3 (25+25+20), fiches et douilles rondes (40+40). "
  "4,8 mm pour 0,5–1,5 mm², 6,3 mm pour 1,5–2,5 mm² : OK pour le fil 1,5 mm². Pas d'œillet M6 ni de prolongateur bout à bout. "
  "Attention : isolation partielle (fût seulement) et 1 seul coffret en stock le 6 déc. Sur l'embase C14 en 230 V, couvrir les cosses (gaine thermo ou capot). Conrad n° 3222095."),
 ("Tresse de masse pour la porte (≈ 30 cm, 6–10 mm²) avec œillets", ALI, "https://www.aliexpress.com/w/wholesale-earth-ground-braided-strap.html", "1", 3.00, "CHF",
  "Relie la porte métallique au coffret : la porte porte des boutons 230 V/24 V, elle doit être à la terre même quand elle est ouverte."),
 ("Visserie de fixation : vis M4 × 10 + écrous freinés + rondelles (ou vis autoforeuses 4,2 × 13)", "Bauhaus", "-", "1 lot", 5.00, "CHF",
  "Fixe les rails DIN et les goulottes sur la plaque de montage (perçage Ø 4,2 puis vis + écrou, ou autoforeuses)."),
 ("Colliers de serrage nylon (100–200 mm) + embases à visser", ALI, "https://www.aliexpress.com/w/wholesale-cable-tie-mount-base.html", "1 lot", 5.00, "CHF",
  "Tiennent les câbles le long des profilés et dans la chaîne porte-câbles, et les faisceaux hors goulotte."),
 ("Gaine spirale / gaine tressée extensible Ø 10–20 mm", ALI, "https://www.aliexpress.com/w/wholesale-braided-cable-sleeve.html", "2–3 m", 6.00, "CHF",
  "Protège et regroupe les câbles entre la sortie de chaîne et les moteurs/capteurs (copeaux, frottement)."),
 ("Repères de fils à clipser TRU COMPONENTS ECMKS-2, couleurs, 250 clips, fils Ø 2–5 mm", CONRAD, "https://www.conrad.ch/fr/p/1570071.html", "1", 20.95, "CHF",
  "Retenus le 6 déc. Numéroter chaque fil aux deux bouts selon le schéma : indispensable pour le dépannage et pour le contrôle par l'électricien. Conrad n° 1570071. "
  "Attention : 15 clips de chaque chiffre seulement, juste pour ≈ 60 fils repérés aux deux bouts ; complément possible : livrets d'étiquettes TRU 1566879 (1–45) et 1565168 (A–Z), 5.75 CHF chacun."),
]),
("Câbles", "Tous chez Conrad (vérifié le 6 déc 2026 : prix TTC, stock et caractéristiques lus sur les fiches conrad.ch). Les notes expliquent le rôle de chaque câble.", [
 ("Câble signaux Lapp UNITRONIC FD CY 5 × 0,34 mm², blindé, spécial chaîne, au mètre (27443/1)", CONRAD, "https://www.conrad.ch/fr/p/609288.html", "≈ 14 m (à mesurer)", 49.56, "CHF",
  "Remplace le 4 × 0,25 (609214) le 22 déc : il faut un 5e fil pour l'alarme du moteur. Longueur à mesurer une fois la machine montée, estimation 14 m × 3.54 CHF (prix dès 10 m). Conrad n° 609288 (274 m en stock). Ø 6,8 mm, rayon de courbure en mouvement 7,5 × Ø = 51 mm : OK pour les chaînes R75. "
  "Passe dans les presse-étoupes M16 (4–8 mm). Couleurs DIN 47100. "
  "À quoi il sert : les ordres de la PiBot vers chaque moteur (pas, direction, activation), le 0 V commun et l'alarme du moteur ; + 1 m pour la commande du VFD (W1). "
  "Blindé car il passe à côté des câbles moteurs et du câble broche qui créent des parasites. Les 6 capteurs gardent leur câble d'origine."),
 ("Câble alim moteurs Lapp ÖLFLEX FD CLASSIC 810 2 × 1 mm², spécial chaîne, au mètre (26130/1)", CONRAD, "https://www.conrad.ch/fr/p/600775.html", "≈ 15 m (à mesurer)", 21.75, "CHF",
  "À quoi il sert : amène le 36 V de l'alim XDR-240E-36 à chacun des 4 moteurs iCL57 (le driver est intégré au moteur, donc il faut seulement + et −). "
  "1 mm² car un moteur tire quelques ampères. Mis de côté par jéjé : à mesurer sur la machine montée, estimation 15 m × 1.45 CHF, Conrad n° 600775 (420 m en stock). Non blindé (inutile en 36 V continu), Ø 6,6 mm, "
  "rayon de courbure en mouvement 7,5 × Ø ≈ 50 mm : OK pour R75. Fils noirs numérotés 1 et 2 (repérer + et −). Tronçons : Y gauche ≈ 1,5 m, Y droite ≈ 2,5 m, X ≈ 3 m, Z ≈ 3,5 m, + marge. "
  "Attention : l'ÖLFLEX CLASSIC 110 (sans « FD ») n'est pas fait pour une chaîne ; ici c'est bien la gamme FD."),
 ("Fil souple HELU H07V-K 1,5 mm² brun, au mètre", CONRAD, "https://www.conrad.ch/de/p/helu-29132-einzelader-h07v-k-1-x-1-50-mm-braun-meterware-1524999.html", "10 m", 9.00, "CHF",
  "Choisi par jéjé : HELU 29132 (Conrad n° 1524999, 0.90 CHF/m). À quoi il sert : câblage 230 V à l'intérieur de l'armoire, la phase (L) : Q0 → F1 → K1 → VFD et alims. 1,5 mm² car c'est le circuit de puissance protégé par le C10."),
 ("Fil souple HELU H07V-K 1,5 mm² bleu, au mètre", CONRAD, "https://www.conrad.ch/de/p/1524998.html", "10 m", 8.50, "CHF",
  "Choisi par jéjé : HELU 29131 (Conrad n° 1524998, 0.85 CHF/m). À quoi il sert : comme le brun, mais pour le neutre (N). Bleu = neutre par convention."),
 ("Fil souple HELU H07V-K 1,5 mm² vert/jaune, au mètre", CONRAD, "https://www.conrad.ch/de/p/1524575.html", "10 m", 8.50, "CHF",
  "Choisi par jéjé : HELU 29130 (Conrad n° 1524575, 0.85 CHF/m). À quoi il sert : la terre (PE). Relie le bornier PE à la plaque de montage, à la porte, au coffret, au VFD et aux alims. Obligatoire pour la sécurité."),
 ("Fil de câblage BKL Electronic H05V-K 1 × 0,75 mm² rouge, 10 m (1502010)", CONRAD,
  "https://www.conrad.ch/fr/p/bkl-electronic-1502010-10-fil-de-cablage-h05v-k-1-x-0-75-mm-rouge-10-m-1548742.html", "10 m", 9.70, "CHF",
  "Choisi par jéjé. À quoi il sert : le +24 V du circuit de commande (alim HDR-60-24 → PiBot, boutons, bobine K1, relais, ventilateur). Petit courant : 0,75 mm² est largement suffisant. Conrad n° 1548742, 9.70 CHF (vérifié 6 déc)."),
 ("Fil de câblage BKL Electronic H05V-K 1 × 0,75 mm² noir, 10 m (1502012/10)", CONRAD,
  "https://www.conrad.ch/fr/p/1548822.html", "10 m", 8.40, "CHF",
  "Choisi par jéjé, même série que le rouge. À quoi il sert : le 0 V du circuit de commande 24 V, le retour du rouge. Conrad n° 1548822, 8.40 CHF (25 en stock le 6 déc)."),
]),
("Outils pour l'armoire", "Proposés le 6 déc (Conrad), pas encore choisis par jéjé : hors total ferme. Voir aussi achats/checklist_finale.md (frein-filet, graisse, tournevis dynamométrique).", [
 ("Pince à sertir à cliquet pour cosses isolées TOOLCRAFT 1486609 (rouge / bleu / jaune, 0,5–6 mm²)", CONRAD, "https://www.conrad.ch/fr/p/1486609.html", "1", 22.95, "CHF",
  "Reco. Sertit les cosses isolées de l'assortiment TC-12888380 ; la pince à embouts AliExpress écrase mal le manchon plastique. 404 en stock, livr. 10 déc. "
  "Version pro : Cimco 106144 (Conrad n° 809525), 103.95 CHF."),
 ("Foret étagé RUKO 101096, 6–32 mm (paliers 16 / 20 / 22,5)", CONRAD, "https://www.conrad.ch/fr/p/2205521.html", "1", 35.95, "CHF",
  "Reco. Perce presque tous les trous du coffret : 16 pour les M16, 20 pour le M20, 22,5 pour les boutons. 22 en stock, livr. 10 déc. "
  "Budget : jeu de 3 Brüder Mannesmann M54603 (Conrad n° 2138891), 17.95 CHF, trous de 22 à agrandir à 22,5 à la lime."),
 ("Lames de scie sauteuse métal Wolfcraft 8021100, tige T, tôle ≤ 3 mm, 10 pièces", CONRAD, "https://www.conrad.ch/fr/p/3805260.html", "1", 16.95, "CHF",
  "Pour les découpes du ventilateur, de la grille et de l'embase C14. Livr. annoncée le 7 janv. "
  "Plus rapide : Bosch Set Metal Advanced (Conrad n° 3757640), 12.95 CHF, livr. 10 déc. Vérifier que la scie prend la tige T."),
]),
("Mécanique (hors JLC)", "", [
 ("Vis fraisées Torx M5 × 12 inox A2, DIN 965, TOOLCRAFT", CONRAD, "https://www.conrad.ch/fr/p/889799.html", "16", 1.60, "CHF",
  "14 fixent les 2 profilés 20 × 40 sur la plaque arrière du chariot X (MP-018), + 2 de réserve. 0.10 CHF pièce, 1242 en stock (vérifié 6 déc), Conrad n° 889799. "
  "DIN 965 : tête fraisée 90° comme la DIN 7991, un peu plus petite (≈ 9,3 au lieu de 10 mm) : elle se loge dans le fraisage."),
 ("Chaîne porte-câbles du portique (axe X), 18 × 37 mm, R75, pont non ouvrable, 1 m", ALI,
  "https://de.aliexpress.com/item/32852122851.html", "1 × 1 m", 8.63, "CHF",
  "Remplace la BKLL-F37-R75-N28 de JLCMC (non commandée, sur devis). Cloudray, options « 18x37mm » + « 75 mm ». "
  "Même section intérieure (18 × 37) et même rayon (R75) que l'originale : c'est la chaîne du portique, entre le profilé du portique et le chariot X "
  "(la grande chaîne de l'axe Y, 20 séries, est déjà commandée chez JLCMC). "
  "Longueur : l'originale fait 28 maillons × 30,5 mm ≈ 855 mm ; raccourcir le mètre à ≈ 855 mm et garder les maillons en trop. "
  "Fixation à vérifier à réception : les embouts JLCMC ont 2 trous M5 fraisés à 20 mm d'entraxe, comme les 2 trous Ø 5,2 du chariot X (MP-017). "
  "Si les embouts AliExpress ont un autre entraxe (souvent 25 mm), percer un trou Ø 5,2 de plus dans MP-017 ou dans l'embout. "
  "Câbles à y passer : broche 4G1 CY, moteur Z (alim 2 × 1 + signaux), capteur(s) du chariot, palpeur : ≈ 35 mm de large en une couche, ça passe. "
  "Variantes : JFLO https://de.aliexpress.com/item/32331238273.html (21.41 CHF, trous 5,2 × 7 à 25 mm) ; "
  "https://de.aliexpress.com/item/1005007763354700.html (20.59 CHF, longueur à vérifier)."),
]),
]

# Lignes pas encore décidées : affichées, mais hors du total ferme.
A_DECIDER = ("Option :", "Kit broche", "Pince à sertir à cliquet", "Foret étagé", "Lames de scie sauteuse")


A_MESURER = ("Câble signaux Lapp", "Câble alim moteurs Lapp")


def mesurer(a):
    return a.startswith(A_MESURER)


def decide(a):
    """Vrai pour toute ligne hors total ferme (à décider ou à mesurer)."""
    return a.startswith(A_DECIDER) or mesurer(a)


def tagtxt(a):
    return "à mesurer" if mesurer(a) else "à décider"


def hors_total():
    """[(libellé, {devise: somme})] des lignes hors total ferme."""
    out = []
    for lab, f in (("À décider, hors total", lambda a: a.startswith(A_DECIDER)),
                   ("À mesurer, hors total (estimation)", mesurer)):
        t = {}
        for _, _, rows in DATA:
            for r in rows:
                if r[4] is not None and f(r[0]):
                    t[r[5]] = t.get(r[5], 0) + r[4]
        if t:
            out.append((lab, t))
    return out


RETIRE = [
 "Raspberry Pi A2, convertisseur DDR-15G-5 (G3) et support Joy-it RB-DIN-Rail : remplacés le 20 déc par le mini PC DL40N + G4 HDR-60-12. Le DDR-15G-5 (déjà acheté) reste en réserve.",
 "Plateau martyr (MDF, écrous à frapper, brides) : plus tard.",
 "Outillage de montage et d'usinage (Loctite, graisse, tournevis dynamométrique, fraises, palpeur, étau…) : voir achats/checklist_finale.md. Seuls les 3 outils pour l'armoire sont ici.",
 "Pendant PiBot et les variantes non retenues (autres alims, Rittal AX, Reichelt…) : voir l'ancienne liste `liste_achat.md`.",
]

DEJA = [
 ("JLCMC : 56 lignes (profilés, vis à billes, rails, moteurs, capteurs, visserie)", "994.43 USD"),
 ("JLCCNC : 18 références de plaques alu (22 pièces)", "755.25 USD"),
 ("TVA 8,1 % + dédouanement UPS", "à payer à la livraison"),
]


def money(p, cur):
    return "" if p is None else f"{p:,.2f} {cur}".replace(",", "’")


def totals(dec=False):
    t = {}
    for _, _, rows in DATA:
        for r in rows:
            if r[4] is not None and decide(r[0]) == dec:
                t[r[5]] = t.get(r[5], 0) + r[4]
    return t


def md():
    o = ["# Liste d'achat CNC v2 (6 déc. 2026)", "",
         "Nouvelle liste propre, sans variantes. Généré par `achats/sources/liste_v2.py` (version page : `liste_achat_v2.html`). "
         "Prix = total de la ligne, relevés en déc. 2026. Case vide = à compléter.", ""]
    for title, intro, rows in DATA:
        o += [f"## {title}", ""]
        if intro:
            o += [intro, ""]
        o += ["| Article | Fournisseur | Lien | Qté | Prix | Notes |", "|---|---|---|---|---|---|"]
        for a, f, u, q, p, c, n in rows:
            link = f"[lien]({u})" if u and u != "-" else ""
            tag = f" **({tagtxt(a)})**" if decide(a) else ""
            o.append(f"| {a}{tag} | {f} | {link} | {q} | {money(p, c)} | {n} |")
        o.append("")
    t = totals()
    o += ["## Total (lignes chiffrées)", ""]
    for c, v in t.items():
        o.append(f"- **{v:,.2f} {c}**".replace(",", "’"))
    for lab, d in hors_total():
        o.append(f"- {lab} : " + " + ".join(money(v, c) for c, v in d.items()) + (" (broche + VFD, outils pour l'armoire, options bouton PC, rail DIN du PC)" if lab.startswith("À décider") else " (câbles de chaîne, à mesurer sur la machine montée)"))
    o += ["", "Sans les ports Galaxus et AliExpress, et sans le prix des 15 presse-étoupes M16 (à reporter).", "",
          "## Retiré pour l'instant", ""] + [f"- {x}" for x in RETIRE]
    o += ["", "## Déjà commandé (pour mémoire, hors total)", ""] + [f"- {a} : {p}" for a, p in DEJA]
    return "\n".join(o) + "\n"


def htm():
    e = html.escape
    t = totals()
    parts = []
    for title, intro, rows in DATA:
        st = {}
        for r in rows:
            if r[4] is not None and not decide(r[0]):
                st[r[5]] = st.get(r[5], 0) + r[4]
        s = " + ".join(f"{v:.2f} {c}" for c, v in st.items())
        tr = []
        for a, f, u, q, p, c, n in rows:
            link = ('—' if u == "-" else f'<a href="{e(u)}" target="_blank" rel="noopener">ouvrir</a>') if u else ('<span class="todo">à compléter</span>' if f else '—')
            price = e(money(p, c)) if p is not None else '<span class="todo">—</span>'
            tag = f' <span class="dec">{tagtxt(a)}</span>' if decide(a) else ""
            tr.append(f"<tr><td><input type=checkbox></td><td class=art>{e(a)}{tag}</td><td>{e(f) or '—'}</td><td>{link}</td>"
                      f"<td class=q>{e(q)}</td><td class=p>{price}</td><td class=n>{e(n)}</td></tr>")
        sub = f'<span class="sub">{s}</span>' if s else ""
        parts.append(f"<h2>{e(title)} {sub}</h2>" + (f"<p class=intro>{e(intro)}</p>" if intro else "") +
                     "<table><colgroup><col style=width:32px><col style=width:26%><col style=width:11%><col style=width:7%><col style=width:6%><col style=width:9%><col></colgroup><thead><tr><th></th><th>Article</th><th>Fournisseur</th><th>Lien</th><th>Qté</th><th>Prix</th><th>Notes</th></tr></thead><tbody>"
                     + "".join(tr) + "</tbody></table>")
    tot = " + ".join(f"{v:,.2f} {c}".replace(",", "’") for c, v in t.items())
    dec = "".join(f"{lab} : " + " + ".join(f"{v:.2f} {c}" for c, v in d.items())
                  + (" (broche + VFD, outils pour l'armoire, options bouton PC, rail DIN du PC)" if lab.startswith("À décider") else " (câbles de chaîne, à mesurer sur la machine montée)") + "<br>"
                  for lab, d in hors_total())
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Liste d'achat CNC v2</title>
<style>
body{{font:14px/1.45 system-ui,sans-serif;margin:0 auto;max-width:1300px;padding:24px;color:#1d1d1f;background:#fafafa}}
h1{{margin:0 0 4px}} h2{{margin:32px 0 8px;font-size:18px}} .sub{{font-weight:400;color:#666;font-size:14px;margin-left:8px}}
.intro,.lead{{color:#555;margin:4px 0 10px}}
.total{{background:#fff;border:1px solid #ddd;border-radius:8px;padding:12px 16px;margin:16px 0;font-size:16px}}
table{{width:100%;table-layout:fixed;border-collapse:collapse;background:#fff;border:1px solid #e3e3e3}}
th,td{{text-align:left;vertical-align:top;padding:7px 9px;border-bottom:1px solid #eee}}
th{{background:#f2f2f2;font-weight:600;font-size:13px}} td.art{{font-weight:500;min-width:220px}}
td.q,td.p{{white-space:nowrap}} td.p{{text-align:right}} td.n{{color:#444;font-size:13px;max-width:520px}}
.dec{{background:#fff1d6;color:#8a5300;border-radius:4px;padding:1px 6px;font-size:12px;font-weight:600;white-space:nowrap}}
.todo{{color:#b26b00;font-style:italic}} a{{color:#0b62c4}}
tr:has(input:checked) td{{color:#999;text-decoration:line-through}}
ul{{color:#444}}
</style></head><body>
<h1>Liste d'achat CNC v2</h1>
<p class=lead>6 déc. 2026. Liste propre sans variantes. Coche une ligne quand elle est commandée (non enregistré). Généré par <code>achats/sources/liste_v2.py</code>.</p>
<div class=total>Total des lignes chiffrées : <b>{tot}</b><br>{dec}<small>Sans les ports Galaxus et AliExpress, et sans le prix des 15 presse-étoupes M16 (à reporter).</small></div>
{''.join(parts)}
<h2>Retiré pour l'instant</h2><ul>{''.join(f'<li>{e(x)}</li>' for x in RETIRE)}</ul>
<h2>Déjà commandé (pour mémoire, hors total)</h2><ul>{''.join(f'<li>{e(a)} : {e(p)}</li>' for a, p in DEJA)}</ul>
</body></html>
"""


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    open(os.path.join(d, "liste_achat_v2.md"), "w").write(md())
    open(os.path.join(d, "liste_achat_v2.html"), "w").write(htm())
    print(totals())
