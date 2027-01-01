// Le simulateur de l'interface maison ne connaît pas toutes les questions que pose FigUI (réglages,
// démarrage, origines). On y répond ici, avec les vraies courses de notre machine.
// Sur la vraie machine, ce fichier ne sert pas : c'est FluidNC qui répond.

import { COURSE } from '../../interface/public/machine.js';

const RAPIDE = { x: 5000, y: 5000, z: 3000 };          // mm/min
const ACCELERATION = { x: 200, y: 200, z: 100 };        // mm/s²
const PAS_PAR_MM = 320;                                 // iCL57 1600 pas/tour, vis au pas de 5 mm
const BROCHE_MAX = 24000;
const AXES = ['x', 'y', 'z'];
const course = (a) => COURSE[a][1] - COURSE[a][0];

const reglage = (P, V, T = 'R') => ({ F: 'tree', P, H: P, T, V: String(V), M: '0', S: '100000' });
const ouiNon = (P, V) => ({ ...reglage(P, V ? 1 : 0, 'B'), O: [{ False: 0 }, { True: 1 }] });

function esp400() {
  const liste = AXES.flatMap((a) => [
    reglage(`/axes/${a}/steps_per_mm`, PAS_PAR_MM),
    reglage(`/axes/${a}/max_rate_mm_per_min`, RAPIDE[a]),
    reglage(`/axes/${a}/acceleration_mm_per_sec2`, ACCELERATION[a]),
    reglage(`/axes/${a}/max_travel_mm`, course(a)),
    ouiNon(`/axes/${a}/soft_limits`, !process.env.SIM_SANS_ORIGINE),
    ...(process.env.SIM_SANS_ORIGINE ? [] : [
      ouiNon(`/axes/${a}/homing/positive_direction`, true),
      reglage(`/axes/${a}/homing/mpos_mm`, COURSE[a][1]),
    ]),
  ]);
  return JSON.stringify({ EEPROM: liste });
}

function dollars() {
  const lignes = ['$13=0', `$30=${BROCHE_MAX}`, '$32=0'];
  AXES.forEach((a, i) => lignes.push(`$10${i}=${PAS_PAR_MM}.000`));
  AXES.forEach((a, i) => lignes.push(`$11${i}=${RAPIDE[a]}.000`));
  AXES.forEach((a, i) => lignes.push(`$12${i}=${ACCELERATION[a]}.000`));
  AXES.forEach((a, i) => lignes.push(`$13${i}=${course(a)}.000`));
  return lignes;
}

// Lignes de réponse (sans le « ok »), ou null si c'est au simulateur de répondre
export function reponseSimulateur(ligne, etat) {
  const l = ligne.toUpperCase();
  if (l === '$$') return dollars();
  if (l === '$SS') return ['[MSG:INFO: FluidNC v3.9 (simulateur)]', '[MSG:INFO: Mist coolant gpio.1]', '[MSG:INFO: Flood coolant gpio.2]', '[MSG:INFO: Probe Pin: gpio.3]'];
  if (l === '$A') return etat === 'Alarm' ? ['Active alarm: 14 (Unhomed)'] : [];
  if (l.startsWith('[ESP400]')) return [esp400()];
  if (l.startsWith('[ESP')) return ['[MSG:WARN: Pas de réglages à enregistrer dans le simulateur]'];
  return null;
}
