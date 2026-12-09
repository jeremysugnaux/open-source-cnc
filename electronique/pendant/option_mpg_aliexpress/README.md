# Option : volant MPG à main AliExpress + petit ESP32 (proposé par jéjé le 9 déc. 2026)

Article : [AliExpress 1005011862980552](https://de.aliexpress.com/item/1005011862980552.html) — « 4-Achsen / 6-Achsen
CNC-Handrad MPG », 100 impulsions/tour, sélecteur d'axe, sélecteur de pas x1/x10/x100, arrêt d'urgence, câble
spiralé, versions 5 V ou 24 V. Lu le 9 déc. : **13.54 CHF** (prix nouvel acheteur, 1 pièce max ; 30.56 sinon)
+ **21.43 CHF de port** standard, livraison 26 déc. – 10 janv. Vendeur « Millin Shtrs Shop Store », 25 ventes,
2 avis (qui parlent d'autres variantes) : fiche peu fiable, la notice de câblage est à demander / lire à réception.

## Est-ce que ça marche avec la PiBot ?

**Pas directement.** FluidNC n'a pas d'entrée pour un volant (pas de lecture A/B ni de sélecteurs). Ni FluidDial ni
ESP3D-X ne savent lire ce type de boîtier. **En bricolant, oui, et c'est simple** : un ESP32 à ≈ 5 CHF lit le
volant et les sélecteurs, et envoie des ordres de jog (`$J=G91 X0.01 F…`) à la PiBot par son port RJ12 (UART),
exactement comme un pendant. Le croquis Arduino est prêt : `mpg_fluidnc.ino` (non testé).

```
volant AliExpress ──câble spiralé── ESP32 DevKit ──RJ12 (TX, RX, GND)── PiBot V5.88
 A, B (5 V)      → diode + pull-up 3,3 V → GPIO 34/35
 axe X/Y/Z/4     → GPIO 25/26/27/14 (contacts vers COM = GND)
 pas x1/x10/x100 → GPIO 32/33/13
 +5 V / 0 V      ← module buck 24→5 V (bornier X3)
```

- Prendre la version **5 V** et **4 axes**. Chaque sortie A/B arrive sur l'ESP32 par une diode BAT85 (cathode côté
  volant) avec une pull-up 4,7 k vers 3,3 V : l'ESP32 ne voit jamais 5 V, et ça marche que les sorties soient
  NPN ou push-pull.
- L'ESP32 et le buck tiennent dans un petit boîtier imprimé près de l'armoire (ou dans l'armoire).
- Côté FluidNC : la même section `uart1` + `uart_channel1` que pour le pendant à écran
  (`../firmware/config_fluidnc_pendant.yaml`), `report_interval_ms` peut rester à 0.
- L'arrêt d'urgence du boîtier peut rester non branché (choix de jéjé), ou se mettre en série dans la chaîne K1
  plus tard : il est déjà là.

## Ce qu'on gagne et ce qu'on perd

| | Pendant à écran rév. B éco | Volant AliExpress + ESP32 |
|---|---|---|
| Prix | ≈ 50–65 CHF | **≈ 45–50 CHF** (35 volant port compris + ESP32 5 + buck 2 + RJ12 3 + divers 3) |
| Volant | encodeur EC11 20 crans | **vrai volant 100 crans + sélecteurs physiques** |
| Écran / positions | oui, 4,3" tactile | **non** : positions sur l'interface web FluidNC (téléphone / PC) |
| Fichiers, zéros, macros | à l'écran | sur l'interface web |
| Travail | firmware LVGL à écrire | croquis de ≈ 100 lignes (fourni), câblage simple |
| Boîtier | à imprimer / usiner | déjà fait, solide |

On peut combiner plus tard : garder ce volant et ajouter l'écran 4,3" au même ESP32-S3 (il remplace alors
l'ESP32 DevKit) pour avoir les deux.
