"""Génère achats/frais_CNC_reels.xlsx : frais réels de la CNC, état au 23 déc. 2026.

Usage : python achats/sources/frais_reels.py [sortie.xlsx] [prive.json]
Le dépôt ne contient pas les numéros de commande. prive.json les ajoute au fichier personnel :
{"numeros": {"JLCMC": "..."}, "hors": [["quoi", "état", "pourquoi"]]}
Recalculer ensuite dans Excel ou LibreOffice : openpyxl n'écrit pas les valeurs des formules.
"""
import json
import sys
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

SORTIE = sys.argv[1] if len(sys.argv) > 1 else str(
    Path(__file__).resolve().parents[1] / "frais_CNC_reels.xlsx")

CHF = '#,##0.00;[Red]-#,##0.00;"-"'
FIN = Side(style="thin", color="BFC5CC")
ENTETE = PatternFill("solid", fgColor="1F3A4D")
TOTAL = PatternFill("solid", fgColor="E4EBF0")
SAISIE = PatternFill("solid", fgColor="FFFF99")

P, D = "Payé", "À payer"
# clé, date, fournisseur, n° commande, contenu, montant, devise, statut, échéance, certitude, source
COMMANDES = [
    ("JLCMC", date(2026, 12, 5), "JLCMC", "", "Pièces mécaniques, 56 lignes", 994.43, "USD", P, None,
     "Noté", "Montant noté à la commande dans le projet. Aucun e-mail de paiement trouvé. Livré le 14 déc."),
    ("JLCCNC", date(2026, 12, 5), "JLCCNC", "", "Plaques alu usinées, 18 références", 755.25, "USD", P, None,
     "Noté", "Montant noté à la commande dans le projet. Aucun e-mail de paiement trouvé. Livré le 21 déc."),
    ("UPS-1", date(2026, 12, 14), "UPS", "Colis JLCMC", "TVA et dédouanement des pièces JLCMC", 127.60, "CHF", P, None,
     "Déduit", "E-mails UPS du 14 déc. : 88.75 + 38.85. Pas de reçu, mais les colis ont été livrés le jour même."),
    ("UPS-2", date(2026, 12, 21), "UPS", "Colis JLCCNC", "TVA et dédouanement des plaques", 83.00, "CHF", P, None,
     "Confirmé", "Reçu de paiement UPS par e-mail, 21 déc."),
    ("ALI", date(2026, 12, 6), "AliExpress", "9 commandes", "Borniers, pinces, chaîne, presse-étoupes", 120.63, "CHF", P, None,
     "Confirmé", "Captures d'écran des commandes données par jéjé le 13 déc. Aucun e-mail."),
    ("CONRAD-1", date(2026, 12, 13), "Conrad", "", "Armoire : alimentations, boutons, fils, ventilation", 588.05, "CHF", P, None,
     "Confirmé", "4 factures PDF par e-mail (543.45 + 21.45 + 13.20 + 9.95), payées par carte."),
    ("PIBOT", date(2026, 12, 16), "PiBot", "", "Contrôleur, carte relais, câbles, boîtier", 120.94, "USD", P, None,
     "Confirmé", "E-mail de commande, payé par PayPal. Expédié le 17 déc."),
    ("GALAXUS-1", date(2026, 12, 13), "Galaxus", "", "Disjoncteur ABB", 35.93, "CHF", D, date(2027, 1, 4),
     "Confirmé", "Facture par e-mail. Aucun paiement trouvé."),
    ("GALAXUS-2", date(2026, 12, 13), "Galaxus", "", "Coffret, goulottes, frein-filet, trépied", 219.80, "CHF", D, date(2027, 1, 6),
     "Confirmé", "Facture par e-mail. Aucun paiement trouvé."),
    ("CONRAD-2", date(2026, 12, 23), "Conrad", "", "Câbles machine, boutons et boîte du pupitre", 275.75, "CHF", D, None,
     "Confirmé", "E-mail de commande, paiement sur facture. L'échéance sera sur la facture."),
]

M, A, C, O, T, R = ("Mécanique", "Armoire et électronique", "Câbles et fils", "Outillage",
                    "Port, TVA et douane", "Rabais et arrondis")
# clé commande, réf., article, quantité, total de la ligne (devise de la commande), catégorie, remarque
ARTICLES = [
    ("JLCMC", "", "Pièces mécaniques : profilés, rails, vis à billes, moteurs, visserie (56 lignes)", 1, 626.26, M, "Détail des pièces : jlcmc_bom_panier.csv"),
    ("JLCMC", "", "Port UPS Express Saver", 1, 428.17, T, ""),
    ("JLCMC", "", "Bon de réduction", 1, -60.00, R, ""),
    ("JLCCNC", "", "Plaques alu usinées (18 références)", 1, 659.60, M, ""),
    ("JLCCNC", "", "Port UPS", 1, 95.65, T, ""),
    ("UPS-1", "", "TVA et dédouanement, 1er envoi JLCMC", 1, 88.75, T, "5 e-mails, un seul paiement commun"),
    ("UPS-1", "", "TVA et dédouanement, 2e envoi JLCMC", 1, 38.85, T, ""),
    ("UPS-2", "", "TVA et dédouanement, plaques JLCCNC", 1, 83.00, T, ""),
    ("ALI", "…909116", "Interrupteurs à bascule + capuchons", 1, 7.72, A, "Pas prévu dans la liste d'achat"),
    ("ALI", "…909146", "Câbles d'antenne IPEX vers SMA", 2, 8.86, C, ""),
    ("ALI", "…845976", "Presse-étoupes laiton M20", 6, 15.36, A, "En réserve : le modèle CEM vient de Conrad"),
    ("ALI", "…845996", "Borniers gris et PE, couvercles, ponts", 1, 21.75, A, ""),
    ("ALI", "…846116", "Pince à dénuder automatique", 1, 11.63, O, "Pas prévu dans la liste d'achat"),
    ("ALI", "…845956", "Chaîne porte-câbles Cloudray 18 × 37 (port d'environ 13 inclus)", 1, 21.63, M, ""),
    ("ALI", "…846076", "Pince à sertir + embouts", 1, 21.66, O, ""),
    ("ALI", "…846096", "Butées d'arrêt E/UK", 1, 3.28, A, ""),
    ("ALI", "…846046", "Borniers bleus + repères ZB5", 1, 8.74, A, ""),
    ("CONRAD-1", "3431216", "Alimentation 36 V Mean Well XDR-480E-36", 1, 113.95, A, ""),
    ("CONRAD-1", "1894079", "Alimentation 24 V Mean Well HDR-60-24", 1, 20.95, A, ""),
    ("CONRAD-1", "2113497", "Convertisseur 5 V Mean Well DDR-15G-5", 1, 25.95, A, ""),
    ("CONRAD-1", "449790", "Bouton Marche Schneider XB5AA31", 1, 11.95, A, ""),
    ("CONRAD-1", "449877", "Bouton Arrêt Schneider XB5AA42", 1, 10.95, A, ""),
    ("CONRAD-1", "449932", "Sélecteur broche Schneider XB5AD21", 1, 18.95, A, ""),
    ("CONRAD-1", "441137", "Bloc de contact Schneider ZBE101", 1, 5.25, A, ""),
    ("CONRAD-1", "701404", "Arrêt d'urgence Pizzato", 1, 26.95, A, ""),
    ("CONRAD-1", "708606", "Bloc de contact Pizzato", 1, 4.85, A, ""),
    ("CONRAD-1", "1217470", "Contacteur Finder 22.32", 1, 24.95, A, ""),
    ("CONRAD-1", "504729", "Contact auxiliaire Finder 022.33", 1, 19.95, A, ""),
    ("CONRAD-1", "3758672", "Interrupteur principal", 1, 9.05, A, ""),
    ("CONRAD-1", "2267197", "Ventilateur Elmeko LV 80", 1, 41.95, A, ""),
    ("CONRAD-1", "2267215", "Grille Elmeko GV 80", 1, 16.95, A, ""),
    ("CONRAD-1", "3594056", "Thermostat d'armoire", 1, 5.70, A, ""),
    ("CONRAD-1", "3383894", "Rail DIN acier Delock 66194, 1 m", 2, 13.20, A, "Nom retrouvé sur le site : la facture dit seulement « 66194 »"),
    ("CONRAD-1", "1380372", "Support rail DIN pour Raspberry Pi", 1, 4.60, A, ""),
    ("CONRAD-1", "2522096", "Embase secteur C14", 2, 3.50, A, ""),
    ("CONRAD-1", "2574083", "Cordon secteur", 1, 9.95, C, ""),
    ("CONRAD-1", "1593300", "Presse-étoupes M16", 15, 8.70, A, ""),
    ("CONRAD-1", "1461325", "Presse-étoupe CEM M20", 1, 6.70, A, ""),
    ("CONRAD-1", "2135350", "Bornes de terre (PE)", 6, 5.70, A, ""),
    ("CONRAD-1", "604463", "Tresse de masse 10 mm², cosses M6", 1, 4.85, A, ""),
    ("CONRAD-1", "600775", "Câble ÖLFLEX FD 810 2 × 1 (m)", 15, 21.45, C, ""),
    ("CONRAD-1", "609489", "Câble de broche blindé 4G1 (m)", 5, 21.50, C, "Trop court pour la broche : 8 m de plus commandés le 23 déc."),
    ("CONRAD-1", "1548742", "Fil 0,75 mm² rouge, 10 m", 1, 9.70, C, ""),
    ("CONRAD-1", "1548822", "Fil 0,75 mm² noir, 10 m", 1, 8.40, C, ""),
    ("CONRAD-1", "1524999", "Fil 1,5 mm² brun (m)", 10, 8.30, C, ""),
    ("CONRAD-1", "1524580", "Fil 1,5 mm² bleu (m)", 10, 9.00, C, ""),
    ("CONRAD-1", "1524575", "Fil 1,5 mm² vert-jaune (m)", 10, 8.50, C, ""),
    ("CONRAD-1", "1524361", "Fil de terre 2,5 mm² (m)", 3, 4.05, C, ""),
    ("CONRAD-1", "3222095", "Assortiment de cosses", 1, 22.95, A, ""),
    ("CONRAD-1", "2380607", "Cosses à œillet M6", 1, 6.60, A, ""),
    ("CONRAD-1", "1583001", "Cosses M8", 20, 2.60, A, ""),
    ("CONRAD-1", "815144", "Rondelles à dents 6,4", 1, 2.60, A, ""),
    ("CONRAD-1", "815110", "Rondelles à dents 8,4", 1, 4.10, A, ""),
    ("CONRAD-1", "1571005", "Embouts doubles", 1, 2.90, A, ""),
    ("CONRAD-1", "2301558", "Gaine thermorétractable, assortiment", 1, 6.20, A, ""),
    ("CONRAD-1", "1566879", "Repères de fils 1 à 45", 1, 5.75, A, ""),
    ("CONRAD-1", "1565168", "Repères de fils A à Z", 1, 5.75, A, ""),
    ("CONRAD-1", "889799", "Vis M5 × 12", 16, 1.28, M, ""),
    ("CONRAD-1", "2138891", "Forets étagés", 1, 16.95, O, ""),
    ("CONRAD-1", "826390", "Micromètre 0 à 25 mm", 1, 28.95, O, "Outil de mesure : pas une pièce de la machine"),
    ("CONRAD-1", "", "Bon de réduction", 1, -25.00, R, ""),
    ("CONRAD-1", "", "Arrondi des factures", 1, 0.02, R, ""),
    ("PIBOT", "", "Contrôleur PiBot V5.88 Ultra + antenne, carte relais, câbles XH, boîtier", 1, 92.95, A, ""),
    ("PIBOT", "", "Port Global Express", 1, 27.99, T, ""),
    ("GALAXUS-1", "", "Disjoncteur ABB SN201-C10", 1, 35.93, A, ""),
    ("GALAXUS-2", "", "Coffret Schneider 700 × 500 × 250", 1, 134.00, A, ""),
    ("GALAXUS-2", "", "Goulottes Delock 30 × 40, 1 m", 2, 37.00, A, ""),
    ("GALAXUS-2", "", "Frein-filet Loctite 243", 1, 8.80, O, ""),
    ("GALAXUS-2", "", "Trépied magnétique GEKO", 1, 24.50, O, "Outil de mesure : sert au réglage de la machine"),
    ("GALAXUS-2", "", "Autres articles, non nommés dans l'e-mail", 1, 15.50, A, "À vérifier dans ton compte Galaxus (catégorie supposée)"),
    ("CONRAD-2", "609288", "Câble UNITRONIC FD CY 5 × 0,34 (m)", 40, 125.20, C, ""),
    ("CONRAD-2", "600775", "Câble ÖLFLEX FD 810 2 × 1 (m)", 7, 9.73, C, ""),
    ("CONRAD-2", "609489", "Câble de broche blindé 4G1 (m)", 8, 30.96, C, ""),
    ("CONRAD-2", "602051", "Câble ÖLFLEX FD 810 3G1,5 (m)", 7, 18.27, C, ""),
    ("CONRAD-2", "600185", "Câble ÖLFLEX 110 18G0,5 (m)", 5, 22.50, C, ""),
    ("CONRAD-2", "1593301", "Presse-étoupes M20", 4, 1.96, A, ""),
    ("CONRAD-2", "1188436", "Bornes WAGO 221-412", 15, 5.40, A, ""),
    ("CONRAD-2", "3757293", "Bouton lumineux bleu XB5AW36B55 (S4)", 1, 18.85, A, ""),
    ("CONRAD-2", "3757276", "Bouton Pause blanc XB5AA115 (S5)", 1, 8.73, A, ""),
    ("CONRAD-2", "700318", "Boîte de boutons Eaton M22-I6", 1, 34.15, A, ""),
]

N, F, V = "Pour faire tourner la machine", "Pour usiner", "Conseillé"
# groupe, article, bas, haut, remarque
RESTE = [
    (N, "Broche 2,2 kW + variateur", 250, 305, "Pas encore commandé. Fourchette du comparatif de décembre."),
    (N, "Relais K2 (SSR-41FDD)", 6.95, 6.95, "Prix relevé sur AliExpress."),
    (N, "TVA et frais d'import du colis PiBot", 8, 25, "8,1 % de la valeur, plus un forfait possible du transporteur."),
    (N, "Graisse pour rails et vis à billes", 10, 20, "Mon estimation, sans prix relevé."),
    (N, "Frein-filet faible (Loctite 222)", 12, 18, "Fourchette de checklist_finale.md."),
    (N, "Vis des rails DIN, colliers, gaine", 11, 16, "À ne pas compter si tu les as déjà achetés en magasin."),
    (F, "Fraises", 40, 100, "Fourchette de checklist_finale.md."),
    (F, "Plateau martyr", 30, 60, "Fourchette de checklist_finale.md."),
    (F, "Brides de serrage", 11, 120, "Mini-brides AliExpress en bas, étau de fraisage en haut."),
    (V, "Contrôle du 230 V par un électricien", 100, 200, "Fourchette du comparatif de décembre."),
    (V, "Pince pour cosses isolées", 22.95, 22.95, "Conrad 1486609."),
    (V, "Traversée RJ45 Neutrik + cordon", 21.60, 21.60, "Dans la liste v2, absente des deux commandes Conrad."),
    (V, "Tournevis dynamométrique", 40, 90, "À ne pas compter si tu en as déjà un."),
]

HORS = [
    ("Raspberry Pi 4 et outils que tu avais déjà", "Pas compté", "Aucun achat fait pour ce projet."),
    ("Capot, écran tactile, pendant, aspiration, tour", "Pas compté", "Options non commandées."),
    ("Achats en magasin (Bauhaus, Jumbo…)", "À compléter",
     "Aucun ticket dans tes e-mails. Ajoute une ligne dans « Commandes » et une dans « Articles »."),
    ("Galaxus, 15.50 CHF d'articles non nommés", "À vérifier", "Compté, car facturé avec le coffret. Le nom est dans ton compte Galaxus."),
    ("Taux du dollar", "À vérifier",
     "JLC et PiBot sont convertis avec le taux du Résumé. Ton relevé de carte ou PayPal donne le vrai débit en CHF."),
    ("Paiement UPS de 127.60 CHF", "À vérifier", "Compté comme payé car les colis ont été livrés, mais sans reçu."),
    ("Micromètre, trépied, pinces, forets", "Compté", "Catégorie « Outillage » : ils resserviront après la CNC."),
]

PRIVE = json.loads(Path(sys.argv[2]).read_text("utf-8")) if len(sys.argv) > 2 else {}
HORS = PRIVE.get("hors", []) + HORS

wb = Workbook()


def feuille(titre, largeurs, paysage=True):
    ws = wb.create_sheet(titre)
    ws.sheet_view.showGridLines = False
    for i, l in enumerate(largeurs):
        ws.column_dimensions["ABCDEFGHIJKLM"[i]].width = l
    ws.page_setup.orientation = "landscape" if paysage else "portrait"
    ws.page_setup.paperSize = 9
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws


def ecrire(ws, ref, v, fmt=None, gras=False, couleur="000000", fond=None, aligne=None, taille=10, bord=True):
    c = ws[ref]
    c.value = v
    c.font = Font(name="Arial", size=taille, bold=gras, color=couleur)
    c.alignment = Alignment(horizontal=aligne or ("left" if isinstance(v, str) and not v.startswith("=") else None),
                            vertical="center", wrap_text=True, indent=0 if aligne == "right" or fmt == CHF else 1)
    if fmt:
        c.number_format = fmt
    if fond:
        c.fill = fond
    if bord:
        c.border = Border(bottom=FIN)
    return c


def titre(ws, texte, sous):
    for i, (v, t, g) in enumerate([(texte, 15, True), (sous, 10, False)], 1):
        c = ecrire(ws, f"A{i}", v, gras=g, taille=t, bord=False)
        c.alignment = Alignment(wrap_text=False, vertical="center")
    ws.row_dimensions[1].height = 24


def entetes(ws, ligne, noms, droite=()):
    for col, n in zip("ABCDEFGHIJKLM", noms):
        ecrire(ws, f"{col}{ligne}", n, gras=True, couleur="FFFFFF", fond=ENTETE,
               aligne="right" if col in droite else "left")
    ws.row_dimensions[ligne].height = 20


wb.remove(wb.active)
res = feuille("Résumé", [44, 16, 16, 16, 50])
cmd = feuille("Commandes", [13, 12, 13, 27, 40, 12, 9, 12, 12, 13, 12, 13, 58])
art = feuille("Articles", [13, 12, 58, 10, 13, 9, 13, 25, 48])
rst = feuille("Reste à acheter", [32, 42, 14, 14, 14, 58])
hors = feuille("À vérifier", [50, 16, 80])

LIBRE = 15  # lignes vides pour les prochains achats
# Commandes
titre(cmd, "Commandes et factures", "Une ligne par commande. Bleu = donnée saisie, noir = calcul. Lignes vides en bas pour les prochains achats.")
entetes(cmd, 4, ["Code", "Date", "Fournisseur", "N° de commande", "Contenu", "Montant", "Devise", "CHF", "Statut",
                 "Échéance", "Montant est", "Écart articles", "Source"], "FHL")
c1, c2 = 5, 4 + len(COMMANDES) + LIBRE
a1, a2 = 5, 4 + len(ARTICLES) + 3 * LIBRE
for r in range(c1, c2 + 1):
    k = COMMANDES[r - c1] if r - c1 < len(COMMANDES) else (None,) * 11
    cle, dt, four, num, cont, mt, dev, st, ech, cert, src = k
    for col, v, f in (("A", cle, None), ("B", dt, "dd.mm.yyyy"), ("C", four, None), ("D", PRIVE.get("numeros", {}).get(cle) or num or None, None), ("E", cont, None),
                      ("F", mt, CHF), ("G", dev, None), ("I", st, None), ("J", ech, "dd.mm.yyyy"), ("K", cert, None), ("M", src, None)):
        ecrire(cmd, f"{col}{r}", v, f, couleur="0000FF" if col == "F" else "000000", aligne="left" if col in "BJ" else None)
    ecrire(cmd, f"H{r}", f"=IF(F{r}=\"\",0,IF(G{r}=\"USD\",F{r}*'Résumé'!$B$22,F{r}))", CHF)
    ecrire(cmd, f"L{r}", f"=IF(F{r}=\"\",0,ROUND(F{r}-SUMIFS(Articles!$E${a1}:$E${a2},Articles!$A${a1}:$A${a2},A{r}),2))", CHF)
    if cle:
        cmd.row_dimensions[r].height = 28
ct = c2 + 1
for col in "ABCDEFGHIJKLM":
    ecrire(cmd, f"{col}{ct}", None, fond=TOTAL)
ecrire(cmd, f"A{ct}", "Total", gras=True, fond=TOTAL)
ecrire(cmd, f"H{ct}", f"=SUM(H{c1}:H{c2})", CHF, gras=True, fond=TOTAL)
cmd.freeze_panes = "B5"
for liste, col in ((f'"{P},{D}"', "I"), ('"CHF,USD"', "G")):
    dv = DataValidation(type="list", formula1=liste, allow_blank=True)
    cmd.add_data_validation(dv)
    dv.add(f"{col}{c1}:{col}{c2}")
cmd.conditional_formatting.add(f"I{c1}:J{c2}", FormulaRule(formula=[f'$I{c1}="{D}"'], fill=PatternFill("solid", bgColor="FCE4D6")))

# Articles
titre(art, "Détail des articles", "Montants dans la devise de la commande, puis en CHF. La colonne « Écart articles » de Commandes vérifie que tout colle.")
entetes(art, 4, ["Code", "Référence", "Article", "Quantité", "Montant", "Devise", "CHF", "Catégorie", "Remarque"], "DEG")
for r in range(a1, a2 + 1):
    cle, ref, nom, q, mt, cat, rem = ARTICLES[r - a1] if r - a1 < len(ARTICLES) else (None,) * 7
    for col, v, f in (("A", cle, None), ("B", ref or None, None), ("C", nom, None), ("D", q, "0"), ("E", mt, CHF), ("H", cat, None), ("I", rem or None, None)):
        ecrire(art, f"{col}{r}", v, f, couleur="0000FF" if col in "DE" else "000000")
    ecrire(art, f"F{r}", f'=IF(A{r}="","",IFERROR(INDEX(Commandes!$G${c1}:$G${c2},MATCH(A{r},Commandes!$A${c1}:$A${c2},0)),"Code ?"))', "General", aligne="left")
    ecrire(art, f"G{r}", f"=IF(F{r}=\"USD\",E{r}*'Résumé'!$B$22,N(E{r}))", CHF)
    if nom and len(nom) > 60 or rem and len(rem) > 48:
        art.row_dimensions[r].height = 28
at = a2 + 1
for col in "ABCDEFGHI":
    ecrire(art, f"{col}{at}", None, fond=TOTAL)
ecrire(art, f"A{at}", "Total", gras=True, fond=TOTAL)
ecrire(art, f"G{at}", f"=SUM(G{a1}:G{a2})", CHF, gras=True, fond=TOTAL)
art.freeze_panes = "A5"
art.auto_filter.ref = f"A4:I{a2}"
dv = DataValidation(type="list", formula1='"' + ",".join(x.replace(",", "") for x in (M, A, C, O)) + '"', allow_blank=True, showErrorMessage=False)
art.add_data_validation(dv)
dv.add(f"H{a1 + len(ARTICLES)}:H{a2}")

# Reste
titre(rst, "Reste à acheter : estimations", "Rien ici n'est commandé. Quand tu achètes, supprime la ligne et ajoute la commande dans « Commandes ».")
entetes(rst, 4, ["Pour quoi", "Article", "Bas (CHF)", "Haut (CHF)", "Milieu (CHF)", "D'où vient le prix"], "CDE")
r1, r2 = 5, 4 + len(RESTE)
for r, (g, n, b, h, rem) in enumerate(RESTE, 5):
    for col, v, f in (("A", g, None), ("B", n, None), ("C", b, CHF), ("D", h, CHF), ("F", rem, None)):
        ecrire(rst, f"{col}{r}", v, f, couleur="0000FF" if col in "CD" else "000000")
    ecrire(rst, f"E{r}", f"=AVERAGE(C{r}:D{r})", CHF)
    rst.row_dimensions[r].height = 18
for i, g in enumerate((N, F, V, "Total")):
    r = r2 + 2 + i
    for col in "ABCDEF":
        ecrire(rst, f"{col}{r}", None, fond=TOTAL)
    ecrire(rst, f"A{r}", g, gras=True, fond=TOTAL)
    for col in "CDE":
        plage = f"{col}{r1}:{col}{r2}"
        ecrire(rst, f"{col}{r}", f"=SUM({plage})" if g == "Total" else f"=SUMIFS({plage},$A{r1}:$A{r2},$A{r})", CHF, gras=True, fond=TOTAL)
rst.freeze_panes = "A5"
sousN, sousF, sousV = r2 + 2, r2 + 3, r2 + 4

# À vérifier
titre(hors, "Pas compté, ou à vérifier", "Ce qui manque ou reste incertain dans les totaux.")
entetes(hors, 4, ["Quoi", "État", "Pourquoi"])
for r, l in enumerate(HORS, 5):
    for col, v in zip("ABC", l):
        ecrire(hors, f"{col}{r}", v)
    hors.row_dimensions[r].height = 30

# Résumé
titre(res, "Frais réels de la CNC", "État au 23 décembre 2026, en CHF. Les estimations sont séparées des montants réels.")
entetes(res, 4, ["Où on en est", "CHF", "", "", "Remarque"], "B")
stat = lambda s: f'=SUMIFS(Commandes!H{c1}:H{c2},Commandes!I{c1}:I{c2},"{s}")'
lignes = [
    ("Déjà payé", stat(P), "JLC et PiBot convertis du dollar au taux ci-dessous."),
    ("Commandé, à payer", stat(D), "Galaxus 35.93 le 4 janvier et 219.80 le 6 janvier, Conrad 275.75 sur facture."),
    ("Total commandé", "=B5+B6", ""),
    ("Reste pour faire tourner la machine (estimation)", f"='Reste à acheter'!E{sousN}", "Surtout la broche et le variateur."),
    ("Machine qui tourne (estimation)", "=B7+B8", ""),
    ("Reste pour usiner (estimation)", f"='Reste à acheter'!E{sousF}", "Fraises, plateau martyr, brides."),
    ("Conseillé en plus (estimation)", f"='Reste à acheter'!E{sousV}", "Contrôle par un électricien, quelques outils."),
    ("Total avec tout ce qui reste (estimation)", "=B9+B10+B11", "Sans les options : capot, écran, pendant, aspiration."),
]
for r, (n, f, rem) in enumerate(lignes, 5):
    g = r in (7, 9, 12)
    fd = TOTAL if g else None
    for col in "ABCDE":
        ecrire(res, f"{col}{r}", None, fond=fd)
    ecrire(res, f"A{r}", n, gras=g, fond=fd)
    ecrire(res, f"B{r}", f, CHF, gras=g, fond=fd, couleur="008000" if "!" in f else "000000")
    ecrire(res, f"E{r}", rem or None, fond=fd)
    res.row_dimensions[r].height = 28 if len(rem) > 52 else 18
entetes(res, 14, ["Total commandé, par catégorie", "CHF", "Part", "", "Remarque"], "BC")
for r, (n, rem) in enumerate([(M, ""), (A, ""), (C, ""), (O, "Pinces, forets, micromètre, trépied, frein-filet."),
                              (T, "Le port de Conrad et Galaxus était gratuit.")], 15):
    for col in "ABCDE":
        ecrire(res, f"{col}{r}", None)
    ecrire(res, f"A{r}", n)
    ecrire(res, f"E{r}", rem or None)
    ecrire(res, f"B{r}", f"=SUMIFS(Articles!G{a1}:G{a2},Articles!H{a1}:H{a2},A{r})", CHF, couleur="008000")
    ecrire(res, f"C{r}", f"=IF($B$7=0,0,B{r}/$B$7)", "0%")
ecrire(res, "A20", R)
ecrire(res, "B20", f"=SUMIFS(Articles!G{a1}:G{a2},Articles!H{a1}:H{a2},A20)", CHF, couleur="008000")
ecrire(res, "C20", "=IF($B$7=0,0,B20/$B$7)", "0%")
for col in "DE":
    ecrire(res, f"{col}20", None)
ecrire(res, "A22", "Taux du dollar (CHF pour 1 USD)", gras=True)
ecrire(res, "B22", 0.852, "0.0000", gras=True, couleur="0000FF", fond=SAISIE)
for col in "CD":
    ecrire(res, f"{col}22", None)
ecrire(res, "E22", "Case à modifier. Taux de décembre noté dans le comparatif ; la moyenne BNS de novembre est 0.8312.")
ecrire(res, "A23", "Total commandé avec le taux BNS de novembre")
ecrire(res, "B23", f'=SUMIFS(Commandes!H{c1}:H{c2},Commandes!G{c1}:G{c2},"CHF")+SUMIFS(Commandes!F{c1}:F{c2},Commandes!G{c1}:G{c2},"USD")*D23', CHF, couleur="008000")
ecrire(res, "C23", "au taux de", aligne="right")
ecrire(res, "D23", 0.83117, "0.0000", couleur="0000FF", aligne="left")
ecrire(res, "E23", "Pour voir l'effet du taux.")
ecrire(res, "A24", "Contrôle : articles moins commandes")
ecrire(res, "B24", f"=ROUND(SUM(Articles!G{a1}:G{a2})-B7,2)", CHF, couleur="008000")
for col in "CD":
    ecrire(res, f"{col}24", None)
ecrire(res, "E24", '=IF(B24=0,"OK : le détail correspond aux commandes.","Écart : regarde la colonne « Écart articles » dans Commandes.")', "General")
res.row_dimensions[22].height = 28
for ws in wb:
    if ws.title in ("Commandes", "Articles"):
        ws.print_title_rows = "4:4"
wb.save(SORTIE)
