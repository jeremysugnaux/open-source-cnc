#!/usr/bin/env python3
"""Bouton « Arrêt PC » S4 et sa LED d'état, par le port série COM1 du mini PC (option, folio 10 du schéma QET, rév. G).

Câblage (SUB-D 9 du COM1, niveaux RS232 ±12 V, jamais de 24 V) :
    DTR (4) ── S4 contact NO ── DSR (6)     ce script met DTR à « actif » et lit DSR
    RTS (7) ── V1 1N4148 ── K2 A3+           RTS actif = LED H4 allumée (via le relais statique K2)
    GND (5) ── K2 A4−

Appui de 3 s sur S4 = « systemctl poweroff » (arrêt propre). La LED montre l'état :
    clignotement lent (1 Hz)    démarrage, ou l'interface ne répond pas encore
    double battement            interface prête, mais la PiBot n'est pas branchée en USB
    fixe                        prêt : l'interface répond et la PiBot est là
    clignotement rapide (5 Hz)  arrêt en cours (appui long, ou ce service reçoit SIGTERM)
    éteinte                     PC arrêté (le port COM retombe tout seul)

Aucune dépendance : seulement la bibliothèque standard de Python 3 (ioctl TIOCMGET / TIOCMSET).
"""
import fcntl
import glob
import os
import signal
import socket
import struct
import subprocess
import termios
import time

PORT_COM = os.environ.get("CNC_COM", "/dev/ttyS0")
PORT_WEB = int(os.environ.get("CNC_PORT_WEB", "8000"))
PIBOT_GLOB = os.environ.get("PIBOT_GLOB", "/dev/ttyUSB* /dev/ttyACM*").split()
APPUI_LONG = float(os.environ.get("CNC_APPUI_S", "3"))
PAS = 0.05  # s

arret = False


def lignes(fd):
    return struct.unpack("I", fcntl.ioctl(fd, termios.TIOCMGET, struct.pack("I", 0)))[0]


def poser(fd, masque, actif):
    v = lignes(fd)
    v = (v | masque) if actif else (v & ~masque)
    fcntl.ioctl(fd, termios.TIOCMSET, struct.pack("I", v))


def interface_repond():
    try:
        with socket.create_connection(("127.0.0.1", PORT_WEB), timeout=0.5):
            return True
    except OSError:
        return False


def pibot_la():
    return any(glob.glob(m) for m in PIBOT_GLOB)


def motif(etat, t):
    """État LED (True = allumée) au temps t selon l'état du système."""
    if etat == "arret":
        return int(t * 10) % 2 == 0            # 5 Hz
    if etat == "pret":
        return True
    if etat == "sans_pibot":
        p = t % 1.2
        return p < 0.1 or 0.2 <= p < 0.3       # double battement
    return int(t * 2) % 2 == 0                 # 1 Hz : démarrage


def sur_sigterm(*_):
    global arret
    arret = True


def main():
    global arret
    signal.signal(signal.SIGTERM, sur_sigterm)
    fd = os.open(PORT_COM, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    poser(fd, termios.TIOCM_DTR, True)          # alimente le contact S4
    debut_appui = None
    etat, dernier_controle, t0 = "demarrage", 0.0, time.monotonic()
    try:
        while True:
            t = time.monotonic() - t0
            if not arret and t - dernier_controle > 2:
                dernier_controle = t
                if interface_repond():
                    etat = "pret" if pibot_la() else "sans_pibot"
                else:
                    etat = "demarrage"
            appuye = bool(lignes(fd) & termios.TIOCM_DSR)
            if appuye and not arret:
                debut_appui = debut_appui or t
                if t - debut_appui >= APPUI_LONG:
                    arret = True
                    subprocess.Popen(["systemctl", "poweroff"])
            else:
                debut_appui = None
            poser(fd, termios.TIOCM_RTS, motif("arret" if arret else etat, t))
            time.sleep(PAS)
    finally:
        if arret:
            poser(fd, termios.TIOCM_RTS, True)   # reste allumée jusqu'à la coupure du port


if __name__ == "__main__":
    main()
