"""Fusion : dessine le porte-stylo léger, une seule pièce imprimée à plat, sans ressort.

Deux lames fines relient le montant (vissé sur MP-014) au chariot (qui porte le stylo).
Elles plient et laissent le stylo monter de quelques mm : ce sont elles, le ressort.

Utilitaires > Compléments > Scripts et compléments (Maj+S) > « + » > Script existant :
choisir le dossier fusion_porte_stylo_leger, puis Exécuter. Le script ouvre un nouveau document.
Ensuite : Modifier > Modifier les paramètres.

Repère : Z en haut, z = 0 au bas de MP-014, x = 0 au milieu de MP-014,
y = 0 à l'avant (côté du V), MP-014 en y = prof (côté posé sur le plateau de l'imprimante).
"""
import adsk.core, adsk.fusion, traceback

# (nom, expression, commentaire)
PARAMETRES = [
    ("lame_ep", "0.9 mm", "RÉGLAGE : épaisseur des lames (plus fin = plus souple)"),
    ("lame_long", "45 mm", "RÉGLAGE : longueur des lames (plus long = plus souple)"),
    ("descente", "58 mm", "RÉGLAGE : bas du chariot sous le bas de MP-014"),
    ("collier", "5.5 mm", "RÉGLAGE : largeur du passage des colliers de serrage"),
    ("tete_d", "9 mm", "RÉGLAGE : diamètre libre autour des têtes M3 de MP-014 (rondelle M3 = 7)"),
    ("prof", "11 mm", "épaisseur de toute la pièce (fixée par les vis M6×20 : ne pas réduire)"),
    ("lame_ecart", "34 mm", "distance entre les deux lames"),
    ("chariot_h", "44 mm", "hauteur du chariot"),
    ("chariot_l", "16 mm", "largeur du chariot"),
    ("v_prof", "5.5 mm", "profondeur du V à 90° (stylos de 5 à 15 mm)"),
    ("x_vis", "-47.5 mm", "colonne de trous M6 de MP-014"),
    ("z_vis", "9 mm", "premier trou M6 au-dessus du bas de MP-014"),
    ("pas_vis", "35 mm", "écart des trous M6"),
    ("patte_d", "14 mm", "diamètre des pattes autour des trous M6"),
    ("x_m3", "-53.6 mm", "colonne de vis M3 de MP-014 à éviter"),
    ("z_m3", "15 mm", "première vis M3 au-dessus du bas de MP-014"),
    ("pas_m3", "20 mm", "écart des deux vis M3"),
    ("x_gauche", "x_m3 + tete_d / 2 + 0.1 mm", "bord gauche du montant, à droite des têtes M3"),
    ("x_lame", "x_gauche + 12 mm", "bord droit du montant, départ des lames"),
    ("x_chariot", "x_lame + lame_long", "bord gauche du chariot"),
    ("x_stylo", "x_chariot + chariot_l / 2", "axe du stylo"),
    ("z_bas", "-descente", "bas de la pièce"),
    ("z_haut", "z_vis + pas_vis + patte_d / 2", "haut du montant"),
    ("z_milieu", "z_bas + chariot_h / 2", "milieu du chariot"),
]

NOUVEAU = COUPE = JOINT = None  # opérations, remplies dans run()
AXES = {"x": 0, "y": 1, "z": 2}


class Atelier:
    """Petites fonctions pour dessiner dans un composant."""

    def __init__(self, design, comp):
        self.design, self.comp = design, comp
        self.plans = {"xy": comp.xYConstructionPlane, "xz": comp.xZConstructionPlane, "yz": comp.yZConstructionPlane}
        self.corps = None

    def val(self, expr):
        """Valeur en cm (unité interne de Fusion)."""
        return self.design.unitsManager.evaluateExpression(expr, "cm")

    def esquisse(self, plan, nom, polygones=(), cercles=()):
        """polygones : listes de points (expr, expr) ; cercles : (expr, expr, diamètre)."""
        sk = self.comp.sketches.add(self.plans[plan])
        sk.name = nom
        self.sk, self.plan, self.ancres = sk, plan, [("0", "0", sk.originPoint)]
        for pts in polygones:
            self._polygone(pts)
        for u, v, d in cercles:
            self._cercle(u, v, d)
        return sk

    def _espace(self, u, v):
        p = [0.0, 0.0, 0.0]
        p[AXES[self.plan[0]]], p[AXES[self.plan[1]]] = u, v
        return self.sk.modelToSketchSpace(adsk.core.Point3D.create(*p))

    def _polygone(self, pts):
        pos = [self._espace(self.val(u), self.val(v)) for u, v in pts]
        lignes = self.sk.sketchCurves.sketchLines
        n = len(pts)
        premiere = precedente = lignes.addByTwoPoints(pos[0], pos[1])
        sommets = [premiere.startSketchPoint, premiere.endSketchPoint]
        for i in range(2, n):
            precedente = lignes.addByTwoPoints(precedente.endSketchPoint, pos[i])
            sommets.append(precedente.endSketchPoint)
        lignes.addByTwoPoints(precedente.endSketchPoint, premiere.startSketchPoint)
        for (u, v), s in zip(pts, sommets):
            self._coter(u, v, s)

    def _cercle(self, u, v, d):
        centre = self._espace(self.val(u), self.val(v))
        c = self.sk.sketchCurves.sketchCircles.addByCenterRadius(centre, self.val(d) / 2)
        self._coter(u, v, c.centerSketchPoint)
        texte = adsk.core.Point3D.create(centre.x + self.val(d) * 0.6, centre.y + self.val(d) * 0.6, 0)
        self.sk.sketchDimensions.addDiameterDimension(c, texte).parameter.expression = d

    def _coter(self, u, v, point):
        """Fixe un point : aligné sur un point déjà coté de même position, sinon coté depuis l'origine."""
        zero = self._espace(0, 0)
        for k, expr in enumerate((u, v)):
            unite = self._espace(1, 0) if k == 0 else self._espace(0, 1)
            horizontal = abs(unite.x - zero.x) > 0.5
            ancre = next((a[2] for a in self.ancres if a[k] == expr), None)
            if ancre is not None:
                gc = self.sk.geometricConstraints
                (gc.addVerticalPoints if horizontal else gc.addHorizontalPoints)(ancre, point)
                continue
            o = adsk.fusion.DimensionOrientations
            sens = o.HorizontalDimensionOrientation if horizontal else o.VerticalDimensionOrientation
            g = point.geometry
            texte = adsk.core.Point3D.create(g.x / 2, g.y + 0.4, 0) if horizontal else adsk.core.Point3D.create(g.x + 0.4, g.y / 2, 0)
            dim = self.sk.sketchDimensions.addDistanceDimension(self.sk.originPoint, point, sens, texte)
            # une cote est toujours positive : on retourne l'expression d'un point du côté négatif
            dim.parameter.expression = expr if self.val(expr) > 0 else "-(" + expr + ")"
        self.ancres.append((u, v, point))

    def _profils(self):
        col = adsk.core.ObjectCollection.create()
        for i in range(self.sk.profiles.count):
            col.add(self.sk.profiles.item(i))
        if col.count == 0:
            raise RuntimeError("Aucun profil fermé dans l'esquisse « " + self.sk.name + " »")
        return col

    def extruder(self, nom, op, de, a):
        """Extrude l'esquisse courante de la cote `de` à la cote `a`, le long de l'axe normal au plan."""
        axe = ({"x", "y", "z"} - set(self.plan)).pop()
        n = self.sk.xDirection.crossProduct(self.sk.yDirection)
        positif = (n.x, n.y, n.z)[AXES[axe]] > 0
        vi, fu = adsk.core.ValueInput, adsk.fusion
        ext = self.comp.features.extrudeFeatures
        e = ext.createInput(self._profils(), op)
        if de != "0":
            e.startExtent = fu.OffsetStartDefinition.create(vi.createByString(de if positif else "-(" + de + ")"))
        longueur = fu.DistanceExtentDefinition.create(vi.createByString("(" + a + ") - (" + de + ")"))
        d = fu.ExtentDirections
        e.setOneSideExtent(longueur, d.PositiveExtentDirection if positif else d.NegativeExtentDirection)
        if op == COUPE:
            e.participantBodies = [self.corps]
        return self._fini(ext.add(e), nom, op)

    def tourner(self, nom, op):
        rev = self.comp.features.revolveFeatures
        r = rev.createInput(self._profils(), self.comp.zConstructionAxis, op)
        r.setAngleExtent(False, adsk.core.ValueInput.createByString("360 deg"))
        if op == COUPE:
            r.participantBodies = [self.corps]
        return self._fini(rev.add(r), nom, op)

    def _fini(self, f, nom, op):
        f.name = nom
        self.sk.isVisible = False
        if op == NOUVEAU:
            self.corps = f.bodies.item(0)
            self.corps.name = self.comp.name
        return f

    def arrondir(self, nom, sommets, rayon):
        """Congé sur les arêtes parallèles à Y qui passent par les points (x, z)."""
        aretes = adsk.core.ObjectCollection.create()
        cibles = [(self.val(x), self.val(z)) for x, z in sommets]
        for i in range(self.corps.edges.count):
            e = self.corps.edges.item(i)
            if not (e.startVertex and e.endVertex):
                continue
            p, q = e.startVertex.geometry, e.endVertex.geometry
            if abs(p.x - q.x) < 1e-4 and abs(p.z - q.z) < 1e-4 and abs(p.y - q.y) > 0.1:
                if any(abs(p.x - x) < 1e-3 and abs(p.z - z) < 1e-3 for x, z in cibles):
                    aretes.add(e)
        if aretes.count != len(cibles):
            raise RuntimeError("%s : %d arêtes trouvées sur %d" % (nom, aretes.count, len(cibles)))
        conges = self.comp.features.filletFeatures
        c = conges.createInput()
        c.addConstantRadiusEdgeSet(aretes, adsk.core.ValueInput.createByString(rayon), False)
        conges.add(c).name = nom


def rect(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def dessiner(a, avertir):
    a.esquisse("xz", "Montant", [rect("x_gauche", "x_lame", "z_bas", "z_haut")])
    a.extruder("Montant", NOUVEAU, "0", "prof")
    trous = [("x_vis", "z_vis"), ("x_vis", "z_vis + pas_vis")]
    a.esquisse("xz", "Pattes des vis M6", cercles=[(x, z, "patte_d") for x, z in trous])
    a.extruder("Pattes des vis M6", JOINT, "0", "prof")

    coins = []
    for nom, signe in (("Lame du bas", "-"), ("Lame du haut", "+")):
        z0 = "z_milieu %s lame_ecart / 2 - lame_ep / 2" % signe
        z1 = "z_milieu %s lame_ecart / 2 + lame_ep / 2" % signe
        # 1 mm de recouvrement de chaque côté pour souder la lame aux deux blocs
        a.esquisse("xz", nom, [rect("x_lame - 1 mm", "x_chariot + 1 mm", z0, z1)])
        a.extruder(nom, JOINT, "0", "prof")
        coins += [(x, z) for x in ("x_lame", "x_chariot") for z in (z0, z1)]
    a.esquisse("xz", "Chariot", [rect("x_chariot", "x_chariot + chariot_l", "z_bas", "z_bas + chariot_h")])
    a.extruder("Chariot", JOINT, "0", "prof")
    try:
        a.arrondir("Arrondis au pied des lames", coins, "2 mm")
    except Exception as err:
        avertir.append("Pied des lames (%s)" % err)

    a.esquisse("xy", "V du stylo", [[("x_stylo - v_prof - 1 mm", "-1 mm"), ("x_stylo + v_prof + 1 mm", "-1 mm"), ("x_stylo", "v_prof")]])
    a.extruder("V du stylo", COUPE, "z_bas - 1 mm", "z_bas + chariot_h + 1 mm")
    for nom, z in (("Passage du collier du bas", "z_milieu - 9 mm"), ("Passage du collier du haut", "z_milieu + 9 mm")):
        # fond en toit à 45° : aucun plafond plat, donc aucun support à l'impression
        bas, haut = z + " - collier / 2", z + " + collier / 2"
        a.esquisse("yz", nom, [[("prof + 1 mm", bas), ("prof + 1 mm", haut), ("prof - 1.4 mm", haut),
                   ("prof - 1.4 mm - collier / 2", z), ("prof - 1.4 mm", bas)]])
        a.extruder(nom, COUPE, "x_chariot - 1 mm", "x_chariot + chariot_l + 1 mm")

    a.esquisse("xz", "Trous M6", cercles=[(x, z, "6.6 mm") for x, z in trous])
    a.extruder("Trous M6", COUPE, "-1 mm", "prof + 1 mm")
    # Les vis M3 des patins Z ont des têtes cylindriques qui dépassent devant MP-014.
    a.esquisse("xz", "Dégagements des têtes M3", cercles=[("x_m3", "z_m3", "tete_d"), ("x_m3", "z_m3 + pas_m3", "tete_d")])
    a.extruder("Dégagements des têtes M3", COUPE, "-1 mm", "prof + 1 mm")


def run(context):
    global NOUVEAU, COUPE, JOINT
    ui = None
    etape = "ouverture du document"
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        op = adsk.fusion.FeatureOperations
        NOUVEAU, COUPE, JOINT = op.NewBodyFeatureOperation, op.CutFeatureOperation, op.JoinFeatureOperation

        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        if hasattr(design, "designIntent"):  # versions récentes : pièce + assemblage dans un même document
            design.designIntent = adsk.fusion.DesignIntentTypes.HybridDesignIntentType
        design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits

        for nom, expr, note in PARAMETRES:
            etape = "paramètre " + nom
            design.userParameters.add(nom, adsk.core.ValueInput.createByString(expr), "mm", note)

        avertir = []
        for nom in ("Porte-stylo léger",):
            etape = "pièce " + nom
            occ = design.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            occ.component.name = nom
            a = Atelier(design, occ.component)
            try:
                dessiner(a, avertir)
            except Exception:
                etape = "pièce %s, après l'esquisse « %s »" % (nom, a.sk.name)
                raise
        app.activeViewport.fit()
        message = "Porte-stylo léger dessiné.\n\nModifier > Modifier les paramètres pour changer les lames ou la hauteur."
        if avertir:
            message += "\n\nArrondis non posés (sans gravité) :\n" + "\n".join(avertir)
        ui.messageBox(message)
    except Exception:
        if ui:
            ui.messageBox("Erreur pendant : " + etape + "\n\nEnvoie ce texte à Claude :\n" + traceback.format_exc())
