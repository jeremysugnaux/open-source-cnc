# Laser de gravure / découpe (diode 450 nm)

État au 6 déc 2026 : **recommandation, rien n'est commandé.** Prix relevés sur de.aliexpress.com (CHF, livraison Suisse, « Kostenloser Versand » affiché ; TVA/frais d'import à vérifier au panier). Le prix affiché en recherche peut être celui de la variante la moins chère : choisir la bonne variante (puissance, prise EU) avant de payer.

## Recommandation

| | Module | Puissance optique | Prix | Avis | Lien |
|---|---|---|---|---|---|
| **Reco** | LASER TREE **K40** (8 diodes, air assist intégré) | 40–46 W | 552.67 CHF | 5 ★, 51 vendus | https://de.aliexpress.com/item/1005006103101556.html |
| Alternative | LASER TREE **K30** (6 diodes) | 30 W+ | 376.69 CHF | 4.8 ★, 104 vendus | https://de.aliexpress.com/item/1005005249341627.html |
| (plus léger) | LASER TREE K20 (4 diodes) | ≈ 20 W | 252.99 CHF | 5 ★, 110 vendus | https://de.aliexpress.com/item/1005006519229714.html |

Pourquoi Laser Tree : la série K annonce la **puissance optique** (pas la puissance électrique « 80 W » des modules à 30 CHF), a un driver intégré, une entrée TTL/PWM et un manuel public. Éviter les annonces « 40W 80W » à 30–70 CHF : 40/80 W = puissance électrique, 5–10 W optiques réels.

### Fiche K40 / K30 (manuel Laser Tree LT-K)

| | K40 | K30 |
|---|---|---|
| Longueur d'onde | 450 nm ± 10 | 450 nm ± 10 |
| Alim | 24 V 6 A (adaptateur 24 V 8 A fourni, prise EU) | 24 V 5 A |
| Commande | TTL/PWM 0–5 kHz, connecteur 2EDG 3,81 3 broches (24 V, GND, PWM) | idem |
| Spot | 0,16 × 0,19 mm à 100 % | — |
| Distance focale | 40 mm, levier de mise au point fixe | 40 mm |
| Air assist | buse intégrée, tuyau Ø8×5, pompe ≥ 27 L/min conseillée | tuyau Ø6×4 |
| Taille / poids | 73 × 68 × 147 mm, 900 g | 64 × 66 × 134 mm, 710 g |
| Fixation | queue d'aronde 115 mm + plaque coulissante percée | idem |
| Découpe annoncée (1 passe) | 9 mm MDF, 20 mm contreplaqué tilleul, 30 mm pin (lent) | — |
| Divers | croix rouge de positionnement, affichage température, alarme > 55 °C | idem |

Ne grave pas : métal nu (sauf marquage inox avec produit), verre/acrylique transparent. Jamais de PVC (chlore).

## À ajouter

| Article | Prix | Lien |
|---|---|---|
| Pompe air assist Laser Tree 24 V, 10–30 L/min | 52.99 CHF | https://de.aliexpress.com/item/1005005513391304.html |
| Lunettes OD6+ 190–540 nm, CE EN207 (couvrent 450 nm) — **2 paires** | 20.43 CHF | https://de.aliexpress.com/item/1005007806413497.html |
| Alt. lunettes LSG-9 190–490 nm OD6+ | 15.36 CHF | https://de.aliexpress.com/item/1005002710644073.html |
| Vitres de protection de rechange K20/K30/K40 | 15.49 CHF | https://de.aliexpress.com/item/1005006972465077.html |

Si un compresseur d'atelier est disponible, il remplace la pompe (détendeur + filtre, ≈ 0,3–1 bar).

## Montage sur la machine

- **En parallèle, à côté de la broche** : équerre alu vissée sur la plaque broche (MP-014), laser dans sa queue d'aronde → réglage en hauteur et retrait en 1 minute.
- **Retirer le laser pendant le fraisage** (copeaux, poussière et lubrifiant salissent la vitre et les ventilateurs) et **retirer la fraise pendant le laser** (elle descend plus bas que le foyer).
- Décalage XY laser ↔ broche : le mesurer une fois (graver un point, percer un point) et le mettre en décalage d'outil / origine dans LightBurn ou en G-code. Prévoir de perdre ≈ 70–80 mm de course dans la direction du décalage.
- Le câble 3 fils (24 V, GND, PWM) et le tuyau d'air passent dans la chaîne porte-câbles ; câble blindé pour le PWM, loin du câble broche.

## Électronique (PiBot V5.88 Ultra / FluidNC)

- La PiBot annonce « Spindle/laser control via PWM, 0–10 V, relay, or Modbus RTU » : le PWM 5 V va sur l'entrée TTL du K40.
- **À vérifier sur le brochage PiBot** : si la sortie 0–10 V (qui pilote le VFD dans le schéma rév. B) est générée à partir du même GPIO que le PWM, passer le VFD en **Modbus RS485** (déjà prévu en option sur le schéma) pour libérer le PWM pour le laser.
- Alim : le K40 tire 6 A sous 24 V, trop pour la HDR-60-24 (60 W) de l'armoire. Utiliser l'adaptateur 24 V 8 A fourni (ou une alim 24 V ≥ 200 W sur rail DIN) **en aval de K1**, pour que l'arrêt d'urgence coupe aussi le laser.

### FluidNC

FluidNC gère plusieurs « spindles », chacun sur une plage de numéros d'outil : `M6 T<n>` choisit la broche ou le laser. Exemple (pins à remplacer par ceux du wiki PiBot) :

```yaml
10V:              # VFD de la broche (ou Huanyang: si passage en Modbus)
  tool_num: 0
  # ... pins 0–10 V / relais selon le wiki PiBot
Laser:
  pwm_hz: 1000          # le K40 accepte 0–5 kHz
  output_pin: gpio.XX   # sortie PWM 5 V de la PiBot
  enable_pin: NO_PIN
  disable_with_s0: false
  s0_with_disable: true
  tool_num: 100
  speed_map: 0=0.000% 1000=100.000%   # S1000 = 100 % dans LightBurn
```

- Le type `Laser` active le **mode laser** : le faisceau est coupé en déplacement rapide (G0) et à l'arrêt.
- **M4 = puissance dynamique** (ajustée à la vitesse réelle, idéal pour graver), **M3 = puissance constante** (découpe).
- Logiciel : LightBurn (profil GRBL, S max = 1000), ou LaserGRBL (gratuit).

## Sécurité (obligatoire)

- **Lunettes OD5+ minimum à 450 nm**, idéalement OD6+ certifiées EN207, pour toute personne présente. Les lunettes vertes/oranges « fournies » ne suffisent pas toujours. La fenêtre anti-bleue du module ne protège pas des reflets.
- **Capot / enceinte opaque au bleu** (panneaux orange ou rouge spécial laser, ou opaques) autour de la zone de travail, avec **extraction des fumées** vers l'extérieur (bois, MDF, acrylique dégagent des fumées toxiques).
- **Arrêt d'urgence** : l'alim 24 V du laser derrière K1 (voir ci-dessus).
- **Capteur de porte** : contact NC sur la porte du capot → entrée « Door » de FluidNC (`safety_door_pin`) ou en série dans la boucle d'AU. Porte ouverte = laser coupé.
- Jamais de laser sans surveillance (risque d'incendie), extincteur CO₂ à portée, martyr non combustible ou nid d'abeille alu sous les découpes.
- Classe 4 : pas de personnes/animaux non protégés dans la pièce.

Sources : manuel Laser Tree LT-K (https://manuals.plus/ae/1005006136778167), fiche PiBot V5.88 Ultra (https://www.tindie.com/products/pibot/pibot-v588-ultra-esp32-s3-61-axis-cnc/), wiki FluidNC spindles (https://github-wiki-see.page/m/Longus/FluidNC/wiki/Fluid-Spindle-Setup).
