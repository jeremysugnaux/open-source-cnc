partdown 2
assembly "Porte-feutre à ressort" {
  param feutre: length = 12 in 8..18 "Diamètre du feutre"
  param ressort_d: length = 4.5 in 3..8 "Diamètre extérieur du ressort"
  param ressort_libre: length = 25 in 18..40 "Longueur du ressort au repos"
  param precharge: length = 4 in 1..6 "Précharge du ressort"
  param course: length = 10 in 4..15 "Course du feutre"
  param descente: length = 92 in 75..115 "Descente sous la plaque MP-014"
  param jeu: length = 0.2 in 0.1..0.4 "Jeu de glissement par côté"

  use corps = part("corps.part", feutre: feutre, ressort_d: ressort_d, ressort_libre: ressort_libre, precharge: precharge, course: course, jeu: jeu, descente: descente)
  use coulisseau = part("coulisseau.part", feutre: feutre, ressort_d: ressort_d, ressort_libre: ressort_libre, precharge: precharge, course: course, jeu: jeu)
  use chapeau = part("chapeau.part", feutre: feutre, ressort_d: ressort_d, ressort_libre: ressort_libre, precharge: precharge, course: course, jeu: jeu)
  use feutre_monte = part("feutre.part", feutre: feutre)
  use ressort = part("ressort.part", d: ressort_d, l: ressort_libre - precharge)
  use mp014 = part("plaque_mp014.part")

  joint coulisse = prismatic(corps.axe_feutre, coulisseau.axe_feutre, same_way: true, limit: 0..corps.course_utile, at: 0)
  joint fermeture = fixed(corps.haut, chapeau.dessous, same_way: true)
  joint serrage = fixed(coulisseau.axe_feutre, feutre_monte.cale, same_way: true)
  joint appui = fixed(corps.ressort_droit, ressort.bas, same_way: true)
  joint montage = fixed(corps.dos_mp014, mp014.bas, same_way: true)
}
