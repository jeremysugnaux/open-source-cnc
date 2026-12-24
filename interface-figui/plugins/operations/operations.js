// Fichier construit : modifier plugins-src/operations/, puis « npm run build ».
(() => {
  // ../../interface/public/police.js
  var GLYPHES = {
    A: "0,0 0,4 2,6 4,4 4,0|0,3 4,3",
    B: "0,0 0,6 3,6 4,5 4,4 3,3 0,3|3,3 4,2 4,1 3,0 0,0",
    C: "4,5 3,6 1,6 0,5 0,1 1,0 3,0 4,1",
    D: "0,0 0,6 2,6 4,4 4,2 2,0 0,0",
    E: "4,6 0,6 0,0 4,0|0,3 3,3",
    F: "4,6 0,6 0,0|0,3 3,3",
    G: "4,5 3,6 1,6 0,5 0,1 1,0 3,0 4,1 4,3 2,3",
    H: "0,0 0,6|4,0 4,6|0,3 4,3",
    I: "1,6 3,6|2,6 2,0|1,0 3,0",
    J: "4,6 4,1 3,0 1,0 0,1",
    K: "0,0 0,6|4,6 0,2|1,3 4,0",
    L: "0,6 0,0 4,0",
    M: "0,0 0,6 2,3 4,6 4,0",
    N: "0,0 0,6 4,0 4,6",
    O: "1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0",
    P: "0,0 0,6 3,6 4,5 4,4 3,3 0,3",
    Q: "1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0|2,2 4,0",
    R: "0,0 0,6 3,6 4,5 4,4 3,3 0,3|2,3 4,0",
    S: "4,5 3,6 1,6 0,5 0,4 1,3 3,3 4,2 4,1 3,0 1,0 0,1",
    T: "0,6 4,6|2,6 2,0",
    U: "0,6 0,1 1,0 3,0 4,1 4,6",
    V: "0,6 2,0 4,6",
    W: "0,6 1,0 2,3 3,0 4,6",
    X: "0,0 4,6|0,6 4,0",
    Y: "0,6 2,3 4,6|2,3 2,0",
    Z: "0,6 4,6 0,0 4,0",
    0: "1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0|0,1 4,5",
    1: "1,5 2,6 2,0|1,0 3,0",
    2: "0,5 1,6 3,6 4,5 4,4 0,0 4,0",
    3: "0,5 1,6 3,6 4,5 4,4 3,3 2,3|3,3 4,2 4,1 3,0 1,0 0,1",
    4: "3,0 3,6 0,2 4,2",
    5: "4,6 0,6 0,3 3,3 4,2 4,1 3,0 0,0",
    6: "4,5 3,6 1,6 0,5 0,1 1,0 3,0 4,1 4,2 3,3 0,3",
    7: "0,6 4,6 1,0",
    8: "1,3 0,4 0,5 1,6 3,6 4,5 4,4 3,3 1,3 0,2 0,1 1,0 3,0 4,1 4,2 3,3",
    9: "0,1 1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,4 1,3 4,3",
    "-": "1,3 3,3",
    "+": "2,1 2,5|0,3 4,3",
    "=": "0,2 4,2|0,4 4,4",
    ".": "2,0 2,0.4",
    ",": "2,0.4 1.5,-1",
    ":": "2,1 2,1.4|2,4 2,4.4",
    "/": "0,0 4,6",
    "(": "3,6 2,5 2,1 3,0",
    ")": "1,6 2,5 2,1 1,0",
    "°": "1,5 1,6 2,6 2,5 1,5",
    "'": "2,6 2,4.5",
    "#": "1,0 1,6|3,0 3,6|0,2 4,2|0,4 4,4",
    "&": "4,0 1,4 1,5 2,6 3,5 3,4 0,2 0,1 1,0 2,0 4,2",
    "?": "0,5 1,6 3,6 4,5 4,4 2,3 2,2|2,0 2,0.4",
    "!": "2,6 2,2|2,0 2,0.4",
    "Ø": "1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0|0,0 4,6",
    " ": ""
  };
  var LARGEUR = 4;
  var HAUTEUR = 6;
  var AVANCE = 6;
  function normaliser(texte) {
    return String(texte).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toUpperCase().split("").map((c) => c in GLYPHES ? c : " ").join("");
  }
  function traits(c) {
    const g = GLYPHES[c] || "";
    return g ? g.split("|").map((t) => t.trim().split(/\s+/).map((p) => p.split(",").map(Number))) : [];
  }

  // ../../interface/public/operations.js
  var f = (n) => Number(n).toFixed(3).replace(/\.?0+$/, "") || "0";
  var COMMUNS = [
    { cle: "securite", label: "Hauteur de sécurité", unite: "mm", defaut: 5 },
    { cle: "vitesse", label: "Vitesse broche", unite: "tr/min", defaut: 18e3, outil: "vitesse_conseillee" },
    { cle: "avance", label: "Avance", unite: "mm/min", defaut: 800, outil: "avance_conseillee" },
    { cle: "plongee", label: "Avance de plongée", unite: "mm/min", defaut: 250 }
  ];
  var OPERATIONS = {
    percage: {
      nom: "Perçage",
      aide: "Trous seuls, en grille ou en cercle. Avec un foret ou une fraise. Débourrage : remonte tous les « pas » pour vider les copeaux (0 = d’une traite).",
      champs: [
        { cle: "motif", label: "Motif", choix: { points: "Liste de points", grille: "Grille", cercle: "Cercle de trous" }, defaut: "grille" },
        { cle: "points", label: "Points X,Y ; X,Y …", texte: true, defaut: "10,10; 30,10", si: "points" },
        { cle: "x0", label: "X départ", unite: "mm", defaut: 10, si: "grille" },
        { cle: "y0", label: "Y départ", unite: "mm", defaut: 10, si: "grille" },
        { cle: "nx", label: "Nombre en X", defaut: 3, si: "grille" },
        { cle: "ny", label: "Nombre en Y", defaut: 2, si: "grille" },
        { cle: "px", label: "Pas en X", unite: "mm", defaut: 20, si: "grille" },
        { cle: "py", label: "Pas en Y", unite: "mm", defaut: 20, si: "grille" },
        { cle: "cx", label: "Centre X", unite: "mm", defaut: 50, si: "cercle" },
        { cle: "cy", label: "Centre Y", unite: "mm", defaut: 50, si: "cercle" },
        { cle: "rayon", label: "Rayon", unite: "mm", defaut: 30, si: "cercle" },
        { cle: "n", label: "Nombre de trous", defaut: 6, si: "cercle" },
        { cle: "angle", label: "Angle du 1er trou", unite: "°", defaut: 0, si: "cercle" },
        { cle: "profondeur", label: "Profondeur", unite: "mm", defaut: 5 },
        { cle: "debourrage", label: "Débourrage (pas)", unite: "mm", defaut: 1.5 },
        { cle: "approche", label: "Plan d’approche", unite: "mm", defaut: 1 },
        ...COMMUNS
      ],
      generer(p) {
        const pts = [];
        if (p.motif === "points") {
          for (const s of String(p.points).split(";")) {
            const [x, y] = s.split(",").map(Number);
            if (Number.isFinite(x) && Number.isFinite(y)) pts.push([x, y]);
          }
        } else if (p.motif === "cercle") {
          for (let i = 0; i < p.n; i++) {
            const a = (p.angle + 360 * i / p.n) * Math.PI / 180;
            pts.push([p.cx + p.rayon * Math.cos(a), p.cy + p.rayon * Math.sin(a)]);
          }
        } else {
          for (let j = 0; j < p.ny; j++) {
            const ligne = [];
            for (let i = 0; i < p.nx; i++) ligne.push([p.x0 + i * p.px, p.y0 + j * p.py]);
            pts.push(...j % 2 ? ligne.reverse() : ligne);
          }
        }
        if (!pts.length) throw new Error("Aucun point");
        if (!(p.profondeur > 0)) throw new Error("Profondeur > 0 attendue");
        const g = [];
        for (const [x, y] of pts) {
          g.push(`G0 X${f(x)} Y${f(y)}`, `G0 Z${f(p.approche)}`);
          let z = 0;
          while (z > -p.profondeur + 1e-6) {
            z = p.debourrage > 0 ? Math.max(z - p.debourrage, -p.profondeur) : -p.profondeur;
            g.push(`G1 Z${f(z)} F${p.plongee}`);
            if (z > -p.profondeur + 1e-6) g.push(`G0 Z${f(p.approche)}`, `G0 Z${f(z + 0.3)}`);
          }
          g.push(`G0 Z${f(p.securite)}`);
        }
        return { lignes: g, resume: `${pts.length} trou(s) de ${p.profondeur} mm` };
      }
    },
    surfacage: {
      nom: "Surfaçage",
      aide: "Aplanit le dessus d’une zone rectangulaire en allers-retours. Commence et finit hors de la pièce.",
      champs: [
        { cle: "x0", label: "X coin", unite: "mm", defaut: 0 },
        { cle: "y0", label: "Y coin", unite: "mm", defaut: 0 },
        { cle: "longueur", label: "Longueur X", unite: "mm", defaut: 100 },
        { cle: "largeur", label: "Largeur Y", unite: "mm", defaut: 60 },
        { cle: "profondeur", label: "Épaisseur à enlever", unite: "mm", defaut: 0.5 },
        { cle: "passe", label: "Passe max", unite: "mm", defaut: 0.5 },
        { cle: "recouvrement", label: "Pas latéral", unite: "% du Ø", defaut: 60 },
        ...COMMUNS
      ],
      generer(p, outil) {
        const d = diametre(outil);
        const pas = d * p.recouvrement / 100;
        const xa = p.x0 - d / 2 - 2, xb = p.x0 + p.longueur + d / 2 + 2;
        const g = [];
        for (const z of niveaux(p.profondeur, p.passe)) {
          g.push(`G0 X${f(xa)} Y${f(p.y0)}`, `G0 Z${f(p.securite)}`, `G1 Z${f(z)} F${p.plongee}`);
          let y = p.y0, sens = 1;
          for (; ; ) {
            g.push(`G1 X${f(sens > 0 ? xb : xa)} Y${f(y)} F${p.avance}`);
            if (y >= p.y0 + p.largeur - 1e-6) break;
            y = Math.min(y + pas, p.y0 + p.largeur);
            g.push(`G1 Y${f(y)}`);
            sens = -sens;
          }
          g.push(`G0 Z${f(p.securite)}`);
        }
        return { lignes: g, resume: `Surfaçage ${p.longueur} × ${p.largeur}, ${p.profondeur} mm` };
      }
    },
    pocheRect: {
      nom: "Poche rectangulaire",
      aide: "Descente en hélice au centre, puis rectangles de l’intérieur vers l’extérieur. Coins de rayon = rayon de l’outil.",
      champs: [
        { cle: "cx", label: "Centre X", unite: "mm", defaut: 50 },
        { cle: "cy", label: "Centre Y", unite: "mm", defaut: 30 },
        { cle: "longueur", label: "Longueur X", unite: "mm", defaut: 40 },
        { cle: "largeur", label: "Largeur Y", unite: "mm", defaut: 25 },
        { cle: "profondeur", label: "Profondeur", unite: "mm", defaut: 4 },
        { cle: "passe", label: "Passe max", unite: "mm", defaut: 1 },
        { cle: "recouvrement", label: "Pas latéral", unite: "% du Ø", defaut: 40 },
        ...COMMUNS
      ],
      generer(p, outil) {
        const d = diametre(outil);
        const hx = p.longueur / 2 - d / 2, hy = p.largeur / 2 - d / 2;
        if (hx <= 0 || hy <= 0) throw new Error("Outil trop gros pour cette poche");
        const pas = d * p.recouvrement / 100;
        const g = [];
        let zPrec = 0;
        g.push(`G0 X${f(p.cx)} Y${f(p.cy)}`, `G0 Z${f(p.securite)}`, `G0 Z0.5`);
        for (const z of niveaux(p.profondeur, p.passe)) {
          helice(g, p, Math.min(d * 0.3, hx, hy), zPrec, z);
          const n = Math.ceil(Math.max(hx, hy) / pas);
          for (let i = n; i >= 0; i--) {
            const ax = Math.max(hx - i * pas, 0), ay = Math.max(hy - i * pas, 0);
            g.push(
              `G1 X${f(p.cx + ax)} Y${f(p.cy - ay)} F${p.avance}`,
              `G1 Y${f(p.cy + ay)}`,
              `G1 X${f(p.cx - ax)}`,
              `G1 Y${f(p.cy - ay)}`,
              `G1 X${f(p.cx + ax)}`
            );
          }
          g.push(`G1 X${f(p.cx)} Y${f(p.cy)}`);
          zPrec = z;
        }
        g.push(`G0 Z${f(p.securite)}`);
        return { lignes: g, resume: `Poche ${p.longueur} × ${p.largeur} × ${p.profondeur}` };
      }
    },
    pocheRonde: {
      nom: "Poche ronde / alésage",
      aide: "Hélice au centre puis cercles concentriques jusqu’au diamètre. Avec une fraise plus petite que le trou.",
      champs: [
        { cle: "cx", label: "Centre X", unite: "mm", defaut: 50 },
        { cle: "cy", label: "Centre Y", unite: "mm", defaut: 30 },
        { cle: "diametrePoche", label: "Diamètre", unite: "mm", defaut: 20 },
        { cle: "profondeur", label: "Profondeur", unite: "mm", defaut: 4 },
        { cle: "passe", label: "Passe max", unite: "mm", defaut: 1 },
        { cle: "recouvrement", label: "Pas latéral", unite: "% du Ø", defaut: 40 },
        ...COMMUNS
      ],
      generer(p, outil) {
        const d = diametre(outil);
        const rMax = p.diametrePoche / 2 - d / 2;
        if (rMax <= 0) throw new Error("Outil trop gros pour ce diamètre");
        const pas = d * p.recouvrement / 100;
        const r0 = Math.min(d * 0.3, rMax);
        const g = [`G0 X${f(p.cx)} Y${f(p.cy)}`, `G0 Z${f(p.securite)}`, "G0 Z0.5"];
        let zPrec = 0;
        for (const z of niveaux(p.profondeur, p.passe)) {
          helice(g, p, r0, zPrec, z);
          for (let r = r0; ; r = Math.min(r + pas, rMax)) {
            g.push(`G1 X${f(p.cx + r)} Y${f(p.cy)} F${p.avance}`, `G3 X${f(p.cx + r)} Y${f(p.cy)} I${f(-r)} J0`);
            if (r >= rMax - 1e-6) break;
          }
          g.push(`G1 X${f(p.cx)} Y${f(p.cy)}`);
          zPrec = z;
        }
        g.push(`G0 Z${f(p.securite)}`);
        return { lignes: g, resume: `Poche Ø${p.diametrePoche} × ${p.profondeur}` };
      }
    },
    filetage: {
      nom: "Filetage à la fraise",
      aide: "Avec une fraise à fileter (un seul profil). Intérieur : le trou doit être percé au Ø de perçage. Pas à droite, en avalant.",
      champs: [
        { cle: "cx", label: "Centre X", unite: "mm", defaut: 50 },
        { cle: "cy", label: "Centre Y", unite: "mm", defaut: 30 },
        { cle: "sorte", label: "Type", choix: { interieur: "Taraudage (intérieur)", exterieur: "Filetage (extérieur)" }, defaut: "interieur" },
        { cle: "nominal", label: "Ø nominal (M…)", unite: "mm", defaut: 10 },
        { cle: "pas", label: "Pas du filet", unite: "mm", defaut: 1.5 },
        { cle: "longueur", label: "Longueur filetée", unite: "mm", defaut: 8 },
        ...COMMUNS
      ],
      generer(p, outil) {
        const d = diametre(outil);
        const interieur = p.sorte !== "exterieur";
        const r = interieur ? (p.nominal - d) / 2 : (p.nominal + d) / 2;
        if (interieur && r <= 0.2) throw new Error("Fraise trop grosse pour ce taraudage");
        if (!(p.pas > 0 && p.longueur > 0)) throw new Error("Pas et longueur > 0 attendus");
        const tours = Math.ceil(p.longueur / p.pas);
        const g = [`G0 X${f(p.cx)} Y${f(p.cy)}`, `G0 Z${f(p.securite)}`];
        const avance = Math.round(interieur ? p.avance * r * 2 / p.nominal : p.avance);
        if (interieur) {
          const zFond = -p.longueur;
          g.push(`G1 Z${f(zFond)} F${p.plongee}`, `G1 X${f(p.cx + r)} F${Math.round(avance / 2)}`);
          let z = zFond;
          for (let i = 0; i < tours; i++) {
            z += p.pas;
            g.push(`G3 X${f(p.cx + r)} Y${f(p.cy)} Z${f(z)} I${f(-r)} J0 F${avance}`);
          }
          g.push(`G1 X${f(p.cx)} Y${f(p.cy)}`);
        } else {
          g.push(`G0 X${f(p.cx + r + d)} Y${f(p.cy)}`, `G1 Z0 F${p.plongee}`, `G1 X${f(p.cx + r)} F${Math.round(avance / 2)}`);
          let z = 0;
          for (let i = 0; i < tours; i++) {
            z -= p.pas;
            g.push(`G2 X${f(p.cx + r)} Y${f(p.cy)} Z${f(z)} I${f(-r)} J0 F${avance}`);
          }
          g.push(`G1 X${f(p.cx + r + d)}`);
        }
        g.push(`G0 Z${f(p.securite)}`);
        return { lignes: g, resume: `${interieur ? "Taraudage" : "Filetage"} M${p.nominal} × ${p.pas}, ${tours} tours` };
      }
    },
    rainure: {
      nom: "Rainure",
      aide: "Rainure de la largeur de la fraise, droite ou en arc. Descente en rampe en allers-retours (pas de plongée droite), puis une passe à plat au fond. Plus large que la fraise : utilise « Poche rectangulaire ».",
      champs: [
        { cle: "motif", label: "Forme", choix: { droite: "Droite", arc: "Arc de cercle" }, defaut: "droite" },
        { cle: "x1", label: "X début", unite: "mm", defaut: 10, si: "droite" },
        { cle: "y1", label: "Y début", unite: "mm", defaut: 10, si: "droite" },
        { cle: "x2", label: "X fin", unite: "mm", defaut: 60, si: "droite" },
        { cle: "y2", label: "Y fin", unite: "mm", defaut: 10, si: "droite" },
        { cle: "cx", label: "Centre X", unite: "mm", defaut: 50, si: "arc" },
        { cle: "cy", label: "Centre Y", unite: "mm", defaut: 30, si: "arc" },
        { cle: "rayon", label: "Rayon (axe de la rainure)", unite: "mm", defaut: 25, si: "arc" },
        { cle: "angle1", label: "Angle début", unite: "°", defaut: 0, si: "arc" },
        { cle: "angle2", label: "Angle fin (sens trigo)", unite: "°", defaut: 90, si: "arc" },
        { cle: "profondeur", label: "Profondeur", unite: "mm", defaut: 3 },
        { cle: "passe", label: "Passe max", unite: "mm", defaut: 0.5 },
        ...COMMUNS
      ],
      generer(p, outil) {
        diametre(outil);
        let A, B, aller, retour;
        if (p.motif === "arc") {
          if (!(p.rayon > 0)) throw new Error("Rayon > 0 attendu");
          if (Math.abs(p.angle2 - p.angle1) < 0.01 || Math.abs(p.angle2 - p.angle1) >= 360) throw new Error("Angles : un arc de moins d’un tour");
          const pt = (a) => [p.cx + p.rayon * Math.cos(a * Math.PI / 180), p.cy + p.rayon * Math.sin(a * Math.PI / 180)];
          A = pt(p.angle1);
          B = pt(p.angle2);
          const trigo = p.angle2 > p.angle1;
          const arc = (de, a, sensG, z) => `${sensG} X${f(a[0])} Y${f(a[1])}${z !== void 0 ? ` Z${f(z)}` : ""} I${f(p.cx - de[0])} J${f(p.cy - de[1])}`;
          aller = (z) => arc(A, B, trigo ? "G3" : "G2", z);
          retour = (z) => arc(B, A, trigo ? "G2" : "G3", z);
        } else {
          A = [p.x1, p.y1];
          B = [p.x2, p.y2];
          if (Math.hypot(B[0] - A[0], B[1] - A[1]) < 0.01) throw new Error("Début et fin confondus");
          aller = (z) => `G1 X${f(B[0])} Y${f(B[1])}${z !== void 0 ? ` Z${f(z)}` : ""}`;
          retour = (z) => `G1 X${f(A[0])} Y${f(A[1])}${z !== void 0 ? ` Z${f(z)}` : ""}`;
        }
        const g = [`G0 X${f(A[0])} Y${f(A[1])}`, `G0 Z${f(p.securite)}`, "G0 Z0.5", `G1 Z0 F${p.plongee}`];
        let auBout = false;
        for (const z of niveaux(p.profondeur, p.passe)) {
          g.push(`${auBout ? retour(z) : aller(z)} F${p.plongee}`);
          auBout = !auBout;
        }
        g.push(`${auBout ? retour() : aller()} F${p.avance}`);
        auBout = !auBout;
        g.push(auBout ? retour() : aller());
        g.push(`G0 Z${f(p.securite)}`);
        return { lignes: g, resume: `Rainure ${p.motif === "arc" ? `en arc R${p.rayon}` : "droite"}, ${p.profondeur} mm` };
      }
    },
    contour: {
      nom: "Contour",
      aide: "Détourage d’un rectangle (coins arrondis possibles) ou d’un cercle, à l’extérieur (garder la pièce) ou à l’intérieur (garder le trou). Le rayon de la fraise est compté. Descente en rampe sur le contour, passes successives, passe de finition.",
      champs: [
        { cle: "motif", label: "Forme", choix: { rectangle: "Rectangle", cercle: "Cercle" }, defaut: "rectangle" },
        { cle: "cote", label: "Côté", choix: { exterieur: "Extérieur (garder la pièce)", interieur: "Intérieur (garder le trou)" }, defaut: "exterieur" },
        { cle: "x0", label: "X coin", unite: "mm", defaut: 0, si: "rectangle" },
        { cle: "y0", label: "Y coin", unite: "mm", defaut: 0, si: "rectangle" },
        { cle: "longueur", label: "Longueur X", unite: "mm", defaut: 60, si: "rectangle" },
        { cle: "largeur", label: "Largeur Y", unite: "mm", defaut: 40, si: "rectangle" },
        { cle: "rayonCoin", label: "Rayon des coins", unite: "mm", defaut: 3, si: "rectangle" },
        { cle: "cx", label: "Centre X", unite: "mm", defaut: 30, si: "cercle" },
        { cle: "cy", label: "Centre Y", unite: "mm", defaut: 20, si: "cercle" },
        { cle: "diametreForme", label: "Diamètre", unite: "mm", defaut: 40, si: "cercle" },
        { cle: "profondeur", label: "Profondeur", unite: "mm", defaut: 4 },
        { cle: "passe", label: "Passe max", unite: "mm", defaut: 1 },
        { cle: "surepaisseur", label: "Surépaisseur de finition", unite: "mm", defaut: 0.2 },
        ...COMMUNS
      ],
      generer(p, outil) {
        const r = diametre(outil) / 2;
        const ext = p.cote !== "interieur";
        const tours = p.surepaisseur > 0 ? [p.surepaisseur, 0] : [0];
        const g = [];
        const chemin = (decal) => contourDecale(p, ext ? r + decal : -(r + decal), ext);
        const premier = chemin(tours[0]);
        g.push(`G0 X${f(premier.depart[0])} Y${f(premier.depart[1])}`, `G0 Z${f(p.securite)}`, "G0 Z0.5", `G1 Z0 F${p.plongee}`);
        let zPrec = 0;
        tours.forEach((decal, i) => {
          const c = chemin(decal);
          if (i > 0) g.push(`G1 X${f(c.depart[0])} Y${f(c.depart[1])} F${p.avance}`, `G1 Z${f(zPrec)} F${p.plongee}`);
          const zs = i === 0 ? niveaux(p.profondeur, p.passe) : [-p.profondeur];
          let zCourant = i === 0 ? 0 : zPrec;
          for (const z of zs) {
            g.push(...c.tour(zCourant, z, p.plongee));
            zCourant = z;
          }
          g.push(...c.tour(zCourant, zCourant, p.avance));
          zPrec = zCourant;
        });
        g.push(`G0 Z${f(p.securite)}`);
        return { lignes: g, resume: `Contour ${p.motif} ${ext ? "extérieur" : "intérieur"}, ${p.profondeur} mm` };
      }
    },
    chanfrein: {
      nom: "Chanfrein",
      aide: "Chanfrein sur l’arête du dessus avec une fraise à chanfreiner (V). La pointe descend un peu plus bas que le chanfrein pour ne pas couper avec la pointe fragile. Rectangle ou cercle extérieur (bord d’une pièce), ou trou (intérieur).",
      champs: [
        { cle: "motif", label: "Arête", choix: { rectangle: "Rectangle extérieur", cercle: "Cercle extérieur", trou: "Trou (intérieur)" }, defaut: "rectangle" },
        { cle: "x0", label: "X coin", unite: "mm", defaut: 0, si: "rectangle" },
        { cle: "y0", label: "Y coin", unite: "mm", defaut: 0, si: "rectangle" },
        { cle: "longueur", label: "Longueur X", unite: "mm", defaut: 60, si: "rectangle" },
        { cle: "largeur", label: "Largeur Y", unite: "mm", defaut: 40, si: "rectangle" },
        { cle: "cx", label: "Centre X", unite: "mm", defaut: 30, si: "cercle trou" },
        { cle: "cy", label: "Centre Y", unite: "mm", defaut: 20, si: "cercle trou" },
        { cle: "diametreForme", label: "Diamètre de l’arête", unite: "mm", defaut: 20, si: "cercle trou" },
        { cle: "largeurChanfrein", label: "Largeur du chanfrein", unite: "mm", defaut: 0.5 },
        { cle: "angleOutil", label: "Angle de la fraise (total)", unite: "°", defaut: 90 },
        { cle: "enfoncement", label: "Pointe sous le chanfrein", unite: "mm", defaut: 0.3 },
        ...COMMUNS
      ],
      generer(p, outil) {
        const demi = (p.angleOutil || 90) / 2 * Math.PI / 180;
        if (!(p.largeurChanfrein > 0)) throw new Error("Largeur du chanfrein > 0 attendue");
        const h = p.largeurChanfrein / Math.tan(demi) + p.enfoncement;
        const decal = h * Math.tan(demi) - p.largeurChanfrein;
        const rOutil = Number(outil?.diametre) / 2;
        if (rOutil > 0 && h * Math.tan(demi) > rOutil) throw new Error(`Chanfrein trop large pour cette fraise (Ø${outil.diametre})`);
        const g = [];
        let c;
        if (p.motif === "rectangle") c = contourDecale({ ...p, motif: "rectangle", rayonCoin: 0 }, decal, true);
        else if (p.motif === "cercle") c = contourDecale({ ...p, motif: "cercle" }, decal, true);
        else {
          if (p.diametreForme / 2 - decal <= 0.1) throw new Error("Trou trop petit");
          c = contourDecale({ ...p, motif: "cercle" }, -decal, false);
        }
        g.push(`G0 X${f(c.depart[0])} Y${f(c.depart[1])}`, `G0 Z${f(p.securite)}`, "G0 Z0.5", `G1 Z${f(-h)} F${p.plongee}`);
        g.push(...c.tour(-h, -h, p.avance));
        g.push(`G0 Z${f(p.securite)}`);
        return { lignes: g, resume: `Chanfrein ${p.largeurChanfrein} mm, pointe à ${f(h)} mm` };
      }
    },
    texte: {
      nom: "Gravure de texte",
      aide: "Texte en police à un trait (majuscules, chiffres, quelques signes ; accents enlevés). En ligne droite ou en arc. Avec une fraise à graver (V) ou une petite fraise. X/Y = point de départ de la ligne de base (ou centre de l’arc).",
      champs: [
        { cle: "texte", label: "Texte", texte: true, defaut: "CNC TEYS" },
        { cle: "motif", label: "Disposition", choix: { ligne: "Ligne droite", arc: "En arc (dessus d’un cercle)" }, defaut: "ligne" },
        { cle: "x0", label: "X début", unite: "mm", defaut: 10, si: "ligne" },
        { cle: "y0", label: "Y ligne de base", unite: "mm", defaut: 10, si: "ligne" },
        { cle: "alignement", label: "Alignement", choix: { gauche: "À gauche de X", centre: "Centré sur X" }, defaut: "gauche", si: "ligne" },
        { cle: "angle", label: "Rotation", unite: "°", defaut: 0, si: "ligne" },
        { cle: "cx", label: "Centre X", unite: "mm", defaut: 50, si: "arc" },
        { cle: "cy", label: "Centre Y", unite: "mm", defaut: 30, si: "arc" },
        { cle: "rayon", label: "Rayon (ligne de base)", unite: "mm", defaut: 25, si: "arc" },
        { cle: "angleCentre", label: "Milieu du texte à", unite: "°", defaut: 90, si: "arc" },
        { cle: "hauteur", label: "Hauteur des lettres", unite: "mm", defaut: 8 },
        { cle: "espacement", label: "Espacement", unite: "% hauteur", defaut: 100 },
        { cle: "profondeur", label: "Profondeur", unite: "mm", defaut: 0.3 },
        { cle: "passe", label: "Passe max", unite: "mm", defaut: 0.3 },
        ...COMMUNS
      ],
      generer(p) {
        const txt = normaliser(p.texte);
        if (!txt.trim()) throw new Error("Texte vide");
        if (!(p.hauteur > 0)) throw new Error("Hauteur > 0 attendue");
        const k = p.hauteur / HAUTEUR;
        const pasCar = (LARGEUR + (AVANCE - LARGEUR) * (p.espacement / 100)) * k;
        const longueur = txt.length * pasCar - (AVANCE - LARGEUR) * (p.espacement / 100) * k;
        let placer;
        if (p.motif === "arc") {
          if (!(p.rayon > p.hauteur)) throw new Error("Rayon plus grand que la hauteur des lettres attendu");
          const a0 = p.angleCentre * Math.PI / 180 + longueur / 2 / p.rayon;
          placer = (u, v) => {
            const a = a0 - u / p.rayon, r = p.rayon + v;
            return [p.cx + r * Math.cos(a), p.cy + r * Math.sin(a)];
          };
        } else {
          const rot = p.angle * Math.PI / 180, du = p.alignement === "centre" ? -longueur / 2 : 0;
          placer = (u, v) => [p.x0 + (u + du) * Math.cos(rot) - v * Math.sin(rot), p.y0 + (u + du) * Math.sin(rot) + v * Math.cos(rot)];
        }
        const traitsPieces = [];
        [...txt].forEach((c, i) => {
          for (const t of traits(c)) traitsPieces.push(t.map(([x, y]) => placer(i * pasCar + x * k, y * k)));
        });
        const g = [];
        for (const z of niveaux(p.profondeur, p.passe)) {
          for (const t of traitsPieces) {
            g.push(`G0 X${f(t[0][0])} Y${f(t[0][1])}`, "G0 Z0.5", `G1 Z${f(z)} F${p.plongee}`);
            g.push(...t.slice(1).map(([x, y], j) => `G1 X${f(x)} Y${f(y)}${j === 0 ? ` F${p.avance}` : ""}`));
            g.push("G0 Z0.5");
          }
        }
        g.push(`G0 Z${f(p.securite)}`);
        return { lignes: g, resume: `Texte « ${txt.trim()} », hauteur ${p.hauteur} mm, ${p.profondeur} mm` };
      }
    }
  };
  function diametre(outil) {
    const d = Number(outil?.diametre);
    if (!(d > 0)) throw new Error("Choisis un outil avec un diamètre dans la bibliothèque");
    return d;
  }
  function contourDecale(p, decal, horaire) {
    if (p.motif === "cercle") {
      const R2 = p.diametreForme / 2 + decal;
      if (!(R2 > 0.05)) throw new Error("Cercle trop petit pour cette fraise");
      const depart = [p.cx + R2, p.cy];
      return {
        depart,
        tour: (zDe, zA, F) => {
          const g = [];
          const zm = (zDe + zA) / 2;
          const G = horaire ? "G2" : "G3";
          g.push(`${G} X${f(p.cx - R2)} Y${f(p.cy)}${zDe !== zA ? ` Z${f(zm)}` : ""} I${f(-R2)} J0 F${F}`);
          g.push(`${G} X${f(depart[0])} Y${f(depart[1])}${zDe !== zA ? ` Z${f(zA)}` : ""} I${f(R2)} J0`);
          return g;
        }
      };
    }
    if (!(p.longueur > 0 && p.largeur > 0)) throw new Error("Longueur et largeur > 0 attendues");
    const xa = p.x0 - decal, xb = p.x0 + p.longueur + decal, ya = p.y0 - decal, yb = p.y0 + p.largeur + decal;
    if (xb - xa < 0.1 || yb - ya < 0.1) throw new Error("Rectangle trop petit pour cette fraise");
    const R = Math.min(Math.max((p.rayonCoin || 0) + decal, 0), (xb - xa) / 2, (yb - ya) / 2);
    const segs = [];
    const ligne = (de, a) => segs.push({ de, a, long: Math.hypot(a[0] - de[0], a[1] - de[1]) });
    const arc = (de, a, c) => R > 1e-6 && segs.push({ de, a, c, long: Math.PI * R / 2 });
    const P = { g1: [xa, ya + R], g2: [xa, yb - R], h1: [xa + R, yb], h2: [xb - R, yb], d1: [xb, yb - R], d2: [xb, ya + R], b1: [xb - R, ya], b2: [xa + R, ya] };
    ligne(P.g1, P.g2);
    arc(P.g2, P.h1, [xa + R, yb - R]);
    ligne(P.h1, P.h2);
    arc(P.h2, P.d1, [xb - R, yb - R]);
    ligne(P.d1, P.d2);
    arc(P.d2, P.b1, [xb - R, ya + R]);
    ligne(P.b1, P.b2);
    arc(P.b2, P.g1, [xa + R, ya + R]);
    const parcours = horaire ? segs : segs.slice().reverse().map((s) => ({ ...s, de: s.a, a: s.de }));
    const total = parcours.reduce((n, s) => n + s.long, 0);
    return {
      depart: parcours[0].de,
      tour: (zDe, zA, F) => {
        const g = [];
        let fait = 0;
        parcours.forEach((s, i) => {
          fait += s.long;
          const z = zDe !== zA ? ` Z${f(zDe + (zA - zDe) * fait / total)}` : "";
          const fin = `X${f(s.a[0])} Y${f(s.a[1])}${z}`;
          const av = i === 0 ? ` F${F}` : "";
          if (s.c) g.push(`${horaire ? "G2" : "G3"} ${fin} I${f(s.c[0] - s.de[0])} J${f(s.c[1] - s.de[1])}${av}`);
          else g.push(`G1 ${fin}${av}`);
        });
        return g;
      }
    };
  }
  function niveaux(profondeur, passe) {
    if (!(profondeur > 0)) throw new Error("Profondeur > 0 attendue");
    const n = Math.max(1, Math.ceil(profondeur / Math.max(passe, 0.01)));
    return Array.from({ length: n }, (_, i) => -Math.min(profondeur, (i + 1) * profondeur / n));
  }
  function helice(g, p, r, zDe, zA) {
    if (r < 0.2) {
      g.push(`G1 Z${f(zA)} F${p.plongee}`);
      return;
    }
    const parTour = Math.max(0.05, 2 * Math.PI * r * Math.tan(3 * Math.PI / 180));
    g.push(`G1 X${f(p.cx + r)} Y${f(p.cy)} F${p.plongee}`);
    let z = zDe;
    while (z > zA + 1e-6) {
      z = Math.max(z - parTour, zA);
      g.push(`G3 X${f(p.cx + r)} Y${f(p.cy)} Z${f(z)} I${f(-r)} J0 F${p.plongee}`);
    }
    g.push(`G3 X${f(p.cx + r)} Y${f(p.cy)} I${f(-r)} J0`);
    g.push(`G1 X${f(p.cx)} Y${f(p.cy)}`);
  }

  // ../../interface/public/calcul.js
  var BROCHE = {
    max: 24e3,
    // tr/min
    min: 6e3,
    // tr/min : en dessous, le variateur Vevor ne tient pas la broche (et elle chauffe)
    puissance: 2.2
    // kW à la vitesse max ; en dessous, le couple reste à peu près constant,
    // donc la puissance baisse comme la vitesse (moitié de la vitesse = moitié de la puissance)
  };
  var MACHINE = {
    avanceMax: 3e3,
    // mm/min : max_rate_mm_per_min de départ conseillé dans le guide de montage
    margePuissance: 0.6
    // on ne prend pas plus de 60 % de la puissance disponible
  };
  var MATIERES = {
    alu: { nom: "Aluminium (6082, 5083…)", vc: 250, fz: [4e-3, 8e-3, 0.06], kc: 700, rainure: 0.25, detourage: { ap: 1, ae: 0.15 }, conseil: "1 ou 2 dents, lubrifier (alcool / huile de coupe), évacuer les copeaux à l’air." },
    laiton: { nom: "Laiton", vc: 150, fz: [3e-3, 6e-3, 0.04], kc: 780, rainure: 0.2, detourage: { ap: 0.8, ae: 0.1 }, conseil: "Fraise sans angle de coupe positif si possible, à sec." },
    bois_dur: { nom: "Bois dur (chêne, hêtre…)", vc: 500, fz: [0.01, 0.02, 0.15], kc: 60, rainure: 0.5, detourage: { ap: 1.5, ae: 0.3 }, conseil: "Fraise à copeaux montants pour les rainures, descendants pour un beau dessus." },
    bois_tendre: { nom: "Bois tendre (sapin, pin)", vc: 600, fz: [0.012, 0.025, 0.2], kc: 40, rainure: 0.6, detourage: { ap: 2, ae: 0.35 }, conseil: "Avancer vite pour ne pas brûler." },
    mdf: { nom: "MDF / contreplaqué", vc: 600, fz: [0.012, 0.025, 0.2], kc: 45, rainure: 0.5, detourage: { ap: 1.5, ae: 0.3 }, conseil: "Aspirer la poussière (MDF très fine)." },
    pmma: { nom: "Plexiglas (PMMA coulé)", vc: 300, fz: [8e-3, 0.015, 0.1], kc: 120, rainure: 0.3, detourage: { ap: 1, ae: 0.2 }, conseil: "Fraise 1 dent polie, éviter de fondre : avance franche, pas de frottement." },
    pehd: { nom: "Plastiques tendres (PEHD, POM)", vc: 350, fz: [0.01, 0.02, 0.15], kc: 100, rainure: 0.4, detourage: { ap: 1.2, ae: 0.25 }, conseil: "Fraise 1 dent, copeaux montants." }
  };
  function couple(rpm) {
    const p = BROCHE.puissance * Math.min(rpm, BROCHE.max) / BROCHE.max * 1e3;
    return p / (2 * Math.PI * rpm / 60);
  }
  function facteurAmincissement(d, ae) {
    if (!(ae > 0) || ae >= d / 2) return 1;
    return Math.min(1.5, d / (2 * Math.sqrt(ae * (d - ae))));
  }
  function calculer({ diametre: diametre2, dents, matiere, passe = "detourage", vitesse = null }) {
    const m = MATIERES[matiere];
    const d = Number(diametre2), z = Math.max(1, Math.round(Number(dents)) || 1);
    if (!m || !(d > 0)) return null;
    const notes = [];
    let rpm;
    if (Number(vitesse) > 0) {
      rpm = Number(vitesse);
      const ideal = m.vc * 1e3 / (Math.PI * d);
      if (rpm < ideal * 0.5) notes.push(`Vitesse imposée bien plus basse que l’idéal (${Math.round(ideal / 100) * 100} tr/min) : avance calculée pour cette vitesse.`);
    } else {
      rpm = m.vc * 1e3 / (Math.PI * d);
    }
    if (rpm > BROCHE.max) {
      rpm = BROCHE.max;
      notes.push(`Vitesse limitée par la broche (${BROCHE.max} tr/min) : petit outil, c’est normal.`);
    }
    if (rpm < BROCHE.min) {
      rpm = BROCHE.min;
      notes.push(`Vitesse remontée au minimum du variateur (${BROCHE.min} tr/min) : gros outil, garde des passes légères.`);
    }
    rpm = Math.round(rpm / 100) * 100;
    const vc = Math.round(Math.PI * d * rpm / 1e3);
    const [k, fzMin, fzMax] = m.fz;
    let fz = Math.min(fzMax, Math.max(fzMin, k * d));
    if (d < 2) {
      fz *= 0.6;
      notes.push("Outil < 2 mm : avance réduite, il casse vite.");
    }
    let ap, ae;
    if (passe === "rainure") {
      ap = m.rainure * d;
      ae = d;
      fz *= 0.8;
    } else {
      ap = m.detourage.ap * d;
      ae = m.detourage.ae * d;
      const f2 = facteurAmincissement(d, ae);
      if (f2 > 1.01) {
        fz *= f2;
        notes.push(`Passe latérale légère : avance par dent × ${f2.toFixed(2)} (copeau aminci).`);
      }
    }
    let avance = Math.round(rpm * z * fz);
    if (avance > MACHINE.avanceMax) {
      avance = MACHINE.avanceMax;
      fz = avance / (rpm * z);
      notes.push(`Avance limitée à ${MACHINE.avanceMax} mm/min (vitesse max de la machine dans FluidNC).`);
    }
    const plongee = Math.round(avance * 0.3);
    let puissance = ap * ae * avance * m.kc / 6e7;
    const dispo = BROCHE.puissance * rpm / BROCHE.max;
    if (puissance > dispo * MACHINE.margePuissance) {
      const k2 = dispo * MACHINE.margePuissance / puissance;
      ap *= k2;
      puissance *= k2;
      notes.push(`Profondeur de passe réduite pour rester sous ${MACHINE.margePuissance * 100} % de la puissance de la broche à cette vitesse.`);
    }
    if (matiere === "alu" && ap > 1.5 * d) {
      ap = 1.5 * d;
      puissance = ap * ae * avance * m.kc / 6e7;
    }
    return {
      rpm,
      vc,
      fz: Number(fz.toFixed(4)),
      avance,
      plongee,
      ap: Number(ap.toFixed(2)),
      ae: Number(ae.toFixed(2)),
      puissance: Number(puissance.toFixed(2)),
      puissanceDispo: Number(dispo.toFixed(2)),
      couple: Number(couple(rpm).toFixed(2)),
      debitCopeaux: Number((ap * ae * avance / 1e3).toFixed(1)),
      // cm³/min
      conseil: m.conseil,
      notes
    };
  }

  // ../../interface/public/gcode.js
  function nettoyer(texte) {
    return String(texte).split(/\r?\n/).map((l) => l.replace(/\(.*?\)/g, "").replace(/;.*$/, "").trim()).filter((l) => l && l !== "%");
  }
  function numerosFichier(texte) {
    return String(texte).split(/\r?\n/).flatMap((l, i) => nettoyer(l).length ? [i + 1] : []);
  }
  function analyser(texte) {
    return lire(texte, null).segs;
  }
  function lire(texte, machineA) {
    const lignes = nettoyer(texte);
    const numeros = machineA && numerosFichier(texte);
    const segs = [];
    const avis = [];
    const wco2 = machineA?.wco;
    let pos = machineA ? { x: machineA.mpos.x - wco2.x, y: machineA.mpos.y - wco2.y, z: machineA.mpos.z - wco2.z } : { x: 0, y: 0, z: 0 };
    let absolu = true, mode = 0, pouces = false, broche = false, stop = false;
    lignes.forEach((brut, ligne) => {
      if (stop) return;
      const l = brut.toUpperCase();
      const mots = [...l.matchAll(/([A-Z])\s*([-+]?\d*\.?\d+)/g)].map((m) => [m[1], parseFloat(m[2])]);
      const cible = {};
      const arc = {};
      let machine2 = false, nonMouvement = false, retour = false;
      for (const [lettre, v] of mots) {
        if (lettre === "G") {
          if ([0, 1, 2, 3].includes(v)) mode = v;
          else if (v === 90) absolu = true;
          else if (v === 91) absolu = false;
          else if (v === 20) pouces = true;
          else if (v === 21) pouces = false;
          else if (v === 53) machine2 = true;
          else if ([4, 10, 28, 30, 38.2, 38.3, 92].includes(v)) {
            nonMouvement = true;
            if (v === 28 || v === 30) retour = true;
            else if (v !== 4 && machineA) {
              stop = true;
              avis.push(`Ligne ${numeros[ligne]} : G${v} change le zéro ou palpe, la suite n'est pas vérifiée.`);
            }
          } else if ((v === 18 || v === 19) && machineA) avis.push(`Ligne ${numeros[ligne]} : arcs en plan G${v} non gérés.`);
        } else if (lettre === "M") {
          if (v === 3 || v === 4) broche = true;
          else if (v === 5 || v === 2 || v === 30) broche = false;
          else if (v === 6 && machineA) avis.push(`Ligne ${numeros[ligne]} : changement d'outil (M6), tout est vérifié avec l'outil monté maintenant.`);
        } else if ("XYZ".includes(lettre)) cible[lettre.toLowerCase()] = v * (pouces ? 25.4 : 1);
        else if ("IJR".includes(lettre)) arc[lettre] = v * (pouces ? 25.4 : 1);
      }
      if (machineA && retour) {
        const passage = { ...pos }, fin2 = { ...pos };
        for (const [a, v] of Object.entries(cible)) passage[a] = absolu ? v : pos[a] + v;
        Object.assign(fin2, passage);
        for (const a of Object.keys(cible).length ? Object.keys(cible) : ["x", "y", "z"]) fin2[a] = -wco2[a];
        segs.push({ de: pos, a: passage, rapide: true, ligne, broche }, { de: passage, a: fin2, rapide: true, ligne, broche });
        pos = fin2;
        return;
      }
      if (machineA && machine2) for (const a of Object.keys(cible)) cible[a] -= wco2[a];
      if (machine2 && !machineA || nonMouvement || !Object.keys(cible).length) return;
      const fin = { ...pos };
      for (const [a, v] of Object.entries(cible)) fin[a] = absolu || machine2 ? v : pos[a] + v;
      if (mode === 2 || mode === 3) {
        for (const p of pointsArc(pos, fin, arc, mode === 2)) {
          segs.push({ de: pos, a: p, rapide: false, ligne, broche });
          pos = p;
        }
      } else {
        segs.push({ de: pos, a: fin, rapide: mode === 0, ligne, broche });
      }
      pos = fin;
    });
    return { segs, avis };
  }
  function pointsArc(de, a, arc, horaire) {
    let cx, cy;
    if (arc.R !== void 0) {
      const dx = a.x - de.x, dy = a.y - de.y, d = Math.hypot(dx, dy);
      const r2 = Math.abs(arc.R);
      const h = Math.sqrt(Math.max(r2 * r2 - d * d / 4, 0));
      let sens = horaire ? 1 : -1;
      if (arc.R < 0) sens = -sens;
      cx = de.x + dx / 2 + sens * h * dy / d;
      cy = de.y + dy / 2 - sens * h * dx / d;
    } else {
      cx = de.x + (arc.I || 0);
      cy = de.y + (arc.J || 0);
    }
    const r = Math.hypot(de.x - cx, de.y - cy);
    let a0 = Math.atan2(de.y - cy, de.x - cx);
    let a1 = Math.atan2(a.y - cy, a.x - cx);
    let balayage = a1 - a0;
    if (horaire && balayage >= -1e-9) balayage -= 2 * Math.PI;
    if (!horaire && balayage <= 1e-9) balayage += 2 * Math.PI;
    const n = Math.max(4, Math.ceil(Math.abs(balayage) * r / 0.5));
    const pts = [];
    for (let i = 1; i <= n; i++) {
      const t = i / n, ang = a0 + balayage * t;
      pts.push(i === n ? { ...a } : { x: cx + r * Math.cos(ang), y: cy + r * Math.sin(ang), z: de.z + (a.z - de.z) * t });
    }
    return pts;
  }

  // ../../interface/public/machine.js
  var COURSE = { x: [-520, 0], y: [-700, 0], z: [-120, 0] };

  // operations/programme.js
  var Z_VOYAGE = -5;
  var commentaire = (t) => String(t).normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[()]/g, " ").replace(/×/g, "x").replace(/Ø/g, "D").replace(/[^ -~]/g, " ").replace(/ +/g, " ").trim();
  function ecrire(cle, p, outil, { attendre = true } = {}) {
    const op2 = OPERATIONS[cle];
    if (!(p.securite > 0)) throw new Error("Hauteur de sécurité > 0 attendue");
    if (!(p.avance > 0 && p.plongee > 0)) throw new Error("Avances > 0 attendues");
    if (!(p.vitesse >= 6e3 && p.vitesse <= 24e3)) throw new Error("Vitesse broche entre 6000 et 24000 tr/min");
    const { lignes, resume } = op2.generer(p, outil);
    const texte = [
      `(${commentaire(`${op2.nom} : ${resume}`)})`,
      `(Outil : D${outil.diametre} mm)`,
      "G21 G90 G17 G94 G54",
      // la broche ne démarre qu'après le bouton : on est debout devant la machine
      ...attendre ? [`(MSG, Verifie la piece et la fraise D${outil.diametre}, puis appuie sur le bouton bleu)`, "M0"] : [],
      `G53 G0 Z${Z_VOYAGE}`,
      `M3 S${Math.round(p.vitesse)}`,
      "G4 P3",
      ...lignes,
      "M5",
      `G53 G0 Z${Z_VOYAGE}`,
      "M30",
      ""
    ].join("\n");
    return { texte, resume };
  }
  function mesurer(texte, wco2) {
    const segs = analyser(texte).filter((s) => s.de.x !== s.a.x || s.de.y !== s.a.y || s.de.z !== s.a.z);
    const min = { x: Infinity, y: Infinity, z: Infinity }, max = { x: -Infinity, y: -Infinity, z: -Infinity };
    for (const s of segs) for (const a of ["x", "y", "z"]) {
      min[a] = Math.min(min[a], s.a[a]);
      max[a] = Math.max(max[a], s.a[a]);
    }
    const dehors = [];
    if (wco2 && segs.length) for (const a of ["x", "y", "z"]) {
      const [bas, haut] = COURSE[a];
      if (min[a] + wco2[a] < bas - 1e-6) dehors.push({ axe: a.toUpperCase(), sens: "−", de: bas - min[a] - wco2[a] });
      if (max[a] + wco2[a] > haut + 1e-6) dehors.push({ axe: a.toUpperCase(), sens: "+", de: max[a] + wco2[a] - haut });
    }
    return { segs, min, max, dehors };
  }

  // operations/operations.js
  var $ = (id) => document.getElementById(id);
  var numero = 0;
  var attentes = /* @__PURE__ */ new Map();
  function appeler(method, params = {}) {
    return new Promise((ok, ko) => {
      const id = String(++numero);
      attentes.set(id, { ok, ko });
      parent.postMessage({ type: "fluid-request", id, method, params }, "*");
    });
  }
  window.addEventListener("message", (e) => {
    if (e.source !== parent) return;
    if (e.data?.type === "fluid-response") {
      const a = attentes.get(e.data.id);
      attentes.delete(e.data.id);
      if (e.data.error) a?.ko(new Error(e.data.error));
      else a?.ok(e.data.result);
    } else if (e.data?.type === "fluid-event" && e.data.event === "status") recevoir(e.data.data);
  });
  var reglages = { operation: "surfacage", outil: { diametre: 6, dents: 2, matiere: "mdf" }, valeurs: {}, attendre: true };
  var CLES_COUPE = ["profondeur", "passe", "recouvrement", "surepaisseur", "debourrage", "approche", "securite", "vitesse", "avance", "plongee"];
  var machine = null;
  var programme = null;
  var ouvert = null;
  var envoi = false;
  var op = () => OPERATIONS[reglages.operation];
  var valeurs = () => reglages.valeurs[reglages.operation] ??= {};
  var valeur = (c) => valeurs()[c.cle] ?? c.defaut;
  var visible = (c) => !c.si || c.si.split(" ").includes(valeurs().motif ?? op().champs.find((x) => x.cle === "motif")?.defaut);
  var minuterie = null;
  function enregistrer() {
    clearTimeout(minuterie);
    minuterie = setTimeout(() => appeler("setLocalState", { data: reglages }).catch(() => {
    }), 300);
  }
  function champ(c) {
    const label = document.createElement("label");
    label.append(c.label + (c.unite ? ` (${c.unite})` : ""));
    let entree;
    if (c.choix) {
      entree = document.createElement("select");
      entree.append(...Object.entries(c.choix).map(([v, t]) => new Option(t, v)));
    } else entree = Object.assign(document.createElement("input"), c.texte ? { type: "text" } : { type: "number", step: "any" });
    if (c.choix || c.texte) label.className = "large";
    entree.value = valeur(c);
    entree.oninput = () => {
      valeurs()[c.cle] = c.choix || c.texte ? entree.value : entree.valueAsNumber;
      if (c.cle === "motif") dessinerFormulaire();
      maj();
    };
    label.append(entree);
    return label;
  }
  function dessinerFormulaire() {
    const champs = op().champs.filter(visible);
    const coupe = (c) => CLES_COUPE.includes(c.cle);
    const focus = document.activeElement?.closest("#forme") && "motif";
    $("forme").replaceChildren(...champs.filter((c) => !coupe(c)).map(champ));
    $("coupe").replaceChildren(...champs.filter(coupe).map(champ));
    $("aide").textContent = op().aide;
    if (focus) $("forme").querySelector("select")?.focus();
  }
  var occupee = () => Boolean(machine?.sdFilename) || !/^(Idle|Alarm)/.test(machine?.state ?? "");
  var wco = () => machine && !/^(Unknown|Alarm)/.test(machine.state) ? { x: machine.mpos.x - machine.wpos.x, y: machine.mpos.y - machine.wpos.y, z: machine.mpos.z - machine.wpos.z } : null;
  function calculerProgramme() {
    const p = {};
    for (const c of op().champs) {
      p[c.cle] = valeur(c);
      if (visible(c) && !c.choix && !c.texte && !Number.isFinite(p[c.cle])) throw new Error(`Nombre manquant : ${c.label}`);
    }
    for (const c of ["nx", "ny", "n"]) if (c in p && !(Number.isInteger(p[c]) && p[c] >= 1 && p[c] <= 500)) throw new Error("Nombre de trous : un entier entre 1 et 500");
    if ("recouvrement" in p && !(p.recouvrement >= 5 && p.recouvrement <= 100)) throw new Error("Pas latéral entre 5 et 100 % du diamètre");
    if ("passe" in p && !(p.passe >= 0.01)) throw new Error("Passe max : au moins 0,01 mm");
    if (!(reglages.outil.diametre > 0)) throw new Error("Diamètre de la fraise manquant");
    return ecrire(reglages.operation, p, { diametre: reglages.outil.diametre }, { attendre: reglages.attendre });
  }
  var svg = (nom, attributs) => {
    const e = document.createElementNS("http://www.w3.org/2000/svg", nom);
    for (const [k, v] of Object.entries(attributs)) e.setAttribute(k, v);
    return e;
  };
  function dessinerApercu({ segs, min, max }) {
    const x0 = Math.min(min.x, 0), x1 = Math.max(max.x, 0), y0 = Math.min(min.y, 0), y1 = Math.max(max.y, 0);
    const marge = Math.max(x1 - x0, y1 - y0, 10) * 0.06, axe = marge * 2;
    const chemin = (rapide) => {
      let d = "", x, y;
      for (const s of segs) {
        if (s.rapide !== rapide) continue;
        if (s.de.x !== x || s.de.y !== y) d += `M${s.de.x.toFixed(3)} ${(-s.de.y).toFixed(3)}`;
        d += `L${s.a.x.toFixed(3)} ${(-s.a.y).toFixed(3)}`;
        x = s.a.x;
        y = s.a.y;
      }
      return d;
    };
    $("apercu").setAttribute("viewBox", `${x0 - marge} ${-y1 - marge} ${x1 - x0 + 2 * marge} ${y1 - y0 + 2 * marge}`);
    $("apercu").replaceChildren(
      svg("path", { class: "rapide", d: chemin(true) }),
      svg("path", { class: "coupe", d: chemin(false) }),
      svg("path", { class: "axeX", d: `M0 0H${axe}` }),
      svg("path", { class: "axeY", d: `M0 0V${-axe}` })
    );
  }
  function dire(texte, classe = "") {
    $("etat").className = classe;
    $("etat").textContent = texte;
  }
  function maj() {
    enregistrer();
    try {
      programme = calculerProgramme();
    } catch (e) {
      programme = null;
      $("apercu").replaceChildren();
      dire(e.message, "erreur");
      $("voir").disabled = true;
      return;
    }
    mesure = null;
    dessinerApercu(mesurer(programme.texte, null));
    majEtat();
  }
  var mesure = null;
  function majEtat() {
    $("voir").disabled = envoi || !programme || !machine || occupee();
    if (!programme || envoi) return;
    const w = wco(), cle = JSON.stringify(w);
    if (mesure?.cle !== cle) mesure = { cle, dehors: mesurer(programme.texte, w).dehors };
    if (mesure.dehors.length) dire(`Sort de la course : ${mesure.dehors.map((d) => `${d.axe}${d.sens} de ${d.de.toFixed(1)} mm`).join(", ")}. Déplace le zéro pièce ou change les cotes.`, "attention");
    else if (ouvert === programme.texte) dire(occupee() ? "Programme en cours." : "Ouvert à droite. Vérifie le parcours, puis « Démarrer ».");
    else if (!machine || machine.state === "Unknown") dire("Pas de liaison avec la machine.", "attention");
    else if (occupee()) dire("Attends la fin du mouvement pour enregistrer.");
    else if (!w) dire(`${programme.resume}. Course pas contrôlée : fais « Origine » d’abord.`, "attention");
    else if (reglages.operation === "texte" && reglages.outil.diametre > (valeurs().hauteur ?? 8) / 5) dire("Lettres illisibles avec une fraise plate de ce diamètre. Prends une fraise en V, ou des lettres plus hautes.", "attention");
    else dire(programme.resume);
  }
  function recevoir(s) {
    machine = s;
    majEtat();
  }
  async function voir() {
    const { texte } = programme;
    const chemin = `/sd/op_${reglages.operation.toLowerCase()}.nc`;
    envoi = true;
    majEtat();
    dire("Enregistrement sur la carte SD…");
    try {
      await appeler("writeFile", { path: chemin, content: texte, fs: "sd" });
      await appeler("openFile", { path: chemin });
      ouvert = texte;
      envoi = false;
      majEtat();
    } catch (e) {
      envoi = false;
      majEtat();
      dire(`Pas enregistré : ${e.message}`, "erreur");
    }
  }
  function proposer() {
    const o = reglages.outil;
    const fine = ["texte", "chanfrein", "filetage"].includes(reglages.operation);
    const r = calculer({ diametre: o.diametre, dents: o.dents, matiere: o.matiere, passe: ["surfacage", "contour"].includes(reglages.operation) ? "detourage" : "rainure" });
    if (!r) return;
    Object.assign(valeurs(), { vitesse: r.rpm, avance: r.avance, plongee: r.plongee });
    const passe = op().champs.find((c) => c.cle === "passe");
    if (passe && !fine) valeurs().passe = Math.min(valeur(passe) || r.ap, r.ap);
    $("conseil").hidden = false;
    $("conseil").textContent = [`Point de départ prudent : ${r.rpm} tr/min, ${r.avance} mm/min${fine ? "" : `, passe de ${r.ap} mm au plus`}.`, r.conseil, ...r.notes].join(" ");
    dessinerFormulaire();
    maj();
  }
  async function demarrer() {
    const garde = await appeler("getLocalState").catch(() => null);
    if (garde) {
      Object.assign(reglages.outil, garde.outil);
      reglages.valeurs = garde.valeurs ?? {};
      reglages.attendre = garde.attendre ?? true;
      if (OPERATIONS[garde.operation]) reglages.operation = garde.operation;
    }
    $("operation").append(...Object.entries(OPERATIONS).map(([cle, o]) => new Option(o.nom, cle)));
    $("operation").value = reglages.operation;
    $("operation").onchange = () => {
      reglages.operation = $("operation").value;
      $("conseil").hidden = true;
      dessinerFormulaire();
      maj();
    };
    $("outil").querySelector("select").append(...Object.entries(MATIERES).map(([cle, m]) => new Option(m.nom, cle)));
    for (const e of $("outil").querySelectorAll("[data-cle]")) {
      e.value = reglages.outil[e.dataset.cle];
      e.oninput = () => {
        reglages.outil[e.dataset.cle] = e.type === "number" ? e.valueAsNumber : e.value;
        $("conseil").hidden = true;
        maj();
      };
    }
    $("calculer").onclick = proposer;
    $("attendre").checked = reglages.attendre;
    $("attendre").onchange = () => {
      reglages.attendre = $("attendre").checked;
      maj();
    };
    $("voir").onclick = voir;
    dessinerFormulaire();
    maj();
    recevoir(await appeler("getStatus").catch(() => null));
    await appeler("subscribe", { event: "status" }).catch(() => {
    });
  }
  demarrer();
})();
