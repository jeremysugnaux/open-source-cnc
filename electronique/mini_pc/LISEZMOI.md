# Mini PC de l'armoire (A2) : Shuttle DL40N

Rév. G du 20 déc. 2026. Le mini PC remplace le Raspberry Pi 4 et son convertisseur 5 V (G3). Il fait tourner le serveur de l'interface web (`interface/`), envoie le G-code à la PiBot en USB et affiche l'interface sur l'écran tactile 27" (`achats/ecran_tactile_27.md`). Le laptop ouvre la même interface par le réseau (traversée RJ45 X4). Schéma : folio 10 de `../qet/armoire_CNC.qet`.

## Pourquoi le DL40N

Comparé le 20 déc. sur Galaxus.ch (prix CHF) :

| Modèle | Prix | Pour | Contre |
|---|---|---|---|
| **Shuttle DL40N** (N150), barebone | 204 + RAM + SSD ≈ **400** | sans ventilateur, 2 × LAN Intel i226 (pilote Linux de base), entrée **12 V** ou 19 V, kit rail DIN DIR01, cavalier JP1 « démarre au retour du courant », 2 × COM RS232, 24 h/24 | 190 × 165 × 43 mm, RAM DDR5 chère |
| Shuttle NE10N (N100), barebone | 182 + RAM DDR4 + SSD ≈ 297 | sans ventilateur, petit (135 × 115 × 39), VESA fourni | 1 seul LAN (Motorcomm YT6801, pilote Linux mal supporté), 19 V seulement, livré début janvier |
| Minix Neo Z150-0dB, complet 16/512 | 464 | prêt à l'emploi | le plus cher, livré 2–12 janv. |

Écartés : Shuttle NC50N et ASUS PN42 (ventilateur).

## Dans la boîte / à acheter

- Fourni : bloc secteur 65 W 19 V + cordon, 2 équerres VESA 75/100 + 4 vis M4 × 10, pads thermiques RAM et SSD, câble SATA monté pour une baie 2,5".
- À acheter : RAM **DDR5 SO-DIMM** (8 Go suffisent), un SSD (M.2 2280 ou 2,5" SATA de récupération). Pas de système : Debian (gratuit).
- Armoire : alim **G4 Mean Well HDR-60-12** (rail DIN, 54 W) sur X1:L3 / N3, avant K1 (classe II : pas de borne de terre), et un cordon jack DC 5,5 × 2,5 mm à fils nus. Le PC tire ≈ 10–25 W : 54 W suffisent. Le bloc 19 V fourni reste en secours (essais sur l'établi).
- Traversées : X4 RJ45 (laptop), **X5 USB** (tactile de l'écran) et **X6 HDMI** Neutrik NAHDMI-W (écran). Câbles de l'écran : 2–3 m.

Liste et liens : `achats/liste_achat_v2.md`, section « Mini PC de l'armoire ».

## Montage

- Le PC fait 190 × 165 × 43 mm : il ne tient pas sur le rail 4 du plan rév. E (151 mm libres en hauteur). Emplacement : voir le plan d'implantation.
- Sans ventilateur : laisser de l'air autour des ailettes (5 cm), ne pas le coller au VFD. 0–40 °C : le ventilateur d'armoire et son thermostat suffisent.
- Régler G4 à **12,0 V** à vide (potentiomètre V.adj) avant de brancher le PC : le DL40N accepte 12 V ±5 % (11,4–12,6 V).
- 0 V du 12 V : il rejoint la terre par le câble USB (PiBot), mais aussi par le HDMI et l'écran. C'est sans danger ; si l'USB décroche quand la broche tourne, ajouter un isolateur USB entre le PC et la PiBot.

## BIOS (touche Suppr au démarrage)

1. **Power Management Configuration** → « Power-on after power fail » = **Power On**. Plus sûr encore : retirer le cavalier **JP1** (le PC démarre dès qu'il a du courant). Ainsi : Q0 sur ON → le PC démarre seul.
2. COM1 en **RS232** (pas RS422/485) si le bouton S4 est monté.
3. Démarrage sur clé USB pour installer Debian.

## Système et interface

1. Installer **Debian 13** (ou Ubuntu 24.04) avec l'utilisateur `cnc`, sans bureau lourd. Pour l'écran tactile : bureau léger + Chromium en mode kiosque sur `http://localhost:8000` (lancé à l'ouverture de session automatique).
2. Installer Node.js LTS et cloner ce dépôt dans `/home/cnc/open-source-cnc`, puis `npm ci` dans `interface/`.
3. `sudo sh electronique/mini_pc/install.sh` : services `cnc-interface` (serveur Node sur le port 8000, ouvert au réseau pour le laptop) et `cnc-arret` (bouton S4), droits sur `/dev/ttyUSB0` (groupe `dialout`).
4. PiBot : câble USB-A → USB-C sur le port **CP2102** de la PiBot (le même qu'avec le Pi). Il apparaît en `/dev/ttyUSB0`.
5. Réseau : LAN1 → X4 (laptop). LAN2 libre (réseau de la maison, mises à jour). Le Wi-Fi n'est pas monté (option Shuttle WLN-M12).

## Bouton « Arrêt PC » S4 et LED (option)

Le mini PC n'a pas de GPIO : le bouton et la LED passent par le **port série COM1** (SUB-D 9 à l'arrière). Câblage (folio 10) :

| COM1 | Vers | Rôle |
|---|---|---|
| 4 DTR | S4, contact NO | mis à « actif » par le script (+6…+12 V) |
| 6 DSR | S4, autre côté | lu par le script : appui = actif |
| 7 RTS | diode V1 1N4148 → K2 A3+ | allume la LED H4 par le relais statique K2 |
| 5 GND | K2 A4− | |

Niveaux RS232 (±12 V) : **jamais de 24 V sur le port COM**. La diode V1 bloque la tension négative de RTS au repos (le SSR-41FDD accepte 3–32 V en commande). Appui de 3 s = arrêt propre. La LED : lent = démarrage, fixe = prêt, double battement = PiBot absente, rapide = arrêt en cours, éteinte = arrêté. Pour redémarrer le PC après un arrêt par S4 : Q0 OFF puis ON (avec JP1 retiré) ou le bouton marche à l'avant du PC.

Dans le câble du pupitre, les fils « GPIO3 » et « GND Pi » deviennent « DTR (4) » et « DSR (6) ». K2 reste dans l'armoire.

À tester à la réception : niveau réel de RTS sous la charge du SSR (il faut ≥ 3 V). Si la LED ne s'allume pas, remplacer K2 par un petit relais 12 V ou alimenter par la broche 9 (5/12 V réglable au BIOS, 500 mA).

## Le Raspberry Pi

Le dossier `../raspberry_pi/` reste pour mémoire. Le convertisseur DDR-15G-5 déjà acheté est en réserve.
