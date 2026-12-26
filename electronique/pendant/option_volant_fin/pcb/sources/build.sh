#!/bin/bash
# Usage : FR_JAR=freerouting-1.9.0.jar ./build.sh DOSSIER_SORTIE   (KiCad 7, Java 17+, xvfb)
# SKIP_ROUTE=1 : réutilise le routage enregistré (routage_freerouting.ses) au lieu de relancer freerouting
# DRC sans avertissements de bibliothèque : export KICAD7_FOOTPRINT_DIR=/usr/share/kicad/footprints
# Chaîne complète : schéma -> netliste -> PCB placé -> DSN -> freerouting -> SES -> zones -> DRC
set -e
G=$(cd $(dirname $0); pwd); O=$1; FR=${FR_JAR:-/tmp/fr.jar}
cd $O
python3 $G/gen_fp.py .
python3 $G/gen_sch.py .
kicad-cli sch export netlist -o net.xml --format kicadxml pendant_pcb.kicad_sch >/dev/null
python3 $G/check_net.py net.xml
/usr/bin/python3 $G/gen_pcb.py . 2>&1 | grep -v leak
/usr/bin/python3 -c "
import pcbnew; b=pcbnew.LoadBoard('pendant_pcb.kicad_pcb'); print('dsn', pcbnew.ExportSpecctraDSN(b,'pendant.dsn'))" 2>&1 | grep -v leak
python3 $G/fix_dsn.py pendant.dsn pendant_fr.dsn
if [ "$SKIP_ROUTE" = 1 ] && [ ! -f pendant.ses ]; then cp $G/routage_freerouting.ses pendant.ses; fi
if [ "$SKIP_ROUTE" != 1 ]; then timeout 900 xvfb-run -a java -jar $FR -de pendant_fr.dsn -do pendant.ses -mp ${PASSES:-40} > fr.log 2>&1; fi
/usr/bin/python3 $G/import_ses.py pendant_pcb.kicad_pcb pendant.ses 2>&1 | grep -v leak
/usr/bin/python3 $G/finish_pcb.py pendant_pcb.kicad_pcb 2>&1 | grep -v leak
/usr/bin/python3 $G/drc.py pendant_pcb.kicad_pcb drc.txt 2>&1 | grep -v leak
grep -E "^\*\*" drc.txt || true
python3 $G/fix_pro.py pendant_pcb.kicad_pro
python3 $G/bom.py .
