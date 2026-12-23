#!/usr/bin/env python3
"""Convertit le STEP de la machine complète en modèle léger pour la vue 3D de l'interface.

Entrée : CNC_machine_complete.step + courses.json (mecanique/bati_3d/, générés par machine_3d.py).
Le STEP a 4 groupes : 1_bati (fixe), 2_portique (axe Y), 3_chariot_X, 4_chariot_Z.

Sortie, dans public/modele/ :
  <nom>.glb   les pièces, fusionnées par groupe et par couleur (peu d'objets = affichage rapide) ;
              la visserie est à part pour pouvoir la cacher, et ce qui tourne avec les vis à billes aussi
              (le filet des vis n'y est pas : l'interface le dessine)
  <nom>.json  position de la pointe d'outil, courses de butée à butée, et boîte englobante de
              chaque pièce (sert aux alertes de collision), axe des vis à billes

Installation : pip install cadquery numpy      (environ 1 minute de calcul)
Exemples :
  python convertir_machine.py machine.step courses.json machine_legere --leger    (dans Git)
  python convertir_machine.py machine.step courses.json machine_detaillee         (pas dans Git : gros fichier,
      et avec les modèles JLCMC dedans il ne doit pas être publié, licence du fournisseur)
"""
import argparse, json, os, re, struct, time
from collections import defaultdict
import numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.TopLoc import TopLoc_Location
from OCP.BRep import BRep_Tool

GROUPES = ["1_bati", "2_portique", "3_chariot_X", "4_chariot_Z"]
# pièces entraînées par un moteur : vis à billes, accouplement, arbre
TOURNE = re.compile(r"vis a billes ([XYZ](?: [DG])?) |accouplement CXGB ([XYZ](?: [DG])?)$|moteur iCL57 axe ([XYZ](?: [DG])?) arbre")
UNITE = 0.02  # mm par pas : les positions sont rangées en entiers 16 bits (±655 mm)

args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
args.add_argument("step"); args.add_argument("courses"); args.add_argument("nom")
args.add_argument("--leger", action="store_true", help="sans visserie, facettes plus grosses (Raspberry Pi)")
args.add_argument("--sortie", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "modele"))
a = args.parse_args()
FLECHE, ANGLE = (0.6, 0.7) if a.leger else (0.15, 0.35)
t0 = time.time()

lecteur = STEPCAFControl_Reader()
lecteur.SetNameMode(True); lecteur.SetColorMode(True)
if int(lecteur.ReadFile(a.step)) != 1:
    raise SystemExit(f"STEP illisible : {a.step}")
doc = TDocStd_Document(TCollection_ExtendedString("cnc"))
lecteur.Transfer(doc)
formes = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
couleurs = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
print(f"STEP lu en {time.time() - t0:.0f} s")


def nom(l):
    n = TDataStd_Name()
    return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), n) else ""


def original(l):
    r = TDF_Label()
    return r if formes.GetReferredShape_s(l, r) else l


def composants(l):
    s = TDF_LabelSequence()
    formes.GetComponents_s(l, s)
    return [s.Value(i) for i in range(1, s.Length() + 1)]


def couleur(nom_piece, *etiquettes):
    q = Quantity_Color()
    for l in etiquettes:
        for genre in (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen):
            if couleurs.GetColor_s(l, genre, q) or couleurs.GetColor(formes.GetShape_s(l), genre, q):
                rvb = q.Values(Quantity_TOC_sRGB)
                return tuple(round(v, 2) for v in rvb)
    # les moteurs JLCMC arrivent sans couleur d'ensemble : noirs, comme les vrais
    return (0.12, 0.12, 0.13) if nom_piece.startswith("moteur") else (0.7, 0.7, 0.72)


def facettes(forme, grossier=False):
    """Points, normales et triangles d'une pièce. Les points ne sont pas partagés entre deux faces : arêtes nettes."""
    BRepMesh_IncrementalMesh(forme, *((0.4, False, 0.6) if grossier and not a.leger else (FLECHE, False, ANGLE)), True)
    P, N, T, base = [], [], [], 0
    e = TopExp_Explorer(forme, TopAbs_FACE)
    while e.More():
        face = TopoDS.Face_s(e.Current()); e.Next()
        loc = TopLoc_Location()
        m = BRep_Tool.Triangulation_s(face, loc)
        if m is None:
            continue
        tr = loc.Transformation()
        p = np.array([(q.X(), q.Y(), q.Z()) for q in (m.Node(i).Transformed(tr) for i in range(1, m.NbNodes() + 1))])
        t = np.array([m.Triangle(i).Get() for i in range(1, m.NbTriangles() + 1)]) - 1
        if face.Orientation() == TopAbs_REVERSED:
            t = t[:, ::-1]
        nt = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        n = np.zeros_like(p)
        for k in range(3):
            np.add.at(n, t[:, k], nt)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        P.append(p); N.append(n); T.append(t + base); base += len(p)
    return (np.vstack(P), np.vstack(N), np.vstack(T)) if P else None


lots = defaultdict(list)   # (groupe, famille, couleur) -> [(P, N, T)]
boites = []
vis_billes = {}            # « Y D », « Y G », « X », « Z » -> boîte de la partie filetée
pointe = None


def parcourir(l, chemin, loc):
    global pointe
    o = original(l)
    ici = loc.Multiplied(formes.GetLocation_s(l))
    enfants = composants(o)
    if enfants:
        for c in enfants:
            parcourir(c, chemin + [nom(original(c)) or nom(c)], ici)
        return
    groupe = next((g for g in chemin if g in GROUPES), None)
    if groupe is None:
        inconnus.add(" / ".join(chemin[:3]))
        groupe = "1_bati"        # groupe inconnu : affiché, mais immobile
    vis = any("visserie" in c for c in chemin)
    if vis and a.leger:
        return
    # les moteurs JLCMC pèsent plus de la moitié du modèle : facettes un peu plus grosses, ça ne se voit pas
    f = facettes(formes.GetShape_s(o), grossier=(nom(l) or nom(o)).startswith("moteur"))
    if f is None:
        return
    P, N, T = f
    tr = ici.Transformation()
    M = np.array([[tr.Value(i, j) for j in range(1, 5)] for i in range(1, 4)])
    P = P @ M[:, :3].T + M[:, 3]
    N = N @ M[:, :3].T
    n = nom(l) or nom(o)
    if n.startswith("fraise"):   # l'outil est dessiné par l'interface, selon la bibliothèque d'outils
        pointe = [float((P[:, 0].min() + P[:, 0].max()) / 2), float((P[:, 1].min() + P[:, 1].max()) / 2), float(P[:, 2].min())]
        return
    boite = {"groupe": groupe, "nom": n, "min": np.round(P.min(0), 2).tolist(), "max": np.round(P.max(0), 2).tolist()}
    if not vis:
        boites.append(boite)
    famille = "visserie" if vis else "pieces"
    tourne = TOURNE.match(n)
    if tourne:
        axe = next(x for x in tourne.groups() if x)
        if n.endswith("filetee"):
            vis_billes[axe] = {k: v for k, v in boite.items() if k != "nom"}
            return
        famille = "tourne_" + axe.replace(" ", "_")
    lots[(groupe, famille, couleur(n, l, o))].append((P, N, T))


inconnus = set()
libres = TDF_LabelSequence()
formes.GetFreeShapes(libres)
for i in range(1, libres.Length() + 1):
    parcourir(libres.Value(i), [], TopLoc_Location())
if inconnus:
    print("ATTENTION, groupes inconnus (affichés immobiles) :", *sorted(inconnus), sep="\n  ")
if pointe is None:
    raise SystemExit("Pièce « fraise… » introuvable : impossible de placer la pointe d'outil")

# ---------------------------------------------------------------- écriture du GLB
binaire, vues, acces, maillages, noeuds, materiaux = bytearray(), [], [], [], [], []


def ajouter(tableau, type_, comp, cible, bornes=False, norme=False):
    while len(binaire) % 4:
        binaire.append(0)
    brut = tableau.tobytes()
    vue = {"buffer": 0, "byteOffset": len(binaire), "byteLength": len(brut), "target": cible}
    if cible == 34962:
        vue["byteStride"] = tableau.strides[0]
    vues.append(vue); binaire.extend(brut)
    acc = {"bufferView": len(vues) - 1, "componentType": comp, "count": tableau.shape[0], "type": type_}
    if bornes:
        acc["min"] = tableau[:, :3].min(0).tolist(); acc["max"] = tableau[:, :3].max(0).tolist()
    if norme:
        acc["normalized"] = True
    acces.append(acc)
    return len(acces) - 1


total = 0
parents = {}
for g in GROUPES:
    parents[g] = len(noeuds); noeuds.append({"name": g, "children": []})
for (g, famille, rvb), pieces in sorted(lots.items()):
    P, N, T, base = [], [], [], 0
    for p, n, t in pieces:
        P.append(p); N.append(n); T.append(t + base); base += len(p)
    P, N, T = np.vstack(P), np.vstack(N), np.vstack(T)
    if np.abs(P).max() / UNITE > 32767:
        raise SystemExit("Pièce à plus de 655 mm du centre : augmenter UNITE")
    pq = np.zeros((len(P), 4), np.int16); pq[:, :3] = np.round(P / UNITE)   # 4e valeur : alignement
    nq = np.zeros((len(N), 4), np.int8); nq[:, :3] = np.round(N * 127)
    idx = T.astype(np.uint32).reshape(-1, 1)
    lin = [round(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92, 4) for v in rvb]   # glTF : couleurs linéaires
    materiaux.append({"pbrMetallicRoughness": {"baseColorFactor": lin + [1], "metallicFactor": 0.35, "roughnessFactor": 0.55}})
    maillages.append({"primitives": [{"attributes": {
        "POSITION": ajouter(pq, "VEC3", 5122, 34962, bornes=True), "NORMAL": ajouter(nq, "VEC3", 5120, 34962, norme=True)},
        "indices": ajouter(idx, "SCALAR", 5125, 34963), "material": len(materiaux) - 1}]})
    noeuds[parents[g]]["children"].append(len(noeuds))
    noeuds.append({"name": f"{famille}_{len(noeuds)}", "mesh": len(maillages) - 1, "scale": [UNITE] * 3})
    total += len(T)
for n in noeuds:
    if n.get("children") == []:
        del n["children"]
gltf = {"asset": {"version": "2.0", "generator": "convertir_machine.py"}, "extensionsUsed": ["KHR_mesh_quantization"],
        "extensionsRequired": ["KHR_mesh_quantization"], "scene": 0, "scenes": [{"nodes": list(parents.values())}],
        "nodes": noeuds, "meshes": maillages, "materials": materiaux, "accessors": acces, "bufferViews": vues,
        "buffers": [{"byteLength": len(binaire)}]}
j = json.dumps(gltf, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
binaire.extend(b"\0" * (-len(binaire) % 4))
os.makedirs(a.sortie, exist_ok=True)
with open(os.path.join(a.sortie, a.nom + ".glb"), "wb") as f:
    f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(binaire)))
    f.write(struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(binaire), b"BIN\0") + binaire)

fusion = json.load(open(a.courses, encoding="utf-8"))["fusion"]
nez = min(b["min"][2] for b in boites if b["groupe"] == "4_chariot_Z")
with open(os.path.join(a.sortie, a.nom + ".json"), "w", encoding="utf-8") as f:
    json.dump({"source": os.path.basename(a.step), "pointe": [round(v, 2) for v in pointe], "sortieOutil": round(nez - pointe[2], 2),
               "butees": {k.lower(): [fusion[k]["min"], fusion[k]["max"]] for k in "XYZ"}, "vis": vis_billes, "boites": boites}, f, ensure_ascii=False, separators=(",", ":"))
print(f"{a.nom} : {total} triangles, {len(maillages)} objets, {(len(binaire) + len(j)) / 1e6:.1f} Mo, pointe {pointe}, {time.time() - t0:.0f} s")
