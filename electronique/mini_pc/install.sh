#!/bin/sh
# Installe sur le mini PC (Debian) : service de l'interface web, bouton S4 + LED (option), accès au port USB de la PiBot.
#   sudo sh install.sh
set -e
cd "$(dirname "$0")"
id cnc >/dev/null 2>&1 || { echo "Créer d'abord l'utilisateur cnc (à l'installation de Debian)."; exit 1; }
usermod -aG dialout cnc                      # /dev/ttyUSB0 (CP2102 de la PiBot) sans sudo
install -m 644 cnc-interface.service /etc/systemd/system/cnc-interface.service
install -m 755 cnc-arret.py /usr/local/bin/cnc-arret.py
install -m 644 cnc-arret.service /etc/systemd/system/cnc-arret.service
systemctl daemon-reload
systemctl enable --now cnc-interface.service
if [ -e /dev/ttyS0 ]; then systemctl enable --now cnc-arret.service; fi
echo "OK. Interface : http://<adresse du PC>:8000 . Bouton S4 : service cnc-arret (si le COM1 est câblé)."
