# Écran tactile 27" pour piloter la CNC (12 déc. 2026)

Rien n'est commandé. Prix relevés le 12 déc. 2026 (TVA comprise, livraison gratuite sauf mention).

## Besoin

- Interface web maison (dossier `interface/`) affichée en plein écran, pilotée au doigt.
- Source vidéo : Raspberry Pi 4 dans l'armoire (sortie micro-HDMI) ou le PC Windows.
- Atelier : copeaux, poussière de MDF, un peu d'huile. La machine a un capot (PR #18/#19/#20), donc l'écran reste hors de la zone de projection.

## Ce que le Pi 4 peut afficher

| Résolution | Pi 4 | Remarque |
|---|---|---|
| 1920×1080 à 60 Hz | oui, sans réglage | résolution native des 27" « Full HD » : la meilleure option pour le Pi |
| 2560×1440 à 60 Hz | oui (HDMI 2.0, horloge pixel ≈ 241 MHz, sous la limite par défaut) | 78 % de pixels en plus à calculer : la vue 3D Three.js de l'interface sera plus lente |
| 3840×2160 | 30 Hz seulement (60 Hz avec `hdmi_enable_4kp60=1` et plus de chauffe) | à éviter |

Sur un 27", le 1080p donne 82 ppi : un peu gros pour du bureau, parfait pour de gros boutons tactiles lus à 60–80 cm. **Conclusion : 1080p pour le Pi 4.** Le 1440p n'a d'intérêt que si l'écran est surtout branché au PC.

Le tactile de tous les modèles ci-dessous est un capacitif projeté (PCAP) 10 points qui se présente en USB HID : Linux (pilote `hid-multitouch`), Raspberry Pi OS Bookworm et Windows le reconnaissent sans pilote ni calibrage.

## Modèles comparés

| # | Modèle | Type | Rés. | Entrées | Alim. | Façade | Fixation | Prix CHF | Où |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **iiyama ProLite T2755MSC-B1** | grand public / pro | 1080p IPS | HDMI, DP, USB-B (tactile + hub 2× USB 3.2) | interne 230 V, 30 W | verre collé bord à bord 7H, anti-traces | VESA 100, pied inclinable 15°/70° | **351.–** | [Digitec](https://www.digitec.ch/en/s1/product/iiyama-tft-t2755msc-686cm-ips-pcap-1920-x-1080-pixels-27-monitor-42283477) (>10 en stock, livr. 15.12) |
| 2 | iiyama ProLite T2755QSC-B1 | grand public / pro | 1440p IPS 75 Hz | HDMI, DP, USB-B (+ hub), stylet MPP 2.0 | interne 230 V, 35 W | verre collé 7H | VESA 100, même pied | 409.– | [Digitec](https://www.digitec.ch/en/s1/product/iiyama-prolite-t2755qsc-b1-2560-x-1440-pixels-27-monitor-45563846) (4 en stock) |
| 3 | ViewSonic TD2760 | grand public | 1080p VA | HDMI, DP, VGA, USB | interne | verre | VESA, pied inclinable | 474.– | [Digitec](https://www.digitec.ch/en/s1/product/viewsonic-td2760-1920-x-1080-pixels-27-monitor-12281232) (vendeur tiers DE, livr. 16–18.12) |
| 4 | iiyama ProLite TF2738MSC-B2 | industriel « open frame » | 1080p IPS | HDMI, DP, DVI, USB | interne | IPX1 seulement, une fois encastré | pattes d'encastrement (caisson à fabriquer) | 543.– | [Digitec](https://www.digitec.ch/en/s1/product/iiyama-prolite-tf2738msc-b2-1920-x-1080-pixels-27-monitor-17743428) |
| 5 | **Beetronics 27TS7M** | industriel boîtier métal | 1080p | HDMI, DP, VGA, **USB-C** (vidéo + tactile sur un câble) | **10–36 V DC** (20 W), adaptateur 19 V fourni | **IP65 en façade**, verre trempé IK08 | VESA 100 | 789.– | [beetronics.ch](https://www.beetronics.ch/c-anwendung/vga/27-zoll), [fiche](https://beetronics.eu/27-inch-touchscreen) |

Écarté : Acer PE270KT (599.99, 4K : le Pi 4 ne le pilote qu'à 30 Hz, et épuisé). Dell C2723H : épuisé.

## Grand public contre industriel

- **Grand public (1, 2, 3)** : deux à trois fois moins cher, pied fourni, mais alimentation 230 V interne et grilles d'aération au dos et au-dessus : la poussière fine de MDF peut y entrer avec le temps. Le verre collé bord à bord des iiyama (sans rebord où s'accumulent les copeaux) se nettoie bien et tient les doigts gras. Pas d'indice IP.
- **Industriel (4, 5)** : façade étanche et boîtier fait pour la poussière. Le TF2738MSC n'est étanche qu'encastré dans un panneau, ce qui demande de fabriquer un caisson : peu pratique ici. Le Beetronics est prêt à l'emploi (VESA, façade IP65, métal) et accepte le 24 V de l'armoire, mais coûte 2,2 fois le iiyama.

**Pour cet atelier** (écran hors de la zone de copeaux grâce au capot, pas de lubrification par brouillard), un grand public à verre collé suffit. Le Beetronics devient intéressant si l'écran doit rester à côté d'une machine sans capot, ou en cas d'arrosage.

## Choix recommandé

**iiyama ProLite T2755MSC-B1 (1) sur bras mural à ressort**

| Article | Prix CHF | Lien |
|---|---|---|
| iiyama ProLite T2755MSC-B1, 27" 1080p PCAP 10 points | 351.– | [Digitec 42283477](https://www.digitec.ch/en/s1/product/iiyama-tft-t2755msc-686cm-ips-pcap-1920-x-1080-pixels-27-monitor-42283477) |
| Bras mural à ressort Digitus, VESA 75/100, jusqu'à 9 kg (écran 5,8 kg) | 25.90 | [Digitec 20699217](https://www.digitec.ch/de/s1/product/digitus-assmann-elektronische-einzelgasfeder-monitor-wandhalterung-wand-32-monitor-halterung-20699217) |
| Câble micro-HDMI → HDMI 3 m (si le Pi pilote l'écran) | ≈ 10.– | à choisir selon la distance armoire → écran |
| Rallonge USB-A → USB-B 3 m blindée avec ferrites (tactile) | ≈ 8.– | idem (le câble USB fourni fait 1,5 m) |
| **Total** | **≈ 395.–** | |

Pourquoi : 1080p natif du Pi 4, verre collé 7H facile à nettoyer, 10 points, VESA 100, alimentation interne (un seul câble secteur), hub USB pour brancher un clavier, en stock en Suisse. Le pied reste utilisable sur un établi si on renonce au bras. Le bras à 25.90 est un premier prix : appuyer sur un écran tactile fait bouger un bras léger. Si ça gêne, prendre un bras plus rigide ou une fixation murale fixe inclinable.

Alternative si on veut l'écran collé à la machine ou le passer en 24 V : **Beetronics 27TS7M** (789.–).

## Câblage et précautions

- **Pi 4** : micro-HDMI 0 (le plus proche de l'USB-C) → HDMI de l'écran ; USB de l'écran → un port USB du Pi pour le tactile. Rien à configurer : l'écran annonce 1920×1080 et Chromium en mode kiosque prend tout l'écran.
- **Longueurs** : HDMI passif ≤ 5 m et USB 2.0 ≤ 5 m. Au-delà, câbles actifs. Si l'armoire est loin du poste de travail, une option est de laisser le Pi dans l'armoire et de brancher un mini-PC ou le PC portable à côté de l'écran (l'interface est une page web).
- **CEM** : faire passer HDMI et USB loin des câbles moteurs et du câble broche du variateur, câbles blindés, ferrite côté Pi. Un tactile USB qui se déconnecte au démarrage de la broche est le symptôme typique.
- **Protection** : film de protection mat pour écran 27" possible, et un chiffon microfibre. Ne pas souffler à l'air comprimé vers les grilles d'aération.
- **Alimentation** : l'iiyama se branche sur une prise 230 V de l'atelier (30 W). Le Beetronics pourrait être alimenté par l'alimentation 24 V de l'armoire (20 W), à vérifier contre la réserve de cette alimentation.

## Sources

- iiyama T2755MSC-B1, fiche constructeur : https://iiyama.com/ie_en//prolite-t2755msc-b1
- iiyama T2755QSC-B1, fiche constructeur : https://iiyama.com/gl_en/products/prolite-t2755qsc-b1
- Beetronics 27TS7M : https://beetronics.eu/27-inch-touchscreen
- Pages produit Digitec citées dans les tableaux.
