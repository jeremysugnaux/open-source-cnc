# Bouton bleu S4 (allumer / éteindre le Pi) et LED d'état

> **Plus utilisé depuis le 24 déc. 2026** (schéma rév. N) : FigUI est dans la PiBot, en Wi-Fi. S4 est devenu le bouton Play et S5 le bouton Pause, branchés sur la PiBot (folio 10 du schéma). Gardé pour mémoire, **ne pas câbler d'après cette page**.

Schéma : folio 10 du schéma QET (`electronique/qet/`), rév. K du 22 déc. 2026. S4 est dans le pupitre (fils 10, 11, 12 et 7 du câble W5, folio 12). Le plan d'implantation le montre encore sur le flanc.
Références et prix : `achats/liste_achat_v2.md`.

## Matériel

| Repère | Article | Conrad | Prix |
|---|---|---|---|
| S4 / H4 | Poussoir lumineux Schneider XB5AW36B55, bleu, LED 24 V intégrée, 1 NO + 1 NF, push-in (ou XB5AW36B5, n° 1982312, 27.95) | 3757293 | 20.95 |
| S5 | Bouton Pause / Reprise Schneider XB5AA115, blanc, à rappel, 1 NO, push-in | 3757276 | 9.70 |
| K2 | Relais statique slim **LCTC SSR-41FDD sur socle rail DIN 41F-1Z-DD** (socle noir, LED, bornes à vis), commande 3–32 V DC, sortie DC 6 A 5–60 V ([AliExpress 1005008875081250](https://www.aliexpress.com/item/1005008875081250.html), la photo montre le socle sur le rail ; choisir la variante **SSR-41FDD + socle**, pas 41FDA ni le relais nu) | — | ≈ 3–7 (selon variante) |
| (K2 alt.) | Crydom DRA1-MPDCD3, même rôle, de marque, livré vite | 505355 | 77.95 |
| R1 | Résistance 2,2 kΩ 1 W, seulement si besoin (voir plus bas) | — | ≈ 0.50 |
| X3:21 / X3:22 | 2 bornes PT2.5 de plus au bout de X3 (+24 depuis X3:10, 0 V depuis X3:20) | stock | — |

K2 : le SSR-41FDD (« DD » = commande DC, sortie DC) est un relais statique slim de 6 mm enfiché sur son socle rail DIN 41F-1Z-DD, comme les relais d'interface. Son entrée 3–32 V DC accepte le 3,3 V du GPIO (quelques mA, le GPIO en donne 16). À vérifier à réception : l'étiquette dit bien **DC-DC** et **3–32 VDC**, et les repères des bornes (3 + / 4 − en entrée, **2 + / 1 −** en sortie). Le Crydom DRA1-MPDCD3 de Conrad (77.95) fait la même chose, en plus cher. Les modules Weidmüller TOS (≈ 14 CHF) ne conviennent pas : ils demandent 5 V ou 24 V en entrée.

## Câblage

- **Bouton** : contact NO 13-14 de S4 entre **GPIO3 (broche 5)** et **GND (broche 6)** du Pi. Circuit 3,3 V, **jamais de 24 V** sur le Pi.
- **LED** : **GPIO17 (broche 11)** → borne **A3+** du socle (Control), **GND (broche 9)** → borne **A4−**.
  Sortie (LOAD) : X3:21 (+24) → borne **A2+** du socle → borne **A1−** → LED de S4 (X1) → LED (X2) → X3:22 (0 V). R1 en parallèle sur la LED, si besoin.
  (Sur le relais lui-même : entrée « −4 +3 », sortie « 2+ 1− » ; le socle reprend ces numéros en A1…A4.)
- **Pause / Reprise** : contact NO de S5 entre **GPIO27 (broche 13)** et le même GND que S4 (pont S4:14 → S5:14 dans le pupitre, fil 11). GPIO27 passe par le fil 13 du câble W5. Résistance de tirage interne du Pi : pull-up, appuyé = niveau bas. Géré par l'interface (appui court = pause, 1 s = reprendre), pas par les scripts de ce dossier. **Ce n'est pas un arrêt d'urgence** : Pi planté = bouton sans effet.
- Lire les repères sur le boîtier de K2 et de S4 avant de câbler.

R1 : un relais statique laisse passer un tout petit courant quand il est ouvert. Si la LED luit faiblement alors que le Pi est arrêté, ajouter R1 en parallèle sur la LED : elle absorbe ce courant. Avec le Crydom, R1 est obligatoire (il demande au moins 20 mA en sortie).

## Ce que fait le bouton

- **Pi allumé** : appui **3 s** = arrêt propre (`gpio-shutdown`, `debounce=3000`). Un appui bref ne fait rien.
- **Pi arrêté mais alimenté** (Q0 en marche) : appui **bref** = le Pi redémarre (GPIO3 réveille le Pi).
- Couper Q0 seulement **après** que la LED s'est éteinte.

## Ce que dit la LED

| LED | État du Pi |
|---|---|
| clignote lentement (1 Hz) | démarrage, ou CNCjs ne répond pas encore |
| double battement | CNCjs prêt, mais la PiBot n'est pas branchée en USB |
| **fixe** | **prêt** : CNCjs répond et la PiBot est branchée |
| clignote vite (5 Hz) | arrêt en cours |
| éteinte | Pi arrêté : on peut couper Q0 |

Le clignotement lent démarre dès le début du démarrage du noyau, avant le service. Le clignotement rapide continue pendant tout l'arrêt, car c'est le noyau qui le gère.

## Installation (sur le Pi)

Copier ce dossier sur le Pi, puis :

```sh
sudo sh install.sh
sudo reboot
```

`install.sh` ajoute ces deux lignes à `/boot/firmware/config.txt` (ou `/boot/config.txt`) :

```
dtoverlay=gpio-shutdown,gpio_pin=3,debounce=3000
dtoverlay=gpio-led,gpio=17,label=s4led,trigger=timer
```

Il installe aussi trois fichiers :

- `pi-led.py` dans `/usr/local/bin/`. C'est le service qui choisit l'état de la LED. Il n'a aucune dépendance.
- `pi-led.service` dans `/etc/systemd/system/`, activé au démarrage. Si CNCjs n'utilise pas le port 8000, changer `CNCJS_PORT` dans ce fichier.
- `pi-led-off` dans `/usr/lib/systemd/system-shutdown/`. Il éteint la LED juste avant l'arrêt.

## À vérifier au premier essai

1. `ls /sys/class/leds/s4led` existe après le redémarrage. `cat /sys/class/leds/s4led/trigger` doit lister `timer` et `heartbeat`.
2. `sudo systemctl status pi-led` doit être actif. La LED doit devenir fixe quand CNCjs est prêt.
3. Appui 3 s sur S4 : la LED clignote vite, puis s'éteint. Elle doit **rester éteinte** une fois le Pi arrêté. Le GPIO garde son dernier état, bas.
4. Appui bref sur S4 : le Pi redémarre.
5. Si le Pi ne redémarre plus avec S4 : vérifier que l'EEPROM du Pi 4 a `POWER_OFF_ON_HALT=0` (réglage par défaut, `sudo rpi-eeprom-config`). Avec 1, le Pi coupe tout à l'arrêt et seul Q0 le relance.
6. GPIO3 est aussi la broche SDA de l'I²C. Ne rien brancher en I²C sur ces broches.

## Ports du flanc

- **X4**, traversée RJ45 Neutrik NE8FDX-P6 (Conrad 1419447, 18.95). Câble court Digitus DK-1632-A-005S, 0,5 m, Pi → X4 (Conrad 3409838, 2.65). Le laptop se branche sur X4 et ouvre l'interface dans un navigateur.
- Pas de traversée USB ni HDMI : le laptop passe par le réseau. La PiBot reste branchée au Pi dans l'armoire.
- Perçage : trou Ø 24 + 2 trous M3, format D Neutrik.
- Étanchéité : couvercle à charnière Neutrik SCDX + joint SCDP-FX, IP65 capot fermé. Pas chez Conrad, environ 3 € chacun chez Thomann.
