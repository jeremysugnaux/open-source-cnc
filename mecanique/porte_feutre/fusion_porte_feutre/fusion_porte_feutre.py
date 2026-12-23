"""Fusion : dessine le porte-feutre à ressort (MP-014) avec esquisses, historique et paramètres.

Utilitaires > Compléments > Scripts et compléments (Maj+S) > « + » > Script existant :
choisir le dossier fusion_porte_feutre, puis Exécuter. Le script ouvre un nouveau document.
Ensuite : Modifier > Modifier les paramètres pour changer le feutre, le ressort, la hauteur...

Repère : Z en haut, axe du feutre = axe Z, z = 0 sous le corps, plaque MP-014 du côté +Y.
"""
import adsk.core, adsk.fusion, traceback

# (nom, expression, commentaire) : les 7 premiers sont les réglages, le reste en découle.
PARAMETRES = [
    ("feutre", "12 mm", "RÉGLAGE : diamètre du feutre (8 à 18)"),
    ("ressort_d", "4.5 mm", "RÉGLAGE : diamètre extérieur du ressort (3 à 8)"),
    ("ressort_libre", "25 mm", "RÉGLAGE : longueur du ressort au repos (18 à 40)"),
    ("precharge", "4 mm", "RÉGLAGE : précharge du ressort (1 à 6)"),
    ("course", "10 mm", "RÉGLAGE : course du feutre (4 à 15)"),
    ("descente", "92 mm", "RÉGLAGE : descente sous la plaque MP-014 (75 à 115)"),
    ("jeu", "0.2 mm", "RÉGLAGE : jeu de glissement par côté (0,1 à 0,4)"),
    ("r_alesage", "(feutre + 0.6 mm) / 2", "rayon du trou du feutre"),
    ("r_bas", "r_alesage / cos(30 deg) + 2 mm", "rayon du bas du coulisseau"),
    ("r_haut", "r_alesage + 6.2 mm", "rayon du haut du coulisseau"),
    ("poche_d", "ressort_d + 0.8 mm", "diamètre du logement du ressort"),
    ("r_ressort", "r_haut + 1.4 mm + poche_d / 2", "distance de l'axe au ressort"),
    ("r_col", "r_ressort + poche_d / 2 + 1.5 mm", "rayon de la collerette"),
    ("r_chambre", "r_col + jeu", "rayon de la chambre du ressort"),
    ("r_corps", "r_chambre + 3.2 mm", "rayon extérieur du boîtier"),
    ("x_vis", "r_chambre + 4 mm", "position des vis M3"),
    ("demi_large", "x_vis + 4.4 mm", "demi-largeur du boîtier"),
    ("dos", "11 mm", "épaisseur du dos"),
    ("axe", "r_chambre + 0.6 mm + dos", "distance de l'axe du feutre à la face de MP-014"),
    ("z_siege", "22 mm", "hauteur du siège conique"),
    ("z_cone", "z_siege - jeu", "début du cône du coulisseau"),
    ("z_bord", "z_cone + r_col - r_bas", "fin du cône du coulisseau"),
    ("z_fond", "z_bord + 1 mm", "fond du logement du ressort"),
    ("z_haut", "z_fond + ressort_libre - precharge - 3 mm", "haut du boîtier"),
    ("course_utile", "min(course; ressort_libre - precharge - 8 mm)", "course limitée par le ressort comprimé"),
    ("z_col", "z_haut - course_utile", "haut de la collerette"),
    ("chapeau_ep", "5.5 mm", "épaisseur du chapeau"),
    ("z_serrage", "z_haut + chapeau_ep + 5 mm", "hauteur de la vis M4"),
    ("z_total", "z_serrage + 6.5 mm", "hauteur du coulisseau"),
    ("z_rangee", "descente + 9 mm", "première rangée de vis M6"),
    ("demi_plaque", "57.5 mm", "demi-largeur de la plaque"),
    ("z_aile", "z_rangee - 10 mm", "bas de la plaque"),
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


def contour_boitier(a):
    """Rond du boîtier et ses deux colonnes de vis, en deux esquisses."""
    yield a.esquisse("xy", "Boîtier rond", cercles=[("0", "0", "2 * r_corps")])
    yield a.esquisse("xy", "Colonnes des vis M3", [rect("-x_vis", "x_vis", "-4.4 mm", "4.4 mm")],
                     [("-x_vis", "0", "8.8 mm"), ("x_vis", "0", "8.8 mm")])


def dessiner_corps(a, avertir):
    noms = ["Boîtier rond", "Colonnes des vis"]
    for i, _ in enumerate(contour_boitier(a)):
        a.extruder(noms[i], JOINT if i else NOUVEAU, "0", "z_haut")
    a.esquisse("xy", "Liaison au dos", [rect("-demi_large", "demi_large", "0", "axe - 3 mm")])
    a.extruder("Liaison au dos", JOINT, "0", "z_haut")

    coude = "z_aile - demi_plaque + demi_large"
    haut = "z_rangee + 45 mm"
    a.esquisse("xz", "Dos évasé à 45°", [[("-demi_large", "0"), ("demi_large", "0"), ("demi_large", coude),
               ("demi_plaque", "z_aile"), ("demi_plaque", haut), ("-demi_plaque", haut),
               ("-demi_plaque", "z_aile"), ("-demi_large", coude)]])
    a.extruder("Dos", JOINT, "axe - dos", "axe")
    for nom, coins, r in (("Arrondis du haut", [("demi_plaque", haut), ("-demi_plaque", haut)], "8 mm"),
                          ("Arrondis du bas", [("demi_plaque", "z_aile"), ("-demi_plaque", "z_aile"),
                                               ("demi_large", coude), ("-demi_large", coude)], "6 mm")):
        try:
            a.arrondir(nom, coins, r)
        except Exception as err:
            avertir.append("%s (%s)" % (nom, err))

    nervure = [("7 mm", "0"), ("axe - 3 mm", "0"), ("axe - 3 mm", "z_rangee + 12 mm"),
               ("axe - dos", "z_rangee + 4 mm"), ("7 mm", "z_rangee - 10 mm - axe + dos")]
    a.esquisse("yz", "Nervure droite", [nervure])
    a.extruder("Nervure droite", JOINT, "demi_large - 4.5 mm", "demi_large")
    a.esquisse("yz", "Nervure gauche", [nervure])
    a.extruder("Nervure gauche", JOINT, "-demi_large", "-demi_large + 4.5 mm")

    a.esquisse("xy", "Dégagement des bandes de MP-014", [rect("-37.5 mm", "37.5 mm", "axe - 1.2 mm", "axe + 2 mm")])
    a.extruder("Dégagement des bandes", COUPE, "-1 mm", "z_rangee + 50 mm")

    pointe = [("-15 mm", "z_rangee - 1 mm"), ("15 mm", "z_rangee - 1 mm"), ("15 mm", "z_rangee + 18 mm"),
              ("0", "z_rangee + 33 mm"), ("-15 mm", "z_rangee + 18 mm")]
    a.esquisse("xz", "Fenêtre", [pointe])
    a.extruder("Fenêtre", COUPE, "axe - dos - 1 mm", "axe + 1 mm")
    try:
        a.arrondir("Arrondis de la fenêtre", pointe, "3 mm")
    except Exception as err:
        avertir.append("Arrondis de la fenêtre (%s)" % err)

    a.esquisse("xz", "Chambre et siège conique", [[("0", "-1 mm"), ("r_bas + jeu + 1.6 mm", "-1 mm"), ("r_bas + jeu", "0.6 mm"),
               ("r_bas + jeu", "z_siege"), ("r_chambre", "z_siege + r_chambre - r_bas - jeu"),
               ("r_chambre", "z_haut + 1 mm"), ("0", "z_haut + 1 mm")]])
    a.tourner("Chambre et siège conique", COUPE)
    a.esquisse("xy", "Clavette", [rect("-2 mm", "2 mm", "r_chambre - 2.4 mm", "r_chambre + 2 mm")])
    a.extruder("Clavette", JOINT, "z_siege", "z_haut")

    a.esquisse("xz", "Trous M6", cercles=[(x, z, "6.6 mm") for x in ("-47.5 mm", "47.5 mm")
                                          for z in ("z_rangee", "z_rangee + 35 mm")])
    a.extruder("Trous M6", COUPE, "axe - dos - 1 mm", "axe + 1 mm")
    a.esquisse("xy", "Avant-trous M3", cercles=[("-x_vis", "0", "2.8 mm"), ("x_vis", "0", "2.8 mm")])
    a.extruder("Avant-trous M3", COUPE, "z_haut - 12 mm", "z_haut + 1 mm")


def dessiner_coulisseau(a, avertir):
    a.esquisse("xz", "Profil du coulisseau", [[("0", "0"), ("r_bas - 0.6 mm", "0"), ("r_bas", "0.6 mm"), ("r_bas", "z_cone"),
               ("r_col", "z_bord"), ("r_col", "z_col"), ("r_haut", "z_col"), ("r_haut", "z_total"), ("0", "z_total")]])
    a.tourner("Coulisseau", NOUVEAU)
    a.esquisse("xy", "Trou du feutre", cercles=[("0", "0", "2 * r_alesage")])
    a.extruder("Trou du feutre", COUPE, "-1 mm", "z_total + 1 mm")
    a.esquisse("xy", "V de calage", [[("0", "0"), ("r_alesage * sin(30 deg)", "r_alesage * cos(30 deg)"),
               ("0", "r_alesage / cos(30 deg)"), ("-r_alesage * sin(30 deg)", "r_alesage * cos(30 deg)")]])
    a.extruder("V de calage", COUPE, "-1 mm", "z_total + 1 mm")
    a.esquisse("xy", "Logements des ressorts", cercles=[("-r_ressort", "0", "poche_d"), ("r_ressort", "0", "poche_d")])
    a.extruder("Logements des ressorts", COUPE, "z_fond", "z_col")
    a.esquisse("xy", "Rainure de la clavette", [rect("-2.3 mm", "2.3 mm", "r_chambre - 2.8 mm", "r_chambre + 5 mm")])
    a.extruder("Rainure de la clavette", COUPE, "-1 mm", "z_haut + 1 mm")
    a.esquisse("xz", "Vis M4 de serrage", cercles=[("0", "z_serrage", "4.4 mm")])
    a.extruder("Vis M4 de serrage", COUPE, "-r_haut - 5 mm", "0")
    c, s = "7.3 mm / 2", "7.3 mm / 2 * tan(30 deg)"
    p = "7.3 mm / 2 / cos(30 deg)"
    a.esquisse("xz", "Écrou M4", [[("0", "z_serrage - " + p), (c, "z_serrage - " + s), (c, "z_serrage + " + s),
               ("0", "z_serrage + " + p), ("-" + c, "z_serrage + " + s), ("-" + c, "z_serrage - " + s)]])
    a.extruder("Logement de l'écrou M4", COUPE, "-r_alesage - 3.6 mm", "0")


def dessiner_chapeau(a, avertir):
    noms = ["Chapeau", "Oreilles des vis"]
    for i, _ in enumerate(contour_boitier(a)):
        a.extruder(noms[i], JOINT if i else NOUVEAU, "z_haut", "z_haut + chapeau_ep")
    a.esquisse("xy", "Coupe devant le dos", [rect("-100 mm", "100 mm", "axe - dos - 0.3 mm", "axe + 50 mm")])
    a.extruder("Coupe devant le dos", COUPE, "z_haut - 1 mm", "z_haut + chapeau_ep + 1 mm")
    a.esquisse("xy", "Guide du coulisseau", cercles=[("0", "0", "2 * (r_haut + jeu)")])
    a.extruder("Guide du coulisseau", COUPE, "z_haut - 1 mm", "z_haut + chapeau_ep + 1 mm")
    a.esquisse("xy", "Centrage des ressorts", cercles=[("-r_ressort", "0", "poche_d"), ("r_ressort", "0", "poche_d")])
    a.extruder("Centrage des ressorts", COUPE, "z_haut - 1 mm", "z_haut + 3 mm")
    a.esquisse("xy", "Trous M3", cercles=[("-x_vis", "0", "3.4 mm"), ("x_vis", "0", "3.4 mm")])
    a.extruder("Trous M3", COUPE, "z_haut - 1 mm", "z_haut + chapeau_ep + 1 mm")
    a.esquisse("xy", "Têtes des vis M3", cercles=[("-x_vis", "0", "6.2 mm"), ("x_vis", "0", "6.2 mm")])
    a.extruder("Têtes des vis M3", COUPE, "z_haut + chapeau_ep - 3 mm", "z_haut + chapeau_ep + 1 mm")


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

        avertir, occurrences = [], []
        for nom, dessiner in (("Corps", dessiner_corps), ("Coulisseau", dessiner_coulisseau), ("Chapeau", dessiner_chapeau)):
            etape = "pièce " + nom
            occ = design.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            occ.component.name = nom
            a = Atelier(design, occ.component)
            try:
                dessiner(a, avertir)
            except Exception:
                etape = "pièce %s, après l'esquisse « %s »" % (nom, a.sk.name)
                raise
            occ.isLightBulbOn = False  # cachée pour que la pièce suivante ne se joigne pas à elle
            occurrences.append(occ)
        for occ in occurrences:
            occ.isLightBulbOn = True
        app.activeViewport.fit()
        message = "Porte-feutre dessiné : 3 pièces.\n\nModifier > Modifier les paramètres pour changer le feutre, le ressort, la hauteur..."
        if avertir:
            message += "\n\nArrondis non posés (sans gravité) :\n" + "\n".join(avertir)
        ui.messageBox(message)
    except Exception:
        if ui:
            ui.messageBox("Erreur pendant : " + etape + "\n\nEnvoie ce texte à Claude :\n" + traceback.format_exc())
