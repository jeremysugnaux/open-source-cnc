# Commande de l'armoire : Marche, Arrêt, AU et sélecteur broche (rév. F, 10 déc. 2026)

Schéma de référence : `qet/armoire_CNC.qet` (rév. P, folios 5, 6, 8 et 10). `schema_armoire_CNC.svg/.png` est resté en rév. F.
Comparaison des variantes étudiées : `circuit_marche_arret_variantes.png`.

## Ce que fait chaque organe

| Organe | Où | Ce qu'il fait |
|---|---|---|
| **Q0** interrupteur général | flanc droit | Coupe tout. Sur ON : l'alim 24 V (G2) démarre tout de suite → PiBot, capteurs, ventilateur. |
| **S1** Marche (vert) | pupitre | Fait coller K1 → alim 36 V des moteurs (G1) et variateur (U1) sous tension. |
| **K1** contacteur Finder 22.32 + bloc **022.33** | rail 1 | Pôles de puissance : L/N vers G1 et U1. Contact 13-14 : auto-maintien (K1 reste collé quand on lâche le vert). Contact 23-24 : dit à la PiBot si la puissance est là. |
| **S2** Arrêt (rouge) | pupitre | **Fin de séance.** Fait retomber K1 : moteurs sans couple, variateur coupé. La PiBot le voit (K1 23-24 ouvert = entrée AU ouverte) et arrête le programme. |
| **S0** arrêt d'urgence | boîtier jaune à part (câble W7, [branchement et tests](arret_urgence_separe/README.md)) | Comme le rouge, mais pour l'urgence : 1er NF dans la bobine de K1 (en dur), 2e NF vers la PiBot. |
| **S3** sélecteur « Broche » | pupitre | **Changement de fraise.** OUTIL : le fil FOR du variateur est coupé en dur (la broche ne peut pas démarrer) et FluidNC passe en pause « porte ». USINAGE : tout est autorisé. |
| **S5** Pause (blanc) | pupitre | Met FluidNC en pause (`feed_hold_pin`, IN5) : les axes ralentissent et s'arrêtent, la position est gardée. Rappuyer ne relance rien. **Ce n'est pas un arrêt d'urgence.** |
| **S4** Play (bleu) + LED **H4** | pupitre | Reprend après une pause, un M0, ou S3 revenu sur USINAGE (`cycle_start_pin`, IN6). La LED est allumée en pause. Ne lance pas un nouveau fichier : ça se fait à l'écran. |

Après une coupure de courant, rien ne redémarre seul : il faut rappuyer sur Marche.

## Changement de fraise (mode d'emploi)

1. Le programme est en pause sur un M0/M6 (ou appuyer sur pause).
2. Tourner **S3 sur OUTIL** : la broche s'arrête (en dur et dans FluidNC). Attendre qu'elle soit à l'arrêt complet.
3. Changer la fraise. Les moteurs sont sous tension : le Z est tenu, X/Y ne bougent pas, le zéro pièce est gardé.
4. Mesurer la longueur d'outil si besoin (palpeur), puis **S3 sur USINAGE** et bouton bleu **Play** (S4) : la broche redémarre, le programme continue.

Le rouge ne sert pas à changer de fraise : il coupe les moteurs (axes libres, zéro à refaire) et remettre le variateur sous tension des dizaines de fois par heure l'use (courant d'appel des condensateurs).

## Pourquoi pas seulement la PiBot (M5) ?

La PiBot arrête déjà la broche par logiciel (M5 ouvre son relais, donc FOR). C'est fiable en usage normal, mais ce n'est pas une sécurité quand la main est sur la fraise : un M3 dans le G-code, un clic à l'écran, un reset ou un bug de l'ESP32, ou un relais collé peuvent relancer la broche. S3 est en série avec le relais de la PiBot : la PiBot commande, S3 autorise. Les deux doivent être d'accord pour que la broche tourne.

## Câblage (rappel)

- FOR : relais PiBot NO → **S3-1** (XB5AD21, 13-14) → X4 du variateur (Vevor AT1-2200X, modèle à confirmer sur l'étiquette). Relais COM et GND 0–10 V → COM, 0–10 V → VL1.
- Entrée « porte » de la PiBot : **S3-2** (ZBE101, 23-24) entre IN9 et GND IN (0 V).
- Entrée AU de la PiBot : **S0 21-22** en série avec **K1 23-24** entre IN8 et GND IN (0 V).
- Pause : **S5** (NO 13-14) entre IN5 et GND IN. Play : **S4** (NO 13-14) entre IN6 et GND IN.
- LED H4 : **+24 V → LED → borne `io.5-MOS-GND`**. Cette sortie commute le côté 0 V, 0,5 A au maximum ([wiki PiBot](https://wiki.pibot.com/doku.php?id=pibot_cnc_laser_series:v588_ultra:pinout_reference:start)). Ne jamais y brancher le +24 V en direct.
- Numéros d'entrée PiBot = noms logiques, à vérifier sur le wiki PiBot.

## Config FluidNC (exemple, broches à adapter)

```yaml
control:
  safety_door_pin: gpio.48:high:pu   # S3-2 fermé (USINAGE) = entrée basse = normal ; ouvert (OUTIL) = porte ouverte. PAS de :low.
  reset_pin: gpio.36:high:pu         # S0 21-22 + K1 23-24 : fermé = normal ; ouvert = AU ou puissance coupée. PAS de :low.
  fault_pin: gpio.37:high:pu         # IN10, alarmes iCL57 en SÉRIE sur X7 (contact fermé au repos, probable). PAS de :low.
                                     # Si le test montre un contact ouvert au repos : X7 en parallèle et :low (folio 12).
  feed_hold_pin: gpio.41:low         # IN5, S5 Pause : contact NO, donc :low.
  cycle_start_pin: gpio.3:low        # IN6, S4 Play : contact NO, donc :low.

status_outputs:
  hold_pin: gpio.5                   # LED H4 allumée en pause (état « Hold »)

coolant:
  mist_pin: gpio.4                   # M7 : aspiration, plus tard
  # PAS de flood_pin : gpio.5 sert à la LED.
```

**Numéros GPIO proposés**, d'après la liste du wiki PiBot, à contrôler sur la sérigraphie de la carte avant de câbler :

| Entrée du schéma | Rôle | GPIO |
|---|---|---|
| IN1 | fin de course X | 42 |
| IN2 | fin de course Y1 | 40 |
| IN3 | fin de course Y2 | 39 |
| IN4 | fin de course Z | 38 |
| IN5 | S5 Pause | 41 |
| IN6 | S4 Play | 3 (cavalier GPIO.3 à mettre sur « entrée ») |
| IN7 | palpeur | 47 |
| IN8 | AU + K1 | 36 |
| IN9 | S3-2, porte | 48 |
| IN10 | alarmes moteurs | 37 |

Les **10 entrées sont maintenant toutes prises**. Un palpeur 3D devra partager IN7 avec le palpeur d'outil (deux contacts NO en parallèle).

**LED, lu dans le code de FluidNC v4.1.1** : `status_outputs` a cinq sorties possibles (`idle_pin`, `run_pin`, `hold_pin`, `alarm_pin`, `door_pin`), allumées ou éteintes, sans clignotement. En position OUTIL, l'état est « Door » et non « Hold » : la LED reste éteinte. Sans `flood_pin`, un M8 dans le G-code est ignoré, sans erreur. Pas encore essayé sur la vraie carte.

**Au démarrage, c'est normal que FluidNC soit en alarme** : avant Marche, le 36 V est coupé, donc AU (IN8) et alarmes moteurs (IN10) sont ouverts. Appuyer sur Marche, attendre que les moteurs soient prêts, faire Reset, puis le homing. Tant que `fault_pin` est actif, FluidNC refuse le déverrouillage et le homing ([code source](https://github.com/bdring/FluidNC/blob/main/FluidNC/src/Control.cpp)). Après un vrai défaut moteur, couper puis remettre le 36 V (Arrêt, Marche) pour l'effacer.

Polarités à régler à l'essai, moteurs débranchés. Tester : S3 sur OUTIL pendant un M3 → la broche s'arrête et l'état passe à « Door ». Rouge pendant un programme → alarme dans FluidNC.

## Coût

Sélecteur XB5AD21 18.95 + bloc ZBE101 5.25 + bloc 022.33 19.95 − relais 38.51 17.95 = **+26.20 CHF** (Conrad, prix du 10 déc. 2026).

## Variantes étudiées (non retenues)

- **A, sans S3** : changer de fraise avec le rouge. Moteurs sans couple, zéro à risque, variateur coupé à chaque fraise.
- **B, rouge ne coupe que le VFD** (G1 avant K1) : l'AU ne coupe plus les moteurs, FluidNC pas prévenu.
- **C, K1 moteurs + K2 broche** (≈ 50 CHF) : plus de matériel, plus compliqué, FluidNC toujours pas prévenu.
