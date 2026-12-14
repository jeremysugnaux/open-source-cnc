#!/bin/sh
# Installe le bouton « Arrêt Pi » S4 et sa LED d'état (option). À lancer sur le Pi :
#   sudo sh install.sh
set -e
cd "$(dirname "$0")"
CFG=/boot/firmware/config.txt
[ -f "$CFG" ] || CFG=/boot/config.txt
grep -q "^dtoverlay=gpio-shutdown" "$CFG" || echo "dtoverlay=gpio-shutdown,gpio_pin=3,debounce=3000" >> "$CFG"
grep -q "^dtoverlay=gpio-led,gpio=17" "$CFG" || echo "dtoverlay=gpio-led,gpio=17,label=s4led,trigger=timer" >> "$CFG"
install -m 755 pi-led.py /usr/local/bin/pi-led.py
install -m 644 pi-led.service /etc/systemd/system/pi-led.service
install -m 755 pi-led-off /usr/lib/systemd/system-shutdown/pi-led-off
systemctl daemon-reload
systemctl enable pi-led.service
echo "OK. Redémarrer le Pi (sudo reboot) pour activer les deux lignes de $CFG."
