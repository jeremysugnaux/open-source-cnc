# Fiches techniques des composants de l'armoire

Les PDF n'ont pas pu être téléchargés automatiquement (accès bloqué depuis l'environnement de Claude).
Liens vers les fiches utilisées pour le plan d'implantation :

| Composant | Fiche | Ce qui en a été tiré |
|---|---|---|
| Plaque de montage Rittal 5051.376 (AX 500×700) | https://www.rittal.com/pdf-creator/variant/ua-en/5051376 | 450 × 675 × 2,5 mm |
| Armoire Rittal AE 1057.500 (même taille que AX 1057.000) | https://docs.rs-online.com/6b9f/A700000015135759.pdf | plaque 449 × 670 mm, 1 plaque passe-câbles |
| Plaque passe-câbles Rittal 2576.100 | https://uk.rs-online.com/web/p/enclosure-covers-plates/2260259 | ≈ 401 × 221 mm |
| Mean Well XDR-240 (G1, 36 V) | https://www.mouser.lt/pdfDocs/XDR-240-spec.pdf | 40 × 125,2 × 116 mm, bornes FG/L/N, +V/−V |
| Mean Well HDR-60 (G2, 24 V) | https://www.meanwell.com/Upload/PDF/HDR-60/HDR-60-SPEC.PDF | 52,5 × 90 × 54,5 mm (revérifié sur conrad.ch le 6 déc) |
| Finder série 22 (K1, 22.32) | https://cdn.findernet.com/app/uploads/T2232_34TEN.pdf | largeur 17,5 mm, module aux. 022.33 (2 NO) possible |
| Finder 22.32 notice | https://cdn.findernet.com/app/uploads/IB2232EN.pdf | montage, bornes |
| Finder série 38 (KA1, 38.51) | https://cdn.findernet.com/app/uploads/S38EN.pdf | 6,2 mm de large |
| PiBot V5.88 Ultra (A1) | https://www.tindie.com/products/pibot/pibot-v588-ultra-esp32-s3-61-axis-cnc/ | PCB 146,5 × 87 mm, 4 trous Ø 3,5, alim 12–24 V |
| VFD Huanyang 2,2 kW (U1) | https://www.mycncuk.com/archive/index.php/t-13369.html | ≈ 130 × 175 × 175 mm (forum, à mesurer) ; 50 mm latéral / 120 mm vertical conseillés |
| Grille de sortie Elmeko GV 80 | https://assets.sparepartsnow.de/product-assets/160948/de/GV_80_data-sheet.pdf | découpe 68 × 68 mm, filtre G2, IP54 · Conrad n° 2267215, 16.95 CHF |
| Ventilateur Elmeko LV 80 (E1) | https://www.conrad.ch/de/p/elmeko-lv-80-24v-dc-filterluefter-24-v-dc-2-6-w-b-x-h-x-t-80-x-80-x-44-5-mm-piece-1-st-2267197.html | 80 × 80 × 44,5 mm |

À compléter avec les notices reçues (VFD, PiBot, Q0 TC-LW26-20, disjoncteur C10).

## Fiches Conrad (relevé du 6 déc 2026)

Lues dans le navigateur, cotes reportées dans [`../dimensions_composants.md`](../dimensions_composants.md).

| Composant | Fiche | Ce qui en a été tiré |
|---|---|---|
| XDR-240E-36 (Conrad 3431212) | https://asset.conrad.com/media10/add/160267/c1/-/en/003431212DS00/fiche-technique-3431212-mean-well-xdr-240e-36-alimentation-rail-din-consommation-veille-12-w-36-v-666-a-240-w-contenu-1-pcs.pdf | 40 × 124,2 × 116, montage vertical, déclassement > 50 °C |
| Manuel d'installation série XDR-E | https://www.simpex.ch/wp-content/uploads/2025/07/XDR-E_EN.pdf | dégagements 40 haut / 20 bas / 5 côtés |
| Manuel d'installation série HDR | https://mod.barthelme.de/shared/products/manuals/Installation_Manual_HDR_DIN_rail_30_60_100.pdf | mêmes dégagements |
| HDR-60-24 (Conrad 1894079) | https://asset.conrad.com/media10/add/160267/c1/-/en/001894079DS01/fiche-technique-1894079-alimentation-rail-din-mean-well-hdr-60-24-24-vdc-25-a-60-w-nbr-de-sorties1-x.pdf | 52,5 × 90 × 54,5 |
| Finder 22.32 (Conrad 1217470) | https://asset.conrad.com/media10/add/160267/c1/-/en/001217470DS00/fiche-technique-1217470-contacteur-finder-223200244320-223200244320-2-no-t-2000-w-24-vdc-24-vac-25-a-convient-pour-marque-relais.pdf | 17,5 × 84 × 60,8 ; 9 mm entre contacteurs (notice IB2232) |
| Finder 38.51 (Conrad 503116) | https://asset.conrad.com/media10/add/160267/c1/-/fr/000503116DS01/fiche-technique-503116-module-relais-finder-385100240060-tension-nominale-24-vdc-24-vac-courant-de-commutation-max-6-a-1-inverseur.pdf | 6,2 × 87,9 × 75,6 |
| TRU TC-LW26-20 (Conrad 3758672) | https://asset.conrad.com/media10/add/160267/c1/-/en/003758672DS00/fiche-technique-3758672-tru-components-tc-lw26-20-20gs04-2-commutateur-a-cames-20-a-690-v-1-x-90-jaune-rouge-1-pcs.pdf | façade 65 × 65, perçage Ø 10 + 4 × Ø 4,2 sur 48 × 48, corps 43 × 44 |
| Embase C14 TRU TC-10088384 (Conrad 2522096) | https://asset.conrad.com/media10/add/160267/c1/-/gl/002522096DS00/fiche-technique-2522096-tru-components-tc-10088384-connectique-pour-appareils-refrigerants-c14-embase-male-verticale-nombre-total-de-poles-3-10.pdf | à encliqueter, découpe 27,5 × 19,8–20,1 selon tôle |
| Elmeko LV 80 (Conrad 2267197) | https://asset.conrad.com/media10/add/160267/c1/-/gl/002267197DS00/fiche-technique-2267197-elmeko-lv-80-24v-dc-ventilateur-a-filtre-24-vdc-26-w-l-x-h-x-p-80-x-80-x-445-mm-piece-1-pcs.pdf | découpe 68 × 68, 40,5 à l'intérieur, 12 m³/h avec GV 80 |
| Elmeko GV 80 (Conrad 2267215) | https://asset.conrad.com/media10/add/160267/c1/-/gl/002267215DS00/fiche-technique-2267215-elmeko-gv-80-filtre-dechappement-l-x-h-x-p-80-x-80-x-16-mm-piece-1-pcs.pdf | découpe 68 × 68 |
| Pizzato ES AC31003 (Conrad 701404) | https://asset.conrad.com/media10/add/160267/c1/-/en/000701404DS02/fiche-technique-701404-pizzato-elettrica-es-ac31003-arret-durgence-en-boitier-250-vac-6-a-1-nf-r-ip67-1-set.pdf | boîtier 80 × 72 × 56 (conrad.ch) |
| Schneider XB5AA31 / XB5AA42 (Conrad 449790 / 449877) | https://www.conrad.ch/fr/p/449790.html | perçage Ø 22,5, pas de PDF sur Conrad |
| Plaque Rittal KX 1571.800 | https://www.rittal.com/pdf-creator/variant/uk-en/1571800 | 375 × 385 × 2 réels |
