"""Outils OCP pour garder les couleurs des STEP (carte KiCad + pièces) : assemblage, écriture, rendu."""
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool, XCAFDoc_ColorType
from OCP.XCAFPrs import (XCAFPrs_DocumentExplorer, XCAFPrs_DocumentExplorerFlags_OnlyLeafNodes, XCAFPrs,
                         XCAFPrs_IndexedDataMapOfShapeStyle)
from OCP.TDF import TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.TopLoc import TopLoc_Location
from OCP.gp import gp_Trsf, gp_Vec
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopTools import TopTools_IndexedMapOfShape
import cadquery as cq


def _hex(c):
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _qcol(c):
    r, g, b = _hex(c) if isinstance(c, str) else c
    return Quantity_Color(r, g, b, Quantity_TOC_RGB)


def _nom(lab, nom):
    """Noms sans accents (Fusion 360 lit mal l'UTF-8 des noms STEP)."""
    import unicodedata
    nom = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode().replace(" ", "_")
    TDataStd_Name.Set_s(lab, TCollection_ExtendedString(nom))


def _loc(dx=0.0, dy=0.0, dz=0.0):
    t = gp_Trsf(); t.SetTranslation(gp_Vec(dx, dy, dz)); return TopLoc_Location(t)


def _shape(wp):
    if isinstance(wp, cq.Workplane):
        v = wp.vals()
        return (v[0] if len(v) == 1 else cq.Compound.makeCompound(v)).wrapped
    return wp.wrapped if hasattr(wp, "wrapped") else wp


class Assemblage:
    """Document XCAF : une racine nommée, des formes CadQuery colorées et des STEP importés (couleurs gardées)."""
    def __init__(self, nom):
        self.doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
        self.st = XCAFDoc_DocumentTool.ShapeTool_s(self.doc.Main())
        self.ct = XCAFDoc_DocumentTool.ColorTool_s(self.doc.Main())
        self.racine = self.st.NewShape(); _nom(self.racine, nom)

    def forme(self, nom, wp, couleur, dx=0.0, dy=0.0, dz=0.0, parent=None):
        lab = self.st.AddShape(_shape(wp), False); _nom(lab, nom)
        self.ct.SetColor(lab, _qcol(couleur), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
        comp = self.st.AddComponent(parent or self.racine, lab, _loc(dx, dy, dz)); _nom(comp, nom)
        return lab

    def groupe(self, nom, pieces, dx=0.0, dy=0.0, dz=0.0):
        """pieces = {nom: (Workplane, couleur)} -> sous-assemblage."""
        g = self.st.NewShape(); _nom(g, nom)
        for n, (wp, c) in pieces.items():
            self.forme(n, wp, c, parent=g)
        comp = self.st.AddComponent(self.racine, g, _loc(dx, dy, dz)); _nom(comp, nom)
        return g

    def step(self, nom, fichier, dx=0.0, dy=0.0, dz=0.0):
        """Lit un STEP DANS ce document (couleurs gardées) et le place comme composant."""
        avant = TDF_LabelSequence(); self.st.GetFreeShapes(avant)
        deja = {avant.Value(i).Tag() for i in range(1, avant.Length() + 1)}
        r = STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True)
        assert r.ReadFile(fichier) == IFSelect_RetDone, fichier
        r.Transfer(self.doc)
        apres = TDF_LabelSequence(); self.st.GetFreeShapes(apres)
        for i in range(1, apres.Length() + 1):
            lab = apres.Value(i)
            if lab.Tag() in deja or lab.IsEqual(self.racine): continue
            comp = self.st.AddComponent(self.racine, lab, _loc(dx, dy, dz)); _nom(comp, nom); _nom(lab, nom)

    def ecrire(self, fichier):
        self.st.UpdateAssemblies()
        w = STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True)
        w.Transfer(self.doc, STEPControl_AsIs)
        assert w.Write(fichier) == IFSelect_RetDone


def faces_colorees(doc, exclure=()):
    """[(TopoDS_Face placée, (r, g, b), nom du composant de 1er niveau)] pour le rendu."""
    res = []
    ex = XCAFPrs_DocumentExplorer(doc, XCAFPrs_DocumentExplorerFlags_OnlyLeafNodes)
    while ex.More():
        n = ex.Current()
        chemin = _noms(doc, n.Id.ToCString())
        if any(x in chemin for x in exclure):
            ex.Next(); continue
        base = XCAFDoc_ShapeTool.GetShape_s(n.RefLabel)
        styles = XCAFPrs_IndexedDataMapOfShapeStyle()
        XCAFPrs.CollectStyleSettings_s(n.RefLabel, TopLoc_Location(), styles)
        idx = TopTools_IndexedMapOfShape(); couleurs = {}
        def mettre(sh, rgb, force):
            i = idx.Add(sh)
            if force or i not in couleurs: couleurs[i] = rgb
        for i in range(1, styles.Extent() + 1):
            s = styles.FindFromIndex(i)
            if not s.IsSetColorSurf(): continue
            c = s.GetColorSurf(); rgb = (c.Red(), c.Green(), c.Blue())
            k = styles.FindKey(i)
            if k.ShapeType() == TopAbs_FACE:
                mettre(k, rgb, True)
            else:
                e = TopExp_Explorer(k, TopAbs_FACE)
                while e.More():
                    mettre(e.Current(), rgb, False); e.Next()
        defaut = n.Style.GetColorSurf() if n.Style.IsSetColorSurf() else None
        defaut = (defaut.Red(), defaut.Green(), defaut.Blue()) if defaut else (0.6, 0.6, 0.6)
        e = TopExp_Explorer(base, TopAbs_FACE)
        while e.More():
            f = e.Current()
            res.append((f.Moved(n.Location), couleurs.get(idx.FindIndex(f), defaut), chemin))
            e.Next()
        ex.Next()
    return res


def rendu(faces, fichier, titre="", vue=(-1.0, -1.25, 1.35), haut=(0, 1, 0.2), zoom=1.15, taille=(1400, 1400),
          transparents=(), eclate=None, focal=None):
    """faces = faces_colorees(...) ; transparents / eclate : par sous-chaîne du chemin (nom de composant)."""
    import numpy as np, pyvista as pv
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.BRep import BRep_Tool
    from OCP.TopoDS import TopoDS
    from OCP.TopLoc import TopLoc_Location as TL
    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, window_size=taille); pl.set_background("white")
    paquets = {}
    for f, rgb, chemin in faces:
        f = TopoDS.Face_s(f)
        BRepMesh_IncrementalMesh(f, 0.08, False, 0.3, True)
        l = TL(); tri = BRep_Tool.Triangulation_s(f, l)
        if tri is None: continue
        tr = l.Transformation()
        P = []
        for i in range(1, tri.NbNodes() + 1):
            p = tri.Node(i).Transformed(tr); P.append((p.X(), p.Y(), p.Z()))
        rev = f.Orientation() == 1
        T = []
        for i in range(1, tri.NbTriangles() + 1):
            a, b, c = tri.Triangle(i).Get()
            T.append((a - 1, c - 1, b - 1) if rev else (a - 1, b - 1, c - 1))
        op = 0.25 if any(t in chemin for t in transparents) else 1.0
        dz = 0.0
        for k, v in (eclate or {}).items():
            if k in chemin: dz = v
        cle = (tuple(round(x, 3) for x in rgb), op, dz)
        paquets.setdefault(cle, []).append((np.array(P), np.array(T)))
    for (rgb, op, dz), morceaux in paquets.items():
        Ps, Fs, n = [], [], 0
        for P, T in morceaux:
            Ps.append(P + (0, 0, dz)); Fs.append(np.hstack([np.full((len(T), 1), 3), T + n]).ravel()); n += len(P)
        m = pv.PolyData(np.vstack(Ps), np.hstack(Fs))
        pl.add_mesh(m, color=rgb, opacity=op, smooth_shading=True, split_sharp_edges=True, specular=0.3, ambient=0.22)
    if titre: pl.add_text(titre, font_size=12, color="black")
    pl.camera_position = "iso"
    cam = pl.camera; fp = np.array(focal if focal is not None else cam.focal_point)
    dist = np.linalg.norm(np.array(cam.position) - np.array(cam.focal_point))
    v = np.array(vue, float) / np.linalg.norm(vue)
    cam.focal_point = tuple(fp); cam.position = tuple(fp + v * dist); cam.up = haut
    if focal is None: pl.reset_camera()
    pl.camera.zoom(zoom)
    pl.screenshot(fichier); pl.close()


def _noms(doc, ident):
    """Chemin d'étiquettes XCAF -> noms des composants ('coque/...')."""
    from OCP.TDF import TDF_Tool, TDF_Label
    from OCP.TCollection import TCollection_AsciiString
    noms = []
    for e in ident.strip("/").split("/"):
        e = e.rstrip(".")
        lab = TDF_Label(); TDF_Tool.Label_s(doc.GetData(), TCollection_AsciiString(e), lab)
        att = TDataStd_Name()
        if not lab.IsNull() and lab.FindAttribute(TDataStd_Name.GetID_s(), att):
            noms.append(att.Get().ToExtString())
    return "/".join(noms)
