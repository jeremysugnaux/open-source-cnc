"""Plan du plateau martyr rev. B (2 janv. 2027). Usage : python3 plan_martyr.py DOSSIER"""
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R, Circle as C, Polygon as P
out = sys.argv[1] if len(sys.argv) > 1 else "."
GX = [-225 + 90 * i for i in range(6)]
GY = [-395 + 100 * k for k in range(7)]
NY = [(x, y) for y in GY[::2] for x in (GX[0], GX[-1])]
PX, PY = (-180, -90, 0, 90, 180), (-345, -245, -45, 55)
ST = {"A": (-180, -345), "B": (0, -345), "C": (-180, -45), "D": (0, -45)}
M5 = [(x, y) for y in (-420, -150, 150, 420) for x in (-200, 0, 200)] + [(x, y) for y in (-300, 0, 300) for x in (-280, 280)]
ALU, ALU2, BASE, MART = "#9aa4b0", "#c9cdd6", "#c79a66", "#ecd3a0"
BLEU, ROUGE, VERT = "#2f6fb0", "#d83a34", "#1f7a4d"
fig, (a, b) = plt.subplots(1, 2, figsize=(19, 12.5), gridspec_kw={"width_ratios": [1.15, 1]})
fig.suptitle("CNC Teys Cocset : plateau martyr double couche, rév. C (2 janvier 2027)", fontsize=17, weight="bold")
for s in (-1, 1):
    a.add_patch(R((min(s * 310, s * 350), -450), 40, 900, fc=ALU, ec="#555"))
a.add_patch(R((-307.5, -447.5), 615, 895, fc=BASE, ec="#7a5a30", lw=1.5))
a.add_patch(R((-275, -420), 550, 650, fc=MART, ec="#a5762d", lw=2))
for y0 in (-450, -160, 120, 410):
    a.add_patch(R((-270, y0), 540, 40, fc="none", ec="#556", lw=1, ls="--"))
    a.text(-262, y0 + 20, "traverse", fontsize=8, color="#445", va="center")
for x in GX:
    for y in GY:
        a.add_patch(C((x, y), 8, fc=ROUGE if (x, y) in NY else BLEU, ec="k", lw=.6))
for x in PX:
    for y in PY:
        a.add_patch(C((x, y), 6, fc="#ffd23f", ec="k", lw=.8))
for n, (x, y) in ST.items():
    a.text(x - 13, y - 17, n, fontsize=14, weight="bold", color="#7a1fa2", ha="center", va="center")
a.add_patch(R((-176, -341), 150, 110, fc="none", ec="#7a1fa2", ls=":", lw=1.8)); a.text(-101, -268, "pièce calée en A", color="#7a1fa2", ha="center", fontsize=9)
a.plot(*zip(*M5), "X", color=VERT, ms=10, mec="k", mew=.6)
def dim(ax, p, q, t, off=(0, 0), rot=0):
    ax.annotate("", p, q, arrowprops=dict(arrowstyle="<->", lw=1.2))
    ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], t, ha="center", va="center", rotation=rot, fontsize=11, bbox=dict(fc="w", ec="none", pad=1.5))
dim(a, (-307.5, 475), (307.5, 475), "base 615"); dim(a, (-275, 250), (275, 250), "martyr 550")
dim(a, (375, -447.5), (375, 447.5), "base 895", rot=90); dim(a, (295, -420), (295, 230), "650", rot=90)
dim(a, (-45, 32), (45, 32), "90", (0, 14)); dim(a, (20, 5), (20, 105), "100", (16, 0), 90)
dim(a, (200, 0), (200, -395), "395", rot=90)
dim(a, (0, -322), (90, -322), "90", (0, 0)); dim(a, (30, -345), (30, -245), "100", rot=90); dim(a, (68, -245), (68, -45), "200", rot=90); dim(a, (30, -45), (30, 0), "45", rot=90)
dim(a, (-225, -350), (-275, -350), "50", (0, 14))
a.annotate("", (-375, 220), (-375, -480), arrowprops=dict(arrowstyle="<->", color="#a02020", lw=1.6))
a.text(-392, -130, "course Y prévue de la fraise : 700 (de -480 à +220)", rotation=90, va="center", ha="center", color="#a02020", fontsize=11)
a.text(0, 340, "arrière : hors de portée de la fraise", ha="center", fontsize=11, style="italic")
a.set(xlim=(-420, 410), ylim=(-510, 505), aspect="equal", xlabel="X (mm), 0 = milieu du bâti", ylabel="Y (mm), avant en bas")
a.set_title("Vue de dessus", weight="bold"); a.set_xticks(range(-400, 401, 100)); a.grid(alpha=.2)
for c, m, t in ((BLEU, "o", "34 inserts M6 libres (brides)"), (ROUGE, "o", "8 inserts M6 avec vis nylon M6×30 du martyr"), (VERT, "X", "18 vis M5×14 + rondelle dans écrous en T"), ("#ffd23f", "o", "20 trous de pions Ø8, prof. 20 ; A à D = coins de référence")):
    b.plot([], [], m, color=c, mec="k", ms=10, label=t)
b.legend(loc="upper center", bbox_to_anchor=(.5, -.12), ncol=1, frameon=False, fontsize=11)
# coupe schématique, z = 0 dessus des traverses
b.add_patch(R((232, -40), 38, 40, fc=ALU2, ec="#555", ls="--")); b.add_patch(R((270, -40), 80, 40, fc=ALU2, ec="#555")); b.add_patch(R((310, 0), 40, 80, fc=ALU, ec="#555"))
b.add_patch(R((200, 0), 107.5, 18, fc=BASE, ec="#7a5a30")); b.add_patch(R((200, 18), 75, 12, fc=MART, ec="#a5762d"))
x = 225
b.add_patch(R((x - 4, 0), 8, 18, fc="w", ec="#888")); b.add_patch(P([(x - 9, 30), (x + 9, 30), (x + 3.5, 24.5), (x + 3.5, 18), (x - 3.5, 18), (x - 3.5, 24.5)], fc="w", ec="#888"))
b.add_patch(R((x - 9.5, -1.5), 19, 1.5, fc=BLEU)); b.add_patch(R((x - 4, 0), 8, 7.5, fc=BLEU))
b.add_patch(P([(x - 6, 27), (x + 6, 27), (x + 3, 24), (x + 3, -3), (x - 3, -3), (x - 3, 24)], fc="#f2f2f2", ec="k"))
x = 280
b.add_patch(R((x - 5.5, 8), 11, 10, fc="w", ec="#888")); b.add_patch(R((x - 2.75, 0), 5.5, 8, fc="w", ec="#888"))
b.add_patch(P([(x - 2.9, 0), (x + 2.9, 0), (x + 2.9, -1.9), (x + 5.2, -1.9), (x + 3.3, -5.6), (x - 3.3, -5.6), (x - 5.2, -1.9), (x - 2.9, -1.9)], fc="#333"))
b.add_patch(R((x - 5, 8), 10, 1, fc="#777")); b.add_patch(R((x - 4.25, 9), 8.5, 5, fc=VERT)); b.add_patch(R((x - 2.5, -5), 5, 14, fc=VERT))
kw = dict(fontsize=11, arrowprops=dict(arrowstyle="->"), ha="left")
b.annotate("vis nylon M6×30\nfraisure Ø18 à 90° : tête 3 mm sous la surface", (225, 27), (200, 62), **kw)
b.annotate("écrou à griffes M6, fût 9 mm,\nfrappé par dessous, trou Ø8", (217, -1), (200, -32), **kw)
b.annotate("M5×14 + rondelle\nlamage Ø11 prof. 10, trou Ø5,5", (280, 14), (262, 44), **kw)
b.annotate("écrou en T M5", (282, -5), (285, -22), **kw)
b.text(201, 9, "base 18", fontsize=10, va="center"); b.text(201, 22, "martyr 12", fontsize=11, va="center")
b.text(330, 40, "40×80\ndebout", ha="center", va="center"); b.text(325, -20, "40×80 à plat", ha="center")
dim(b, (198, 0), (198, 30), "30"); dim(b, (307.5, 30), (310, 30), "2,5", (0, 6))
b.set(xlim=(190, 360), ylim=(-50, 90), aspect="equal", xlabel="X (mm)", ylabel="Z (mm), 0 = dessus des traverses"); b.set_title("Coupe en travers, côté droit (principe)", weight="bold"); b.grid(alpha=.2)
fig.tight_layout(rect=(0, 0, 1, .97))
fig.savefig(f"{out}/plan_martyr.png", dpi=110); fig.savefig(f"{out}/plan_martyr.svg")
