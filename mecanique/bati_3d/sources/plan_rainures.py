#!/usr/bin/env python3
"""Coupe d'un côté du bâti (côté droit, vu de l'avant) + bandes « dépliées » des rainures
avec la position de chaque écrou en T. Lit sources/bati_3d_data.json. Usage : python3 plan_rainures.py <dossier bati_3d>"""
import sys, os, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

D = sys.argv[1]
data = json.load(open(os.path.join(D, "sources", "bati_3d_data.json")))
COL = {"M4_rail": "#f2c500", "M5_manuel": "#ff8000", "M5_fixation": "#e00d0d", "M5_martyr": "#1ab333",
       "M5_capteur": "#d91ad9", "M5_reserve": "#00c8e6"}
LBL = {"M4_rail": "M4 rail Y", "M5_manuel": "M5 du manuel", "M5_fixation": "M5 fixation plateau (fork)",
       "M5_martyr": "M5 martyr (fork)", "M5_capteur": "M5 réserve capteur (fork)", "M5_reserve": "M5 réserve (fork)"}

# rainures du côté droit : (code, libellé, face, centre de la rainure dans la coupe y,z, sens de la flèche)
SLOTS = [
    ("A", "Dessus profilé debout, rainure EXTÉRIEURE (sous le rail)", "rail_Y_dessus_debout_ext", (10, 80)),
    ("B", "Face extérieure profilé debout, rainure du BAS (z=10)", "TPDD_ext_profile_debout_z10", (0, 10)),
    ("C", "Face extérieure profilé à plat, rainure du HAUT (30 mm du plateau)", ("TPDD_ext_profile_plat_z-10", "plateau_ext_profile_plat_z-10"), (0, -10)),
    ("D", "Face extérieure profilé à plat, rainure du BAS (10 mm du plateau)", "reserve_ext_profile_plat_z-30", (0, -30)),
    ("E", "Dessus profilé à plat, rainure intérieure (rebord)", "martyr_dessus_plat_y70", (70, 0)),
    ("F", "Face intérieure profilé debout, rainure du HAUT (z=70)", "capteur_Y_int_debout_z70", (40, 70)),
    ("G", "Face intérieure profilé à plat (2 rainures) : écrous déjà vissés sur les équerres des traverses, ils entrent avec elles au § 2.3", "equerre_traverse_int_plat", (80, -20)),
]

fig = plt.figure(figsize=(17, 11))
ax = fig.add_axes([0.03, 0.40, 0.30, 0.55])
ax.set_title("Coupe côté DROIT, vu de l'avant\n(le côté gauche est le miroir)", fontsize=12)
ax.add_patch(Rectangle((0, -40), 80, 40, fc="#cfd3d8", ec="k"))
ax.add_patch(Rectangle((0, 0), 40, 80, fc="#cfd3d8", ec="k"))
ax.add_patch(Rectangle((2.5, 80), 15, 15, fc="#333", ec="k"))
ax.text(10, 87.5, "rail", color="w", ha="center", va="center", fontsize=8)
ax.add_patch(Rectangle((80, -40), 30, 40, fc="#e6e8eb", ec="#888", ls="--"))
ax.text(95, -20, "traverse\n40×40", ha="center", va="center", fontsize=8, color="#555")
ax.add_patch(Rectangle((-4, -20), 4, 40, fc="#9aa0a6", ec="k"))
ax.text(-12, 0, "TPDD", rotation=90, ha="center", va="center", fontsize=8)
ax.add_patch(Polygon([(-3, -40), (0, -40), (0, 0), (-3, 0), (-3, -37), (-40, -37), (-40, -40)], closed=True, fc="#666", ec="k", alpha=0.6))
ax.text(-25, -46, "équerre plateau", ha="center", fontsize=8)
ax.add_patch(Rectangle((-110, -50), 230, 10, fc="#d9b98c", ec="none", alpha=0.5))
ax.text(5, -48, "plateau", fontsize=8, va="center")
ax.plot([-46.5], [70], "o", ms=14, mfc="#bbb", mec="k"); ax.text(-46.5, 85, "vis à billes Y", ha="center", fontsize=8)
for code, _, face, (y, z) in SLOTS:
    ax.add_patch(plt.Circle((y, z), 5.5, fc="w", ec="k", lw=1.5, zorder=5))
    ax.text(y, z, code, ha="center", va="center", fontsize=10, weight="bold", zorder=6)
ax.annotate("EXTÉRIEUR", (-100, 100), fontsize=10, weight="bold")
ax.annotate("INTÉRIEUR →", (75, 100), fontsize=10, weight="bold")
ax.set_xlim(-110, 120); ax.set_ylim(-55, 110); ax.set_aspect("equal"); ax.axis("off")

# bandes dépliées
ax2 = fig.add_axes([0.36, 0.06, 0.62, 0.89])
ax2.set_title("Côté droit : position des écrous le long du profilé (x en mm depuis l'AVANT, bout ouvert)", fontsize=12)
nuts = [n for n in data["nuts"] if n[2] == "D"]
for i, (code, lib, face, _) in enumerate(SLOTS):
    yb = -i * 1.0
    faces = face if isinstance(face, tuple) else (face,)
    ax2.add_patch(Rectangle((0, yb - 0.18), 900, 0.36, fc="#eceef0", ec="#999"))
    ax2.text(-15, yb, code, ha="right", va="center", fontsize=13, weight="bold")
    ax2.text(0, yb + 0.30, lib, fontsize=9)
    sel = [n for n in nuts if n[3] in faces]
    if code == "G":
        sel = [n for n in sel if n[6] == -10]  # une seule bande (les 2 rainures sont identiques)
    xs = sorted(n[4] for n in sel)
    for n in sel:
        ax2.add_patch(Rectangle((n[4] - 5, yb - 0.15), 10, 0.30, fc=COL[n[1]], ec="k", lw=0.5))
    grp = []
    for x in xs:
        if grp and x - grp[-1][-1] <= 25:
            grp[-1].append(x)
        else:
            grp.append([x])
    for g in grp:
        t = f"{g[0]:.0f}" if len(g) == 1 else f"{g[0]:.0f}–{g[-1]:.0f}"
        ax2.text(sum(g) / len(g), yb - 0.30, t, ha="center", va="top", fontsize=7)
    cnt = {}
    for n in sel:
        cnt[n[1]] = cnt.get(n[1], 0) + 1
    txt = " + ".join(f"{v} {LBL[k]}" for k, v in cnt.items())
    if code == "G":
        txt += " (×2 : idem rainure du bas)"
    ax2.text(905, yb, txt, fontsize=8.5, va="center")
# vis M6x85 qui bloquent les rainures C et D
for x in (300, 320, 580, 600):
    for i in (2, 3):
        ax2.plot([x, x], [-i - 0.2, -i + 0.2], color="k", lw=2.5)
ax2.text(450, -6.75, "traits noirs = trous des vis M6×85 des traverses centrales : un écrou ne passe plus une fois la vis posée,\n"
         "donc répartir les écrous C et D dans les bons tronçons AVANT de visser les M6×85 (§ 2.3)", ha="center", fontsize=8.5)
for xc in (0, 290, 570, 860):
    ax2.axvspan(xc, xc + 40, ymin=0.0, ymax=1.0, color="#8888ff", alpha=0.07)
ax2.text(20, 0.75, "traverses (bandes bleutées)", fontsize=8, color="#55a")
ax2.set_xlim(-60, 1500); ax2.set_ylim(-7.0, 1.0); ax2.axis("off")

# légende + rappel
handles = [Rectangle((0, 0), 1, 1, fc=c, ec="k") for c in COL.values()]
fig.legend(handles, list(LBL.values()), loc="lower left", bbox_to_anchor=(0.02, 0.06), fontsize=10, frameon=False)
fig.text(0.02, 0.33, "Les écrous se glissent par le bout AVANT, encore ouvert\n(MP-003 est déjà à l'arrière, MP-001/002 viennent au § 2.3).\n"
         "Les positions fork (rouge, vert, magenta, cyan) sont des\npropositions : ± 30 mm sans problème, seul le tronçon compte.\n"
         "Oubli ? Des écrous « à basculer » (roll-in) se posent\nplus tard par le dessus de la rainure.", fontsize=10, va="top")
fig.savefig(os.path.join(D, "plan_rainures_ecrous.png"), dpi=130)
print("ok")
