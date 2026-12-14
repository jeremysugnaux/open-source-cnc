"""Petite bibliothèque pour écrire un projet QElectroTech (.qet, format 0.90).

Les éléments standard sont copiés depuis la collection officielle installée
(/usr/share/qelectrotech/elements) et embarqués dans le projet, pour que le
fichier s'ouvre même si la collection de l'utilisateur est différente.
"""
import os, uuid as _uuid, xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, quoteattr

COLL = os.environ.get("QET_COLL", "/usr/share/qelectrotech/elements")
ORI = {"n": 0, "e": 1, "s": 2, "w": 3}
FONT = "Sans Serif,9,-1,5,50,0,0,0,0,0"
STYLE = "line-style:normal;line-weight:normal;filling:none;color:black"


def U():
    return "{%s}" % _uuid.uuid4()


class Def:
    """Définition d'élément (standard ou dessinée ici)."""

    def __init__(self, path, xml_text):
        self.path = path            # chemin dans la collection embarquée
        self.xml = xml_text
        r = ET.fromstring(xml_text)
        self.link_type = r.get("link_type", "simple")
        self.terms = []             # (x, y, orientation int, name)
        for t in r.iter("terminal"):
            self.terms.append((float(t.get("x")), float(t.get("y")),
                               ORI.get(t.get("orientation"), 0), t.get("name") or "", t.get("uuid")))
        self.label_dt = None        # texte dynamique « label » déjà prévu ?
        for d in r.iter("dynamic_text"):
            if d.findtext("info_name") == "label":
                self.label_dt = (d.get("uuid"), d.get("x"), d.get("y"))


_defs = {}


def std(rel):
    """Élément de la collection standard, rel = chemin sous elements/."""
    if rel not in _defs:
        with open(os.path.join(COLL, rel), encoding="utf-8") as f:
            _defs[rel] = Def(rel, f.read())
    return _defs[rel]


def custom(name, fr, w_box, h_box, terms, body="", link_type="simple"):
    """Élément simple : rectangle (centré sur 0,0) + bornes nommées.
    terms = [(x, y, 'n|s|e|w', nom, afficher_nom)]"""
    rel = "cnc_armoire/" + name + ".elmt"
    x0, y0 = -w_box / 2, -h_box / 2
    parts = ['<rect x="%g" y="%g" width="%g" height="%g" antialias="false" style="%s"/>'
             % (x0, y0, w_box, h_box, STYLE)]
    for (x, y, o, n, show) in terms:
        # petit trait entre le bord et la borne
        if o == "n": x1, y1 = x, y0
        elif o == "s": x1, y1 = x, y0 + h_box
        elif o == "w": x1, y1 = x0, y
        else: x1, y1 = x0 + w_box, y
        if (x1, y1) != (x, y):
            parts.append('<line x1="%g" y1="%g" x2="%g" y2="%g" end1="none" end2="none" length1="1.5" length2="1.5" antialias="false" style="%s"/>' % (x, y, x1, y1, STYLE))
        if show:
            if o == "n": tx, ty, rot = x - 3, y0 + 4, 90
            elif o == "s": tx, ty, rot = x + 3, y0 + h_box - 4, 270
            elif o == "w": tx, ty, rot = x0 + 3, y + 3, 0
            else: tx, ty, rot = x0 + w_box - 3 - 4.6 * len(n), y + 3, 0
            parts.append('<text x="%g" y="%g" rotation="%d" text=%s font="Sans Serif,6,-1,5,50,0,0,0,0,0" color="#000000"/>'
                         % (tx, ty, rot, quoteattr(n)))
    parts.append(body)
    for (x, y, o, n, show) in terms:
        parts.append('<terminal x="%g" y="%g" orientation="%s" name=%s type="Generic" uuid="%s"/>' % (x, y, o, quoteattr(n), U()))
    mx = max([abs(x0)] + [abs(t[0]) for t in terms]) + 10
    my = max([abs(y0)] + [abs(t[1]) for t in terms]) + 10
    xml = ('<definition type="element" link_type="%s" width="%d" height="%d" hotspot_x="%d" hotspot_y="%d" version="0.90">'
           '<uuid uuid="%s"/><names><name lang="fr">%s</name><name lang="en">%s</name></names><elementInformations/>'
           '<informations>Dessiné pour le projet CNC (formes simples)</informations><description>%s</description></definition>'
           % (link_type, 2 * mx, 2 * my, mx, my, U(), escape(fr), escape(fr), "".join(parts)))
    d = Def(rel, xml)
    _defs[rel] = d
    return d


def T(x, y, s, size=9, bold=False):
    """Texte libre (pour les dessins d'éléments)."""
    return '<text x="%g" y="%g" rotation="0" text=%s font="Sans Serif,%d,-1,5,%d,0,0,0,0,0" color="#000000"/>' % (
        x, y, quoteattr(s), size, 75 if bold else 50)


class Elem:
    def __init__(self, d, x, y, label, orient, texts, info):
        self.d, self.x, self.y, self.label, self.orient = d, x, y, label, orient
        self.uuid = U()
        self.tid = []
        self.texts = texts
        self.info = info or {}
        self.links = []

    def t(self, k):
        """Borne par index ou par nom."""
        if isinstance(k, int):
            return (self, k)
        for i, tt in enumerate(self.d.terms):
            if tt[3] == k:
                return (self, i)
        raise KeyError((self.label, k))


class Diagram:
    def __init__(self, proj, title, cols=20, rows=9):
        self.p, self.title, self.cols, self.rows = proj, title, cols, rows
        self.elems, self.conds, self.texts = [], [], []

    def add(self, d, x, y, label="", orient=0, texts=(), info=None, lpos=None):
        e = Elem(d, x, y, label, orient, list(texts), info)
        e.lpos = lpos
        for _ in d.terms:
            e.tid.append(self.p.next_tid())
        self.elems.append(e)
        return e

    def wire(self, t1, t2, num="", color="#000000", section="", dash=False):
        self.conds.append((t1, t2, num, color, section, dash))

    def text(self, x, y, s, size=9, bold=False, color="#000000"):
        self.texts.append((x, y, s, size, bold, color))

    def xml(self, order, info):
        o = []
        a = dict(title=self.title, order=str(order), folio="%id/%total", cols=str(self.cols), colsize="60",
                 rows=str(self.rows), rowsize="80", displaycols="true", displayrows="true", height=str(self.rows * 80),
                 version="0.90", displayAt="bottom", freezeNewElement="false", freezeNewConductor="false",
                 titleblocktemplate="default", titleblocktemplateCollection="QET", auto_page_num="")
        a.update(info)
        o.append("<diagram %s>" % " ".join("%s=%s" % (k, quoteattr(v)) for k, v in a.items()))
        o.append('<defaultconductor type="multi" num="" displaytext="1" numsize="7" condsize="1" text_color="#000000" '
                 'vertical-alignment="AlignRight" horizontal-alignment="AlignBottom" onetextperfolio="0" vertirotatetext="270" '
                 'horizrotatetext="0" formula="" function="" tension_protocol="" conductor_color="" conductor_section="" cable="" bus="" bicolor="false" color2="#000000" dash-size="2"/>')
        o.append("<elements>")
        for e in self.elems:
            o.append('<element x="%g" y="%g" orientation="%d" type="embed://import/%s" uuid="%s" prefix="" freezeLabel="false" z="10">'
                     % (e.x, e.y, e.orient, escape(e.d.path), e.uuid))
            o.append("<terminals>")
            for (tx, ty, to, tn, tu), tid in zip(e.d.terms, e.tid):
                dx, dy = {0: (0, 4), 1: (-4, 0), 2: (0, -4), 3: (4, 0)}[to]
                o.append('<terminal x="%g" y="%g" orientation="%d" id="%d"/>' % (tx + dx, ty + dy, to, tid))
            o.append("</terminals><inputs/>")
            if e.links:
                o.append("<links_uuids>" + "".join('<link_uuid uuid="%s"/>' % u for u in e.links) + "</links_uuids>")
            o.append("<elementInformations>")
            o.append('<elementInformation name="label" show="1">%s</elementInformation>' % escape(e.label))
            for k, v in e.info.items():
                o.append('<elementInformation name="%s" show="1">%s</elementInformation>' % (k, escape(v)))
            o.append("</elementInformations><dynamic_texts>")
            if e.label or e.d.label_dt:
                if e.d.label_dt and e.lpos is None:
                    du, dx, dy = e.d.label_dt
                else:
                    du = U()
                    dx, dy = e.lpos if e.lpos else (-45, -20)
                o.append('<dynamic_elmt_text x="%s" y="%s" rotation="0" uuid="%s" font="Sans Serif,9,-1,5,75,0,0,0,0,0" text_from="ElementInfo" '
                         'Halignment="%s" Valignment="%s" frame="false" text_width="-1" keep_visual_rotation="true"><text>%s</text><info_name>label</info_name></dynamic_elmt_text>'
                         % (dx, dy, du, getattr(e, "lalign", "AlignLeft"), getattr(e, "lvalign", "AlignTop"), escape(e.label)))
            for (tx, ty, s) in e.texts:
                o.append('<dynamic_elmt_text x="%g" y="%g" rotation="0" uuid="%s" font="Sans Serif,7,-1,5,50,0,0,0,0,0" text_from="UserText" '
                         'Halignment="AlignLeft" Valignment="AlignTop" frame="false" text_width="-1" keep_visual_rotation="true"><text>%s</text></dynamic_elmt_text>'
                         % (tx, ty, U(), escape(s)))
            o.append("</dynamic_texts><texts_groups/></element>")
        o.append("</elements><conductors>")
        for (t1, t2, num, color, section, dash) in self.conds:
            (e1, i1), (e2, i2) = t1, t2
            o.append('<conductor terminal1="%d" terminal2="%d" type="multi" num=%s formula="" displaytext="%d" numsize="7" condsize="1" '
                     'color=%s %stext_color="#000000" vertical-alignment="AlignRight" horizontal-alignment="AlignBottom" onetextperfolio="0" '
                     'vertirotatetext="270" horizrotatetext="0" function="" tension_protocol="" conductor_color="" conductor_section=%s cable="" bus="" '
                     'bicolor="false" color2="#000000" dash-size="2" freezeLabel="false" x="0" y="0"><sequentialNumbers/></conductor>'
                     % (e1.tid[i1], e2.tid[i2], quoteattr(num), 1 if num else 0, quoteattr(color),
                        'style="line-style: dashed;" ' if dash else "", quoteattr(section)))
        o.append("</conductors><shapes/><inputs>")
        for (x, y, s, size, bold, color) in self.texts:
            o.append('<input x="%g" y="%g" rotation="0" text=%s font="Sans Serif,%d,-1,5,%d,0,0,0,0,0" color="%s"/>'
                     % (x, y, quoteattr(s), size, 75 if bold else 50, color))
        o.append("</inputs></diagram>")
        return "\n".join(o)


class Project:
    def __init__(self, title):
        self.title = title
        self.diagrams = []
        self._tid = 0

    def next_tid(self):
        self._tid += 1
        return self._tid

    def folio(self, title, **kw):
        d = Diagram(self, title, **kw)
        self.diagrams.append(d)
        return d

    def collection_xml(self):
        tree = {}
        for rel, d in _defs.items():
            parts = rel.split("/")
            node = tree
            for p in parts[:-1]:
                node = node.setdefault(p, {})
            node[parts[-1]] = d
        def names(n):
            return '<names><name lang="fr">%s</name><name lang="en">%s</name></names>' % (escape(n), escape(n))
        def rec(node):
            out = []
            for k in sorted(node):
                v = node[k]
                if isinstance(v, dict):
                    out.append('<category name=%s>%s%s</category>' % (quoteattr(k), names(k), rec(v)))
                else:
                    out.append('<element name=%s>%s</element>' % (quoteattr(k), v.xml))
            return "".join(out)
        return '<collection><category name="import">%s%s</category></collection>' % (
            names("Éléments importés"), rec(tree))

    def write(self, path, info):
        o = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<project title=%s version="0.90">' % quoteattr(self.title),
             '<properties/>',
             '<newdiagrams><border cols="20" colsize="60" rows="9" rowsize="80" displaycols="true" displayrows="true"/>'
             '<inset displayAt="bottom" folio="%id/%total" titleblocktemplate="default" titleblocktemplateCollection="QET" '
             + " ".join("%s=%s" % (k, quoteattr(v)) for k, v in info.items()) +
             '/><conductors type="multi" num="" displaytext="1" numsize="7" condsize="1" formula=""/>'
             '<report label="%f-%l%c"/><xrefs/><conductors_autonums/><folio_autonums/><element_autonums/></newdiagrams>']
        for i, d in enumerate(self.diagrams, 1):
            o.append(d.xml(i, info))
        o.append(self.collection_xml())
        o.append("</project>")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(o))
