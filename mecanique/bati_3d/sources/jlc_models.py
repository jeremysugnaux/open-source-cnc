"""Modèles 3D officiels JLCMC (téléchargés à la main : fiche produit > CAD > STEP), recalés dans les
repères locaux utilisés par machine_3d.py. Si un fichier manque, machine_3d.py garde sa pièce dessinée.

Dossier : mecanique/bati_3d/modeles_jlc/ (non versionné, voir README) ou variable CNC_MODELES_JLC.
"""
import os
import cadquery as cq

DIR = os.environ.get("CNC_MODELES_JLC", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "modeles_jlc"))
_cache = {}


def _load(fname):
    p = os.path.join(DIR, fname)
    if not os.path.exists(p):
        return None
    if p not in _cache:
        _cache[p] = cq.importers.importStep(p).solids().vals()
    return _cache[p]


def _comp(solids):
    return cq.Compound.makeCompound(solids)


def motor():
    """iCL57-23 : local = face de fixation z=0 (centrage Ø38,1 jusqu'à 1,6), corps vers -z, arbre vers +z,
    trous 47,14 aux coins (alignés x/y). Fichier JLC : axe z, face à z=94,7, axe en (-5,2 ; -2,3)."""
    s = _load("iCL57-23.stp")
    if not s:
        return None
    mv = cq.Vector(5.2, 2.3, -94.7)
    shaft = [x for x in s if x.BoundingBox().xlen < 9 and x.BoundingBox().zlen > 80]
    body = [x for x in s if x not in shaft]
    return {"corps": _comp(body).translate(mv), "arbre": _comp(shaft).translate(mv)}


def fk12():
    """E-FK-12 : local = face d'appui de la bride côté corps à z=0, corps Ø36 vers +z (traverse MP-009/015),
    bride Ø54×6 + écrou de blocage vers -z, trous PCD 44 à 45°. Fichier JLC : axe x, face à x=-41,1, centre (y -18,1 ; z -7,1)."""
    s = _load("E-FK-12.step")
    if not s:
        return None
    c = _comp(s).translate(cq.Vector(41.1, 18.1, 7.1))
    c = c.rotate(cq.Vector(), cq.Vector(0, 1, 0), -90)      # +x -> +z
    return c.rotate(cq.Vector(), cq.Vector(0, 0, 1), 45)


def tnut_m5():
    """TPAE-D-6-M5 : local = face de la rainure z=0, écrou vers +z, rainure le long de x."""
    s = _load("TPAE-D-6-M5.step")
    if not s:
        return None
    pl = cq.Plane(origin=(-5, 0, 0), xDir=(0, -1, 0), normal=(1, 0, 0))
    return _comp(s).moved(cq.Location(pl))


def tpdc3534():
    """Équerre TPDC3-206-3534 : coin en (0,0), ailes le long de +x et +y, hauteur z -34…0."""
    s = _load("TPDC3-206-3534-ZP.step")
    return _comp(s) if s else None


def tpdd_plate():
    """Plaque TPDD-206-2040Y seule (sans ses écrous) : x 0…80, y ±19, z -3…0 (face d'appui z=0)."""
    s = _load("TPDD-206-2040Y-ZP.step")
    if not s:
        return None
    return max(s, key=lambda x: x.Volume())


def tpdc5014():
    s = _load("TPDC3-206-5014-ZP.step")
    return _comp(s) if s else None


def tpdl():
    s = _load("TPDL-206-2040-ZP.step")
    return _comp(s) if s else None


def available():
    return sorted(f for f in os.listdir(DIR)) if os.path.isdir(DIR) else []
