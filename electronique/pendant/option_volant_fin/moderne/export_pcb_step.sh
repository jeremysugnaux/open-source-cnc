#!/bin/sh
# Exporte la carte complète en STEP avec les VRAIS modèles 3D KiCad (rév. C, 26 déc. 2026).
# usage : sh export_pcb_step.sh <sortie.step>        (KiCad 7 + paquet Debian kicad-packages3d)
# - prises JST XH S4B-XH-A, barrettes femelles 1 × 9, LED/résistances/condensateurs CMS, SOD-123 : modèles officiels KiCad ;
# - poussoirs 12 × 12 × 12 et sélecteur Legion MFR01 : modèles maison (pieces_reelles.py) ;
# - la carte ESP32-S3-Zero enfichée dessous est ajoutée ensuite par carte_complete.py.
set -e
ICI=$(cd "$(dirname "$0")" && pwd)
SORTIE=$(realpath -m "${1:-$ICI/sortie/pcb_complet_3d.step}")
T=$(mktemp -d)
M=$T/m/usr/share/kicad/3dmodels
if [ -d /usr/share/kicad/3dmodels/RF_Module.3dshapes ]; then
  mkdir -p $T/m/usr/share/kicad && cp -r /usr/share/kicad/3dmodels $T/m/usr/share/kicad/
else
  mkdir -p $T/m && (cd $T && apt-get download kicad-packages3d >/dev/null && dpkg-deb --fsys-tarfile kicad-packages3d_*.deb | tar -x -C m --wildcards \
    './usr/share/kicad/3dmodels/Button_Switch_SMD.3dshapes/SW_SPST_TL3342.step' \
    './usr/share/kicad/3dmodels/Capacitor_SMD.3dshapes/C_*Metric.step' \
    './usr/share/kicad/3dmodels/Resistor_SMD.3dshapes/R_0603_1608Metric.step' \
    './usr/share/kicad/3dmodels/LED_SMD.3dshapes/LED_0805_2012Metric.step' \
    './usr/share/kicad/3dmodels/Connector_JST.3dshapes/JST_XH_S4B-XH-A_1x04_P2.50mm_Horizontal.step' \
    './usr/share/kicad/3dmodels/Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step' \
    './usr/share/kicad/3dmodels/Inductor_SMD.3dshapes/L_Cenker_CKCS3012.step' \
    './usr/share/kicad/3dmodels/Diode_SMD.3dshapes/D_SOD-123.step' \
    './usr/share/kicad/3dmodels/Package_TO_SOT_SMD.3dshapes/SOT-23-6.step' \
    './usr/share/kicad/3dmodels/Package_TO_SOT_SMD.3dshapes/SOT-223.step' \
    './usr/share/kicad/3dmodels/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x09_P2.54mm_Vertical.step' 2>/dev/null || true)
fi
mkdir -p $M/Button_Switch_THT.3dshapes
python3 "$ICI/pieces_reelles.py" $T/pieces >/dev/null 2>&1
cp $T/pieces/poussoir_KH-12X12X12H.step $M/Button_Switch_THT.3dshapes/SW_PUSH-12mm.step
cp $T/pieces/selecteur_Legion_MFR01.step $M/Button_Switch_THT.3dshapes/Legion_MFR01.step
# chemins absolus + .step au lieu de .wrl (kicad-cli ne résout pas les variables ici)
sed -e "s#\${KICAD6_3DMODEL_DIR}#$M#g; s#\${KICAD7_3DMODEL_DIR}#$M#g" -e 's#\(3dmodels/[^"]*\)\.wrl"#\1.step"#g' \
  "${PCB:-$ICI/../pcb/kicad/pendant_pcb.kicad_pcb}" > $T/pcb.kicad_pcb
mkdir -p "$(dirname "$SORTIE")"
kicad-cli pcb export step --force -o "$SORTIE" $T/pcb.kicad_pcb | grep -i "could not\|created"
rm -rf $T
