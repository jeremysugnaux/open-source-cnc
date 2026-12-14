#!/usr/bin/env python3
"""LED d'état du bouton « Arrêt Pi » S4 (option, folio 10 du schéma QET).

La LED 24 V de S4 est commandée par le relais statique K2, lui-même commandé
par le GPIO17 du Pi. Le GPIO est déclaré comme LED du noyau dans config.txt :

    dtoverlay=gpio-led,gpio=17,label=s4led,trigger=timer

Le noyau fait donc clignoter la LED lentement dès le début du démarrage,
avant même que ce service tourne. Ce service choisit ensuite l'état :

    clignotement lent (1 Hz)      démarrage, ou CNCjs ne répond pas encore
    double battement (heartbeat)  CNCjs prêt, mais la PiBot n'est pas branchée en USB
    fixe                          prêt : CNCjs répond et la PiBot est là
    clignotement rapide (5 Hz)    arrêt en cours (ce service reçoit SIGTERM)
    éteinte                       Pi arrêté (script pi-led-off, juste avant l'arrêt)

Aucune dépendance : seulement la bibliothèque standard de Python 3.
"""
import glob
import os
import signal
import socket
import sys
import time

LED = os.environ.get("PI_LED", "/sys/class/leds/s4led")
CNCJS_PORT = int(os.environ.get("CNCJS_PORT", "8000"))
PIBOT_GLOB = os.environ.get("PIBOT_GLOB", "/dev/ttyUSB* /dev/ttyACM*").split()
PERIODE = 2.0  # secondes entre deux contrôles


def ecrire(nom, valeur):
    with open(os.path.join(LED, nom), "w") as f:
        f.write(str(valeur))


def clignote(ms_on, ms_off):
    ecrire("trigger", "timer")
    ecrire("delay_on", ms_on)
    ecrire("delay_off", ms_off)


def fixe():
    ecrire("trigger", "none")
    ecrire("brightness", 1)


def battement():
    ecrire("trigger", "heartbeat")


def cncjs_repond():
    try:
        with socket.create_connection(("127.0.0.1", CNCJS_PORT), timeout=1):
            return True
    except OSError:
        return False


def pibot_branchee():
    return any(glob.glob(m) for m in PIBOT_GLOB)


def arret(signum, frame):
    # arrêt du Pi (bouton S4 ou commande) : clignotement rapide, tenu par le noyau
    # jusqu'au script pi-led-off qui éteint la LED juste avant l'arrêt.
    try:
        clignote(100, 100)
    finally:
        sys.exit(0)


def main():
    if not os.path.isdir(LED):
        sys.exit("LED %s introuvable : ajouter dtoverlay=gpio-led,gpio=17,label=s4led,trigger=timer "
                 "dans /boot/firmware/config.txt puis redémarrer." % LED)
    signal.signal(signal.SIGTERM, arret)
    etat = None
    while True:
        if not cncjs_repond():
            nouvel = "demarrage"
        elif not pibot_branchee():
            nouvel = "sans_pibot"
        else:
            nouvel = "pret"
        if nouvel != etat:
            {"demarrage": lambda: clignote(500, 500), "sans_pibot": battement, "pret": fixe}[nouvel]()
            etat = nouvel
        time.sleep(PERIODE)


if __name__ == "__main__":
    main()
