"""Fusion 360 : pose les glissières X, Y, Z sur la CNC importée depuis CNC_machine_complete.step.

Utilisation (une seule fois, après avoir ouvert le STEP dans Fusion) :
  Utilitaires > Compléments > Scripts et compléments (Shift+S) > onglet Scripts > « + » (créer)
  ou « Script existant » : choisir le dossier qui contient ce fichier, puis Exécuter.

Le script :
  1. passe le document en conception paramétrique (historique) si besoin ;
  2. fige chaque groupe (bâti, portique, chariot X, chariot Z) en groupe rigide ;
  3. fixe le bâti ;
  4. crée 3 liaisons « glissière telle que construite » avec les butées réelles
     (calculées par détection de collision dans machine_3d.py).
Ensuite : clic droit sur une liaison dans le navigateur > « Piloter la liaison » ou « Animer la liaison »,
ou simplement glisser le portique / le chariot à la souris.
"""
import adsk.core, adsk.fusion, traceback

# courses en mm, relatives à la position du STEP (générées par machine_3d.py)
COURSES = {"Y": {"min": -379.7, "max": 379.8}, "X": {"min": -278.7, "max": 278.8}, "Z": {"min": -75.9, "max": 75.9}, "course_mm": {"X": 557.5, "Y": 759.5, "Z": 151.8}, "position_exportee": {"g": 418.2, "c": -289.1, "h": -78.1}}


def _find(root, prefix):
    for occ in root.allOccurrences:
        if occ.component.name.startswith(prefix):
            return occ
    return None


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox("Ouvre d'abord CNC_machine_complete.step dans Fusion (Fichier > Ouvrir), puis relance le script.")
            return
        if design.designType != adsk.fusion.DesignTypes.ParametricDesignType:
            design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        names = ("1_bati", "2_portique", "3_chariot_X", "4_chariot_Z")
        occ = {n: _find(root, n) for n in names}
        missing = [n for n in names if occ[n] is None]
        if missing:
            ui.messageBox("Composants introuvables : " + ", ".join(missing) +
                          "\nLe STEP doit contenir les groupes 1_bati, 2_portique, 3_chariot_X, 4_chariot_Z.")
            return

        # 1. chaque groupe bouge d'un bloc
        for n in names:
            col = adsk.core.ObjectCollection.create()
            col.add(occ[n])
            rg = root.rigidGroups.add(col, True)
            try:
                rg.name = "rigide_" + n
            except Exception:
                pass
        # 2. bâti fixe
        occ["1_bati"].isGrounded = True

        # 3. glissières
        D = adsk.fusion.JointDirections

        def slider(moving, ref, direction, lim, name):
            geo = adsk.fusion.JointGeometry.createByPoint(root.originConstructionPoint)
            inp = root.asBuiltJoints.createInput(moving, ref, geo)
            inp.setAsSliderJointMotion(direction)
            j = root.asBuiltJoints.add(inp)
            j.name = name
            sl = adsk.fusion.SliderJointMotion.cast(j.jointMotion).slideLimits
            sl.isMinimumValueEnabled = True
            sl.minimumValue = lim["min"] / 10.0   # Fusion travaille en cm
            sl.isMaximumValueEnabled = True
            sl.maximumValue = lim["max"] / 10.0
            sl.isRestValueEnabled = True
            sl.restValue = 0.0
            return j

        slider(occ["2_portique"], occ["1_bati"], D.YAxisJointDirection, COURSES["Y"], "Axe_Y")
        slider(occ["3_chariot_X"], occ["2_portique"], D.XAxisJointDirection, COURSES["X"], "Axe_X")
        slider(occ["4_chariot_Z"], occ["3_chariot_X"], D.ZAxisJointDirection, COURSES["Z"], "Axe_Z")

        c = COURSES["course_mm"]
        ui.messageBox("Glissières créées : Axe_X ({} mm), Axe_Y ({} mm), Axe_Z ({} mm).\n"
                      "Clic droit sur une liaison > Piloter la liaison, ou glisse le portique à la souris.".format(c["X"], c["Y"], c["Z"]))
    except Exception:
        if ui:
            ui.messageBox("Erreur :\n{}".format(traceback.format_exc()))
