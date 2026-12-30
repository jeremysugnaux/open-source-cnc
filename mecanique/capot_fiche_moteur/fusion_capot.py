"""Capot des fiches moteur iCL57-23 : modele Fusion natif (parametres, esquisses, historique).
Fusion : Utilitaires > Scripts et complements > ajouter ce fichier > Executer. Cree un NOUVEAU document.
Repere : X = vers l'exterieur du moteur (0 = flanc du moteur, cote fiche), Y = le long de la fiche,
Z = 0 dessous du capot, Z max = au ras de l'arriere du moteur (cote couvercle)."""
import adsk.core as ac, adsk.fusion as af

PARAMS = [
    ('longueur', 50.2, 'depassement du capot depuis le flanc du moteur'),
    ('larg_int', 41.8, 'largeur interieure (bloc arriere du moteur 41,2)'),
    ('paroi', 2.4, 'epaisseur des parois'),
    ('fond', 2.4, 'epaisseur du fond'),
    ('haut', 19.34, 'hauteur totale, au ras de l arriere du moteur'),
    ('couv', 2.4, 'epaisseur du couvercle'),
    ('jeu', 0.3, 'jeu avec le flanc du moteur'),
    ('bras', 8.8, 'longueur des bras le long du moteur'),
    ('demi_oreille', 28.5, 'demi-largeur aux oreilles (moteur 28,6)'),
    ('vis_mot_entraxe', 51.74, 'entraxe des 2 vis arriere du moteur'),
    ('vis_mot_recul', 12.5, 'vis arriere du moteur : distance au flanc'),
    ('appui_h', 12.9, 'hauteur de l appui des vis du moteur'),
    ('oreille', 2.4, 'epaisseur des oreilles sous les vis du moteur'),
    ('cable_d', 6.8, 'diametre des cables'),
    ('cable_entraxe', 17, 'entraxe des 2 cables'),
    ('cable_h', 9.3, 'hauteur de l axe des cables'),
    ('passage_d', 8.2, 'largeur des passages de cable'),
    ('bride_x', 37.7, 'position des colliers'),
    ('bride_l', 7, 'longueur des berceaux'),
    ('collier_l', 4.4, 'largeur du passage de collier (collier 3,6 max)'),
    ('collier_h', 2.3, 'hauteur du passage de collier'),
    ('vis_d', 3.4, 'trous de passage M3'),
    ('avant_trou', 2.6, 'avant-trous M3 dans le plastique'),
    ('plot_recul', 5.4, 'plots du bout : distance au bout'),
    ('plot_y', 17.7, 'plots du bout : distance au milieu'),
    ('vis_av_x', 3.3, 'vis avant du couvercle : recul depuis le flanc'),
    ('vis_av_y', 25.9, 'vis avant du couvercle : distance au milieu'),
]


def run(_context):
    app = ac.Application.get()
    app.documents.add(ac.DocumentTypes.FusionDesignDocumentType)
    des = af.Design.cast(app.activeProduct)
    des.designType = af.DesignTypes.ParametricDesignType
    root = des.rootComponent
    um = des.unitsManager
    VI = ac.ValueInput.createByString
    P3 = ac.Point3D.create
    for n, v, c in PARAMS:
        des.userParameters.add(n, VI('%s mm' % v), 'mm', c)
    ev = lambda e: um.evaluateExpression(e, 'mm')
    H, V = af.DimensionOrientations.HorizontalDimensionOrientation, af.DimensionOrientations.VerticalDimensionOrientation
    NEW, JOIN, CUT = (af.FeatureOperations.NewBodyFeatureOperation, af.FeatureOperations.JoinFeatureOperation,
                      af.FeatureOperations.CutFeatureOperation)

    class Esq:
        """Esquisse cotee depuis l'origine. plan 'XY' : (x, y) ; plan 'YZ' : (y, z)."""
        def __init__(s, comp, plan, nom):
            s.plan, s.vus = plan, {}
            s.sk = comp.sketches.add(comp.xYConstructionPlane if plan == 'XY' else comp.yZConstructionPlane)
            s.sk.name = nom
            o, u = s.pt(0, 0), s.pt(1, 0)
            s.droit = abs(u.x - o.x) > .5                           # 1re coordonnee horizontale ?

        def pt(s, a, b):
            return s.sk.modelToSketchSpace(P3(a, b, 0) if s.plan == 'XY' else P3(0, a, b))

        def cote(s, p, e, premiere):
            v = ev(e)
            if abs(v) < 1e-6:
                return
            o = H if premiere == s.droit else V
            g = p.geometry
            try:
                d = s.sk.sketchDimensions.addDistanceDimension(s.sk.originPoint, p, o, P3(g.x / 2 + .3, g.y / 2 + .3, 0))
            except RuntimeError as err:             # deja fixe par une coincidence posee par Fusion
                if 'OVER_CONSTRAINTS' not in str(err):
                    raise
                r = s.vus.get((e, premiere))        # meme cote qu'un point deja place : aligner sur lui
                if r and not p.isFullyConstrained:
                    gc = s.sk.geometricConstraints
                    (gc.addVerticalPoints if o == H else gc.addHorizontalPoints)(r, p)
                return
            s.vus.setdefault((e, premiere), p)
            d.parameter.expression = e if v > 0 else '-(%s)' % e

        def rect(s, a0, a1, b0, b1):
            q = [s.pt(ev(a), ev(b)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
            L = s.sk.sketchCurves.sketchLines
            l1 = L.addByTwoPoints(q[0], q[1]); l2 = L.addByTwoPoints(l1.endSketchPoint, q[2])
            l3 = L.addByTwoPoints(l2.endSketchPoint, q[3]); l4 = L.addByTwoPoints(l3.endSketchPoint, l1.startSketchPoint)
            gc = s.sk.geometricConstraints
            for l in (l1, l2, l3, l4):
                a, b = l.startSketchPoint.geometry, l.endSketchPoint.geometry
                (gc.addHorizontal if abs(a.y - b.y) < abs(a.x - b.x) else gc.addVertical)(l)
            s.cote(l1.startSketchPoint, a0, True); s.cote(l1.startSketchPoint, b0, False)
            s.cote(l2.endSketchPoint, a1, True); s.cote(l2.endSketchPoint, b1, False)

        def cercle(s, a, b, d):
            c = s.sk.sketchCurves.sketchCircles.addByCenterRadius(s.pt(ev(a), ev(b)), ev(d) / 2)
            g = c.centerSketchPoint.geometry
            dd = s.sk.sketchDimensions.addDiameterDimension(c, P3(g.x + ev(d), g.y + ev(d), 0))
            dd.parameter.expression = d
            s.cote(c.centerSketchPoint, a, True); s.cote(c.centerSketchPoint, b, False)

        def extr(s, comp, debut, haut, op, nom, corps=None):
            col = ac.ObjectCollection.create()
            for i in range(s.sk.profiles.count):
                col.add(s.sk.profiles.item(i))
            i = comp.features.extrudeFeatures.createInput(col, op)
            if debut:
                i.startExtent = af.OffsetStartDefinition.create(VI(debut))
            i.setOneSideExtent(af.DistanceExtentDefinition.create(VI(haut)), af.ExtentDirections.PositiveExtentDirection)
            if corps:
                i.participantBodies = [corps]
            f = comp.features.extrudeFeatures.add(i)
            f.name = nom
            s.sk.isVisible = False
            return f

    def sym(f):
        """Applique f(signe) des deux cotes ; signe = '' ou '-'."""
        for s in ('', '-'):
            f(s)

    def aretes_vert(corps, test):
        col = ac.ObjectCollection.create()
        for e in corps.edges:
            a, b = e.startVertex, e.endVertex
            if a is None or b is None or not isinstance(e.geometry, ac.Line3D):
                continue
            a, b = a.geometry, b.geometry
            if abs(a.x - b.x) < 1e-5 and abs(a.y - b.y) < 1e-5 and abs(a.z - b.z) > .1 and test(a.x, a.y):
                col.add(e)
        return col

    def conge(comp, corps, test, r, nom, n):
        col = aretes_vert(corps, test)
        assert col.count == n, (nom, col.count)
        i = comp.features.filletFeatures.createInput()
        i.edgeSetInputs.addConstantRadiusEdgeSet(col, VI(r), True)
        comp.features.filletFeatures.add(i).name = nom

    def composant(nom):
        o = root.occurrences.addNewComponent(ac.Matrix3D.create())
        o.component.name = nom
        return o.component

    near = lambda a, e: abs(a - ev(e)) < 1e-4
    demi = '(larg_int / 2 + paroi)'
    MUR = 'haut - couv'

    # ------------------------------------------------------------------ COQUE
    c = composant('Coque')
    e = Esq(c, 'XY', 'contour coque'); e.rect('-bras', 'longueur', '-' + demi, demi)
    b = e.extr(c, None, MUR, NEW, 'bloc').bodies.item(0); b.name = 'Coque'
    conge(c, b, lambda x, y: near(x, 'longueur'), '5 mm', 'arrondi du bout', 2)
    e = Esq(c, 'XY', 'interieur'); e.rect('jeu', 'longueur - paroi', '-larg_int / 2', 'larg_int / 2')
    e.extr(c, 'fond', MUR + ' - fond', CUT, 'creux', b)
    conge(c, b, lambda x, y: near(x, 'longueur - paroi') and near(abs(y), 'larg_int / 2'), '2.6 mm', 'arrondi interieur', 2)
    e = Esq(c, 'XY', 'place du moteur'); e.rect('-bras - 1 mm', 'jeu', '-larg_int / 2', 'larg_int / 2')
    e.extr(c, None, MUR, CUT, 'place du moteur', b)
    e = Esq(c, 'XY', 'colonnes')
    sym(lambda s: e.rect('-bras', '1.7 mm', s + '(larg_int / 2 + paroi - 1 mm)', s + 'demi_oreille'))
    e.extr(c, None, MUR, JOIN, 'colonnes', b)
    conge(c, b, lambda x, y: near(abs(y), 'demi_oreille'), '2 mm', 'arrondi des colonnes', 4)
    e = Esq(c, 'XY', 'oreilles')
    sym(lambda s: e.rect('-vis_mot_recul', '-bras + 1 mm', s + '(vis_mot_entraxe / 2 - 2.6 mm)', s + 'demi_oreille'))
    sym(lambda s: e.cercle('-vis_mot_recul', s + 'vis_mot_entraxe / 2', '5.26 mm'))
    e.extr(c, 'appui_h', 'oreille', JOIN, 'oreilles', b)
    e = Esq(c, 'XY', 'plots du bout')
    sym(lambda s: e.rect('longueur - plot_recul - 3.2 mm', 'longueur - 1.9 mm', s + '(plot_y - 3.2 mm)', s + '(larg_int / 2 + 1 mm)'))
    e.extr(c, 'fond', MUR + ' - fond', JOIN, 'plots du bout', b)
    e = Esq(c, 'XY', 'berceaux')
    sym(lambda s: e.rect('bride_x - bride_l / 2', 'bride_x + bride_l / 2', s + '(cable_entraxe / 2 - 4.5 mm)', s + '(cable_entraxe / 2 + 4.5 mm)'))
    e.extr(c, 'fond', 'cable_h - 2 mm - fond', JOIN, 'berceaux', b)
    e = Esq(c, 'YZ', 'creux des cables')
    sym(lambda s: e.cercle(s + 'cable_entraxe / 2', 'cable_h', 'cable_d + 0.2 mm'))
    e.extr(c, 'bride_x - bride_l / 2 - 0.1 mm', 'bride_l + 0.2 mm', CUT, 'creux des cables', b)
    e = Esq(c, 'XY', 'passages de collier')
    sym(lambda s: e.rect('bride_x - collier_l / 2', 'bride_x + collier_l / 2', s + '(cable_entraxe / 2 - 5 mm)', s + '(cable_entraxe / 2 + 5 mm)'))
    e.extr(c, 'fond', 'collier_h', CUT, 'passages de collier', b)
    e = Esq(c, 'YZ', 'sorties de cable')
    sym(lambda s: e.cercle(s + 'cable_entraxe / 2', 'cable_h', 'passage_d'))
    sym(lambda s: e.rect(s + '(cable_entraxe / 2 - passage_d / 2)', s + '(cable_entraxe / 2 + passage_d / 2)', 'cable_h', 'haut'))
    e.extr(c, 'longueur - paroi - 0.01 mm', 'paroi + 1 mm', CUT, 'sorties de cable', b)
    e = Esq(c, 'XY', 'trous vis moteur')
    sym(lambda s: e.cercle('-vis_mot_recul', s + 'vis_mot_entraxe / 2', 'vis_d'))
    e.extr(c, None, 'haut', CUT, 'trous vis moteur', b)

    def trous(e, d):
        sym(lambda s: e.cercle('-vis_av_x', s + 'vis_av_y', d))
        sym(lambda s: e.cercle('longueur - plot_recul', s + 'plot_y', d))
    e = Esq(c, 'XY', 'avant-trous M3'); trous(e, 'avant_trou')
    e.extr(c, MUR + ' - 11 mm', '11 mm', CUT, 'avant-trous M3', b)

    # ------------------------------------------------------------------ COUVERCLE
    k = composant('Couvercle')
    e = Esq(k, 'XY', 'contour couvercle'); e.rect('-bras', 'longueur', '-' + demi, demi)
    q = e.extr(k, MUR, 'couv', NEW, 'plaque').bodies.item(0); q.name = 'Couvercle'
    conge(k, q, lambda x, y: near(x, 'longueur'), '5 mm', 'arrondi du bout', 2)
    e = Esq(k, 'XY', 'pattes')
    sym(lambda s: e.rect('-bras', '1.7 mm', s + '(larg_int / 2 + paroi - 1 mm)', s + 'demi_oreille'))
    e.extr(k, MUR, 'couv', JOIN, 'pattes', q)
    conge(k, q, lambda x, y: near(abs(y), 'demi_oreille'), '2 mm', 'arrondi des pattes', 4)
    e = Esq(k, 'XY', 'place du moteur'); e.rect('-bras - 1 mm', 'jeu', '-larg_int / 2', 'larg_int / 2')
    e.extr(k, MUR, 'couv', CUT, 'place du moteur', q)
    col = ac.ObjectCollection.create()
    for f in q.faces:
        if isinstance(f.geometry, ac.Plane) and abs(f.pointOnFace.z - ev('haut')) < 1e-5:
            for ed in f.edges:
                col.add(ed)
    i = k.features.chamferFeatures.createInput2()
    i.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col, VI('0.6 mm'), False)
    k.features.chamferFeatures.add(i).name = 'chanfrein'
    e = Esq(k, 'XY', 'languettes des cables')
    sym(lambda s: e.rect('longueur - paroi + 0.2 mm', 'longueur - 0.2 mm', s + '(cable_entraxe / 2 - passage_d / 2 + 0.2 mm)', s + '(cable_entraxe / 2 + passage_d / 2 - 0.2 mm)'))
    e.extr(k, 'cable_h + passage_d / 2 + 0.1 mm', MUR + ' - cable_h - passage_d / 2 - 0.1 mm', JOIN, 'languettes des cables', q)
    e = Esq(k, 'XY', 'trous M3'); trous(e, 'vis_d')
    e.extr(k, MUR, 'couv', CUT, 'trous M3', q)

    # ------------------------------------------------------------------ REPERES (fiche et cables, pour voir)
    r = composant('Fiche et cables (reperes)')
    e = Esq(r, 'XY', 'fiche'); e.rect('0.35 mm', '9.4 mm', '-18.2 mm', '18.2 mm')
    e.extr(r, '4 mm', '11.4 mm', NEW, 'fiche supposee').bodies.item(0).name = 'Fiche'
    e = Esq(r, 'YZ', 'cables'); sym(lambda s: e.cercle(s + 'cable_entraxe / 2', 'cable_h', 'cable_d'))
    fx = e.extr(r, '30 mm', '60 mm', NEW, 'cables')
    for n in range(fx.bodies.count):
        fx.bodies.item(n).name = 'Cable %d' % (n + 1)

    sains = [t.name for t in (des.timeline.item(n) for n in range(des.timeline.count))
             if t.healthState != af.FeatureHealthStates.HealthyFeatureHealthState]
    for bb in (b, q):
        x = bb.boundingBox
        print(bb.name, 'solide', bb.isSolid, 'vol cm3 %.3f' % bb.volume, [round(z * 10, 2) for z in
              (x.minPoint.x, x.maxPoint.x, x.minPoint.y, x.maxPoint.y, x.minPoint.z, x.maxPoint.z)])
    print('corps coque', c.bRepBodies.count, 'couvercle', k.bRepBodies.count, 'etapes', des.timeline.count, 'en erreur', sains)
    libres = [s.name for cc in (c, k, r) for s in cc.sketches if not s.isFullyConstrained]
    print('esquisses non contraintes', libres)
    app.activeViewport.fit()
