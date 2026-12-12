"""Génère outillage/outils_depart_cncfraises.json (format de la bibliothèque d'outils de l'interface)
et imprime le tableau des paramètres de départ pour le README.

Données relevées le 12 déc 2026 sur cncfraises.fr (catalogue) et paramCoupe V2 (Vc, fz par matière).
Calcul = celui de paramCoupe : n = Vc*1000/(pi*D), plafonné à 24 000 tr/min ; Vf = n*Z*fz ; ap = k*D.
On ajoute la contrainte de la broche à air : pas sous 8 000 tr/min (on remonte n et on garde fz).
"""
import json, math, pathlib

NMAX, NMIN = 24000, 8000
K = {"k0.4": 0.4, "k0.6": 0.6}  # rigidité "faible" et "moyenne" (paramCoupe)

# ref, nom court, type interface, D, Z, queue, LU, LT, revêtement, prix EUR TTC, {matière: (Vc, fz)}, matière principale
OUTILS = [
    ("FC1D6_3_12_DLC", "1 dent Ø3 DLC queue 6", "plate", 3, 1, 6, 12, 50, "DLC", 28.90,
     {"Aluminium": (120, 0.013), "Thermoplastiques/PVC": (200, 0.038), "Panneau Composite Alu": (120, 0.07)}, "Aluminium"),
    ("FC1D6_4_12_DLC", "1 dent Ø4 DLC queue 6", "plate", 4, 1, 6, 12, 50, "DLC", 27.90,
     {"Aluminium": (120, 0.018), "Thermoplastiques/PVC": (200, 0.048), "Panneau Composite Alu": (120, 0.10)}, "Aluminium"),
    ("FC2DA600_300", "2 dents Ø3 alu DLC", "plate", 3, 2, 6, 9, 50, "DLC", 20.90,
     {"Aluminium": (120, 0.013), "Thermoplastiques/PVC": (200, 0.038)}, "Aluminium"),
    ("FC2DA600", "2 dents Ø6 alu DLC", "plate", 6, 2, 6, 18, 50, "DLC", 23.90,
     {"Aluminium": (120, 0.023), "Thermoplastiques/PVC": (200, 0.078)}, "Aluminium"),
    ("FC3DA600", "3 dents Ø6 alu DLC", "plate", 6, 3, 6, 18, 50, "DLC", 23.90,
     {"Aluminium": (120, 0.023), "Thermoplastiques/PVC": (200, 0.078)}, "Aluminium"),
    ("FC1DA3008", "1 dent Ø3,175 spéciale alu/plastique", "plate", 3.175, 1, 3.175, 8, 38, "aucun", 10.90,
     {"Thermoplastiques/PVC": (200, 0.038), "Aluminium": (120, 0.013), "Acetate": (180, 0.038)}, "Thermoplastiques/PVC"),
    ("FC2DH600", "2 dents Ø6 hélicoïdale bois", "plate", 6, 2, 6, 25, 50, "aucun", 27.90,
     {"MDF": (300, 0.027), "Contreplaqué": (350, 0.024), "Bois dur": (300, 0.022), "Thermoplastiques/PVC": (200, 0.078)}, "MDF"),
    ("FCCOMP625EB", "2 dents Ø6 compression EVOBLACK", "plate", 6, 2, 6, 25, 60, "TiXCo3", 32.90,
     {"Contreplaqué": (350, 0.024), "MDF": (300, 0.027), "Melamine/Agglo": (200, 0.06)}, "Contreplaqué"),
    ("FC2D3012FTEVO", "2 dents Ø3,175 Fishtail EVO", "plate", 3.175, 2, 3.175, 12, 38, "aucun", 12.90,
     {"MDF": (300, 0.018), "Contreplaqué": (350, 0.016), "Thermoplastiques/PVC": (200, 0.038)}, "MDF"),
]

def calc(D, Z, vc, fz):
    n = vc * 1000 / (math.pi * D)
    note = ""
    if n > NMAX: n, note = NMAX, "plafonné 24k"
    if n < NMIN: n, note = NMIN, "remonté à 8k (broche air)"
    return round(n), round(n * Z * fz), note

lignes, outils_json = [], []
for i, (ref, nom, typ, D, Z, Q, LU, LT, rev, prix, mats, princ) in enumerate(OUTILS, start=1):
    for mat, (vc, fz) in mats.items():
        n, vf, note = calc(D, Z, vc, fz)
        lignes.append(f"| {ref} | {mat} | {vc} | {fz} | {n} | {vf} | {round(0.4*D,1)} / {round(0.6*D,1)} | {note} |")
    vc, fz = mats[princ]
    n, vf, _ = calc(D, Z, vc, fz)
    outils_json.append({
        "numero": i, "nom": f"{ref} {nom}", "type": typ, "diametre": D, "dents": Z,
        "longueur_coupe": LU, "longueur_sortie": None, "matiere": "carbure", "revetement": rev,
        "notes": f"cncfraises.fr, queue Ø{Q}, LT {LT} mm, {prix:.2f} EUR TTC (12.12.2026). Autres matières : "
                 + "; ".join(f"{m} Vc {v} fz {f}" for m, (v, f) in mats.items() if m != princ)
                 + ". Mesurer la sortie de pince au montage.",
        "vitesse_conseillee": n, "avance_conseillee": vf, "matiere_usinee": princ,
    })

out = pathlib.Path(__file__).resolve().parent.parent / "outils_depart_cncfraises.json"
out.write_text(json.dumps(outils_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("\n".join(lignes))
