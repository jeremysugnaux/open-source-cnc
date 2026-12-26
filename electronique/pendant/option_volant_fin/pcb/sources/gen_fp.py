# Empreintes locales (pendant.pretty) :
#  - Legion MFR01 (sélecteur rotatif, version « P » = broches PCB), d'après la fiche Legion « MFR01 SERIES » :
#    corps Ø 32 × 14 mm posé sur le PCB, broches de 4,5 mm, 10 positions possibles à 36° sur un cercle Ø 28, commun C au centre.
#    Les 10 trous sont percés même si la version 6 positions n'a que les broches 0 à 5 (ainsi elle s'enfiche à coup sûr).
#    Repère : origine = axe du sélecteur ; position 0 vers le haut de la carte, positions dans le sens horaire vues de dessus.
#    Section des broches non cotée sur la fiche : trous oblongs 1,0 × 2,4 mm (à contrôler par JLCPCB / sur la pièce).
import sys, os, math
OUT = sys.argv[1]
os.makedirs(os.path.join(OUT, "pendant.pretty"), exist_ok=True)
L = ['(footprint "Legion_MFR01_PCB_10pos" (version 20221018) (generator pendant_gen) (layer "F.Cu")',
     '  (descr "Legion MFR01 rotary switch, PCB terminals, 10 positions 36 deg on D28, common at centre, body D32")',
     '  (attr through_hole)',
     '  (fp_text reference "REF**" (at 0 -18) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
     '  (fp_text value "MFR01" (at 0 18) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
     '  (fp_circle (center 0 0) (end 16 0) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))',
     '  (fp_circle (center 0 0) (end 16.5 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
     '  (fp_circle (center 0 0) (end 16.25 0) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))',
     '  (fp_line (start 0 -16.3) (end 0 -17.3) (stroke (width 0.2) (type solid)) (layer "F.SilkS"))']
def pad(num, x, y, ang):
    L.append('  (pad "%s" thru_hole oval (at %.3f %.3f %.1f) (size 3.2 1.8) (drill oval 2.4 1.0) (layers "*.Cu" "*.Mask"))' % (num, x, y, ang))
pad("C", 0, 0, 90)
for k in range(6):   # 6 positions : trous 6 à 9 retirés = détrompeur (le sélecteur ne rentre que dans le bon sens)
    a = math.radians(36 * k)
    # pad allongé tangentiellement : l'axe long de l'ovale est perpendiculaire au rayon
    pad(str(k), 14 * math.sin(a), -14 * math.cos(a), -36 * k)
L.append('  (model "${KICAD7_3DMODEL_DIR}/Button_Switch_THT.3dshapes/Legion_MFR01.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
L.append(')')
open(os.path.join(OUT, "pendant.pretty", "Legion_MFR01_PCB_10pos.kicad_mod"), "w").write("\n".join(L) + "\n")
print("fp ok")
