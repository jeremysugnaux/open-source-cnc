"""Capot COUDE A 90 DEGRES des fiches moteur iCL57-23 : modele Fusion natif (parametres, esquisses, historique).
Fusion : Utilitaires > Scripts et complements > ajouter ce fichier > Executer. Cree un NOUVEAU document.
Repere : X = vers l'exterieur du moteur (0 = flanc du moteur, cote fiche), Y = le long de la fiche,
Z max (19,34) = au ras de l'arriere du moteur ; Z negatif = vers l'accouplement."""
import adsk.core as ac, adsk.fusion as af

PARAMS = [
    ('profondeur', 30, 'depassement du capot depuis le flanc du moteur, couvercle compris'),
    ('descente', 22, 'longueur du capot sous le niveau 0, vers l accouplement'),
    ('larg_int', 41.8, 'largeur interieure (bloc arriere du moteur 41,2)'),
    ('paroi', 2.4, 'epaisseur des parois'),
    ('haut', 19.34, 'niveau de l arriere du moteur'),
    ('jeu', 0.3, 'jeu avec le flanc du moteur'),
    ('bas_fiche', 2.4, 'bord de la plaque de fond, sous la fiche'),
    ('bras', 8.8, 'longueur des bras le long du moteur'),
    ('demi_oreille', 28.5, 'demi-largeur aux oreilles (moteur 28,6)'),
    ('vis_mot_entraxe', 51.74, 'entraxe des 2 vis arriere du moteur'),
    ('vis_mot_recul', 12.5, 'vis arriere du moteur : distance au flanc'),
    ('appui_h', 12.9, 'hauteur de l appui des vis du moteur'),
    ('oreille', 2.4, 'epaisseur des oreilles sous les vis du moteur'),
    ('cable_d', 6.8, 'diametre des cables'),
    ('cable_entraxe', 17, 'entraxe des 2 cables'),
    ('cable_x', 20, 'distance entre l axe des cables et le flanc du moteur'),
    ('passage_d', 8.2, 'largeur des passages de cable'),
    ('berceau_h', 3, 'haut des berceaux sous le niveau 0'),
    ('collier_z', 6, 'milieu des colliers sous le niveau 0'),
    ('collier_l', 4.4, 'largeur du passage de collier (collier 3,6 max)'),
    ('collier_e', 2.3, 'epaisseur du passage de collier'),
    ('vis_d', 3.4, 'trous de passage M3'),
    ('avant_trou', 2.6, 'avant-trous M3 dans le plastique'),
    ('plot_y', 18, 'plots : distance au milieu'),
    ('plot_z', 5.2, 'plots : distance au bout'),
    ('vis_ar_x', 3.3, 'vis arriere du couvercle : recul depuis le flanc'),
    ('vis_ar_y', 25.9, 'vis arriere du couvercle : distance au milieu'),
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
    MUR, UX, IP = '(haut - paroi)', '(profondeur - paroi)', '(jeu + paroi)'
    BAS = '-descente'

    # ------------------------------------------------------------------ COQUE
    c = composant('Coque coudee')
    e = Esq(c, 'XY', 'contour coque'); e.rect('-bras', UX, '-' + demi, demi)
    b = e.extr(c, BAS, 'descente + ' + MUR, NEW, 'bloc').bodies.item(0); b.name = 'Coque'
    e = Esq(c, 'XY', 'interieur'); e.rect(IP, UX + ' + 1 mm', '-larg_int / 2', 'larg_int / 2')
    e.extr(c, BAS + ' + paroi', 'descente + haut', CUT, 'creux', b)
    e = Esq(c, 'XY', 'place du moteur'); e.rect('-bras - 1 mm', 'jeu', '-larg_int / 2', 'larg_int / 2')
    e.extr(c, BAS, 'descente + haut', CUT, 'place du moteur', b)
    e = Esq(c, 'XY', 'fenetre de la fiche'); e.rect('jeu - 0.1 mm', IP + ' + 0.1 mm', '-larg_int / 2', 'larg_int / 2')
    e.extr(c, 'bas_fiche', 'haut', CUT, 'fenetre de la fiche', b)
    e = Esq(c, 'XY', 'colonnes')
    sym(lambda s: e.rect('-bras', '1.7 mm', s + '(larg_int / 2 + paroi - 1 mm)', s + 'demi_oreille'))
    e.extr(c, BAS, 'descente + ' + MUR, JOIN, 'colonnes', b)
    conge(c, b, lambda x, y: near(abs(y), 'demi_oreille'), '2 mm', 'arrondi des colonnes', 4)
    e = Esq(c, 'XY', 'oreilles')
    sym(lambda s: e.rect('-vis_mot_recul', '-bras + 1 mm', s + '(vis_mot_entraxe / 2 - 2.6 mm)', s + 'demi_oreille'))
    sym(lambda s: e.cercle('-vis_mot_recul', s + 'vis_mot_entraxe / 2', '5.26 mm'))
    e.extr(c, 'appui_h', 'oreille', JOIN, 'oreilles', b)
    e = Esq(c, 'XY', 'berceaux')
    sym(lambda s: e.rect(IP + ' - 0.1 mm', 'cable_x - 2 mm', s + '(cable_entraxe / 2 - 4.5 mm)', s + '(cable_entraxe / 2 + 4.5 mm)'))
    e.extr(c, BAS + ' + paroi - 0.1 mm', 'descente - paroi + 0.1 mm - berceau_h', JOIN, 'berceaux', b)
    e = Esq(c, 'XY', 'creux des cables')
    sym(lambda s: e.cercle('cable_x', s + 'cable_entraxe / 2', 'cable_d + 0.2 mm'))
    e.extr(c, BAS + ' + paroi', 'descente - paroi', CUT, 'creux des cables', b)
    e = Esq(c, 'XY', 'passages de collier')
    FC = 'cable_x - cable_d / 2 - 1.2 mm'
    sym(lambda s: e.rect(FC + ' - collier_e', FC, s + '(cable_entraxe / 2 - 5.5 mm)', s + '(cable_entraxe / 2 + 5.5 mm)'))
    e.extr(c, '-collier_z - collier_l / 2', 'collier_l', CUT, 'passages de collier', b)
    e = Esq(c, 'XY', 'plots')
    sym(lambda s: e.rect(IP + ' - 0.1 mm', UX, s + '(plot_y - 3.5 mm)', s + '(larg_int / 2 + 1 mm)'))
    e.extr(c, BAS + ' + 1 mm', 'plot_z + 2.4 mm', JOIN, 'plots', b)
    e = Esq(c, 'XY', 'sorties de cable')
    sym(lambda s: e.cercle('cable_x', s + 'cable_entraxe / 2', 'passage_d'))
    sym(lambda s: e.rect('cable_x', UX + ' + 1 mm', s + '(cable_entraxe / 2 - passage_d / 2)', s + '(cable_entraxe / 2 + passage_d / 2)'))
    e.extr(c, BAS, 'paroi', CUT, 'sorties de cable', b)
    e = Esq(c, 'XY', 'trous vis moteur')
    sym(lambda s: e.cercle('-vis_mot_recul', s + 'vis_mot_entraxe / 2', 'vis_d'))
    e.extr(c, None, 'haut', CUT, 'trous vis moteur', b)
    def tr_ar(e, d): sym(lambda s: e.cercle('-vis_ar_x', s + 'vis_ar_y', d))
    def tr_av(e, d): sym(lambda s: e.cercle(s + 'plot_y', BAS + ' + plot_z', d))
    e = Esq(c, 'XY', 'avant-trous arriere'); tr_ar(e, 'avant_trou')
    e.extr(c, MUR + ' - 11 mm', '11 mm', CUT, 'avant-trous arriere', b)
    e = Esq(c, 'YZ', 'avant-trous plots'); tr_av(e, 'avant_trou')
    e.extr(c, UX + ' - 11 mm', '11 mm', CUT, 'avant-trous plots', b)

    # ------------------------------------------------------------------ COUVERCLE en L
    k = composant('Couvercle en L')
    e = Esq(k, 'XY', 'plaque arriere'); e.rect('-bras', 'profondeur', '-' + demi, demi)
    q = e.extr(k, MUR, 'paroi', NEW, 'plaque arriere').bodies.item(0); q.name = 'Couvercle'
    e = Esq(k, 'XY', 'plaque de face'); e.rect(UX, 'profondeur', '-' + demi, demi)
    e.extr(k, BAS, 'descente + ' + MUR, JOIN, 'plaque de face', q)
    e = Esq(k, 'XY', 'pattes')
    sym(lambda s: e.rect('-bras', '1.7 mm', s + '(larg_int / 2 + paroi - 1 mm)', s + 'demi_oreille'))
    e.extr(k, MUR, 'paroi', JOIN, 'pattes', q)
    conge(k, q, lambda x, y: near(abs(y), 'demi_oreille'), '2 mm', 'arrondi des pattes', 4)
    e = Esq(k, 'XY', 'place du moteur'); e.rect('-bras - 1 mm', 'jeu', '-larg_int / 2', 'larg_int / 2')
    e.extr(k, MUR, 'paroi', CUT, 'place du moteur', q)
    e = Esq(k, 'XY', 'languettes des cables')
    sym(lambda s: e.rect('cable_x + passage_d / 2 + 0.1 mm', UX + ' + 0.1 mm', s + '(cable_entraxe / 2 - passage_d / 2 + 0.2 mm)', s + '(cable_entraxe / 2 + passage_d / 2 - 0.2 mm)'))
    e.extr(k, BAS + ' + 0.2 mm', 'paroi - 0.4 mm', JOIN, 'languettes des cables', q)
    e = Esq(k, 'XY', 'trous arriere'); tr_ar(e, 'vis_d')
    e.extr(k, MUR, 'paroi', CUT, 'trous arriere', q)
    e = Esq(k, 'YZ', 'trous de face'); tr_av(e, 'vis_d')
    e.extr(k, UX, 'paroi', CUT, 'trous de face', q)

    # ------------------------------------------------------------------ REPERES (fiche et cables, pour voir)
    r = composant('Fiche et cables (reperes)')
    e = Esq(r, 'XY', 'fiche'); e.rect('0.35 mm', '9.4 mm', '-18.2 mm', '18.2 mm')
    e.extr(r, '4 mm', '11.4 mm', NEW, 'fiche supposee').bodies.item(0).name = 'Fiche'
    e = Esq(r, 'XY', 'cables'); sym(lambda s: e.cercle('cable_x', s + 'cable_entraxe / 2', 'cable_d'))
    fx = e.extr(r, '-60 mm', '61 mm', NEW, 'cables')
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
