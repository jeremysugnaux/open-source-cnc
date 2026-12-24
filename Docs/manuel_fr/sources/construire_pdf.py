"""Construit le PDF français à partir de manuel_fr_1..3.md et de images/.

Usage : python construire_pdf.py <sortie.pdf>
Dépendances : pip install markdown playwright (avec Chromium ; la variable
d'environnement CHROMIUM peut donner le chemin d'un Chromium déjà installé).
Chaque « <!-- page N --> » donne exactement une page, au même numéro que dans
le manuel anglais ; le texte est réduit légèrement si la page déborde.
"""
import os, re, sys
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

ICI = Path(__file__).resolve().parent.parent
TOTAL = 76

CSS = """
@page { size: A4; margin: 0 }
* { box-sizing: border-box }
body { margin: 0; font-family: 'Liberation Sans', Arial, sans-serif; color: #000 }
.page { width: 210mm; height: 297mm; padding: 16mm 20mm 0; position: relative;
        break-after: page; overflow: hidden }
.zone { height: 257mm; overflow: hidden }
.contenu { font-size: 10.5pt; line-height: 1.38 }
.pied { position: absolute; left: 20mm; right: 20mm; bottom: 9mm; font-size: 8.5pt;
        display: flex; justify-content: space-between; border-top: .3mm solid #bbb; padding-top: 1.5mm }
h1 { font-size: 1.75em; margin: 0 0 .5em; line-height: 1.2 }
h2 { font-size: 1.42em; margin: .9em 0 .45em; line-height: 1.2 }
h3 { font-size: 1.16em; margin: .85em 0 .35em; line-height: 1.2 }
h4 { font-size: 1.02em; margin: .7em 0 .3em }
.contenu > :first-child { margin-top: 0 }
p { margin: .45em 0 }
ul, ol { margin: .4em 0 .5em; padding-left: 2.1em }
li { margin: .12em 0 }
li p { margin: 0 }
a { color: #1155cc }
figure { margin: .6em auto; text-align: center }
figure img { width: 100%; display: block; margin: 0 auto }
figcaption, .legende { text-align: center; font-size: .9em; margin: .35em 0 }
table { border-collapse: collapse; margin: .5em auto; width: 80%; font-size: .95em }
th { background: #c9daf8; padding: .38em .7em; text-align: left }
td { padding: .33em .7em; border-bottom: .2mm solid #ddd }
.comp th:last-child, .comp td:last-child { text-align: center; width: 24% }
.spec td:first-child { background: #e6e6e6 }
.grille { width: 100% }
.grille th, .grille td { border: .25mm solid #444 }
.encadre { border-left: 1.2mm solid #ff9900; background: #fff5e5; padding: .4em .8em; margin: .6em 0 }
.note { border-left-color: #3c78d8; background: #eef4fd; font-size: .93em }
.alerte { border: .4mm solid #000; margin: .8em 0 }
.alerte-titre { background: #ff9900; font-weight: bold; text-align: center; padding: .4em; border-bottom: .4mm solid #000 }
.alerte-corps { padding: .3em .8em }
.titre { font-size: 2em; font-weight: bold; text-align: center; line-height: 1.2 }
.soustitre { text-align: center; margin: .6em 0 }
.centre { text-align: center }
.toc a { color: #000; text-decoration: none; display: flex; font-size: 9.6pt; line-height: 1.52 }
.toc .pts { flex: 1; border-bottom: .25mm dotted #888; margin: 0 1.5mm 1.2mm }
.t1 { font-weight: bold } .t2 { padding-left: 6mm } .t3 { padding-left: 12mm } .t4 { padding-left: 18mm }
"""


def prepare(texte):
    """Ligne vide avant chaque liste, comme l'exige Python-Markdown."""
    sortie = []
    puce = re.compile(r"\s*(-|\d+\.) ")
    for ligne in texte.split("\n"):
        prec = sortie[-1] if sortie else ""
        if puce.match(ligne) and prec.strip() and not puce.match(prec):
            sortie.append("")
        if ligne.startswith(("> ", "#")) and prec.strip():
            sortie.append("")
        sortie.append(ligne)
        if ligne.startswith("#"):
            sortie.append("")
    return "\n".join(sortie)


def insecables(texte):
    """Espaces insécables : ponctuation française, cotes et unités."""
    texte = re.sub(r" ([:;!?»×])(?=[\s*<]|$)", "\u00a0\\1", texte, flags=re.M)
    texte = re.sub(r"([«×]) ", "\\1\u00a0", texte)
    return re.sub(r"(\d) (mm|kW|N·m|\d{3}\b)", "\\1\u00a0\\2", texte)


def rendu(texte):
    texte = insecables(texte)
    h = markdown.markdown(prepare(texte), extensions=["tables", "sane_lists"])

    def figure(m):
        alt, src, w = m.group(1), m.group(2), m.group(3)
        legende = f"<figcaption>{alt}</figcaption>" if alt else ""
        uri = (ICI / "images" / src).as_uri()
        return f'<figure style="width:{w}%"><img src="{uri}">{legende}</figure>'

    h = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" ?/?>\{w=(\d+)\}</p>', figure, h)
    h = re.sub(r"<table>(.*?)</table>\s*(?:<p>\{\.(\w+)\}</p>)?",
               lambda m: f'<table class="{m.group(2) or "comp"}">{m.group(1)}</table>', h, flags=re.S)
    h = re.sub(r"<tr>\s*<td>\{\.(\w+)\}</td>.*?</tr>", r"<!--classe \1-->", h, flags=re.S)
    h = re.sub(r'<table class="comp">((?:(?!</table>).)*?)<!--classe (\w+)-->', r'<table class="\2">\1', h, flags=re.S)
    h = re.sub(r"<blockquote>(.*?)</blockquote>",
               lambda m: f'<div class="encadre{" note" if "Note du traducteur" in m.group(1) else ""}">{m.group(1)}</div>',
               h, flags=re.S)
    return h


def main():
    source = "\n".join((ICI / f"manuel_fr_{i}.md").read_text("utf-8") for i in (1, 2, 3))
    morceaux = re.split(r"<!-- (page \d+|toc \d+ \d+) -->", source)
    pages, titres, toc = {}, [], None
    for cle, corps in zip(morceaux[1::2], morceaux[2::2]):
        nombres = [int(x) for x in re.findall(r"\d+", cle)]
        if cle.startswith("toc"):
            toc = nombres
            continue
        page = nombres[0]

        def ancre(m):
            ident = f"t{len(titres)}"
            titres.append((int(m.group(1)), re.sub("<.*?>", "", m.group(3)), page, ident))
            return f'<h{m.group(1)}{m.group(2)} id="{ident}">{m.group(3)}</h{m.group(1)}>'

        pages[page] = re.sub(r"<h([1-4])([^>]*)>(.*?)</h\1>", ancre, rendu(corps))

    debut, fin = toc
    par_page = -(-(len(titres) + 2) // (fin - debut + 1))
    lignes = [f'<a class="t{n}" href="#{i}"><span>{t}</span><span class="pts"></span><span>{p}</span></a>'
              for n, t, p, i in titres]
    for k in range(fin - debut + 1):
        tete = "<h1>TABLE DES MATIÈRES</h1>" if k == 0 else ""
        d = max(0, k * par_page - 2)
        pages[debut + k] = f'<div class="toc">{tete}{"".join(lignes[d:(k + 1) * par_page - 2])}</div>'
    assert sorted(pages) == list(range(1, TOTAL + 1)), "pages manquantes"

    corps = "".join(
        f'<section class="page"><div class="zone"><div class="contenu">{pages[n]}</div></div>'
        f'<div class="pied"><span>© 2026 Teys Cocset — Tous droits réservés · traduction française non officielle</span>'
        f"<span>{n}</span></div></section>" for n in sorted(pages))
    doc = (f'<!doctype html><html lang="fr"><meta charset="utf-8"><title>CNC 900x700 — Manuel de montage mécanique'
           f"</title><style>{CSS}</style><body>{corps}</body></html>")
    fichier = ICI / "manuel_fr.tmp.html"
    fichier.write_text(doc, "utf-8")
    try:
        with sync_playwright() as pw:
            nav = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
            onglet = nav.new_page()
            onglet.goto(fichier.as_uri(), wait_until="load")
            tailles = onglet.evaluate("""() => [...document.querySelectorAll('.page')].map((p, i) => {
                const z = p.querySelector('.zone'), c = p.querySelector('.contenu');
                let t = 10.5;
                while (c.scrollHeight > z.clientHeight && t > 7) { t -= .1; c.style.fontSize = t + 'pt'; }
                // dernier recours : réduire les figures
                let f = 1;
                while (c.scrollHeight > z.clientHeight && f > .5) {
                    f -= .02;
                    c.querySelectorAll('figure').forEach(x => { x.style.zoom = f; });
                }
                return [i + 1, +t.toFixed(1), +f.toFixed(2), c.scrollHeight <= z.clientHeight];
            })""")
            onglet.pdf(path=sys.argv[1], prefer_css_page_size=True, print_background=True,
                       outline=True, tagged=True)
            nav.close()
    finally:
        fichier.unlink()
    for n, taille, zoom, ok in tailles:
        if taille < 9.5 or zoom < 1 or not ok:
            print(f"page {n} : texte {taille} pt, figures x{zoom}{'' if ok else '  DÉBORDE'}")


main()
