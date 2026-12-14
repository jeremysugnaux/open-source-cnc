'use strict';
/*
 * Simulateur FluidNC / Grbl 1.1 très simple, pour tester une interface (CNCjs) sans machine.
 *
 * Ce qu'il fait :
 *  - répond comme FluidNC : bannière, ok / error:N, rapports d'état <Idle|MPos:...>, $$, $#, $G, $I, $X, $H, $J=...
 *  - "déplace" une machine virtuelle de 700 x 520 x 100 mm (courses de la CNC du projet) en temps réel
 *  - G0 / G1 / G2 / G3 (plan XY, XZ, YZ), G4, G10 L2/L20, G20/G21, G28/G30, G38.x (palpage Z), G53, G54-G59,
 *    G90/G91, G92, G43.1/G49, M3/M4/M5, M7/M8/M9, M0/M2/M30, F, S, T, M6
 *  - temps réel : ? ! ~ Ctrl-X, annulation de jog 0x85, surcharges avance / rapide / broche (0x90-0x9D)
 *
 * Ce qu'il ne fait pas : physique réelle (accélérations), fins de course, VFD, carte SD réelle.
 * Rien ici ne parle à une vraie machine.
 */

const { EventEmitter } = require('events');

const AXES = ['X', 'Y', 'Z'];
const PLANNER_SIZE = 16; // blocs dans le planificateur, comme Grbl
const TICK_MS = 20;

const DEFAULTS = {
  travel: { X: [0, 700], Y: [0, 520], Z: [-100, 0] }, // courses machine (MPos)
  maxRate: { X: 5000, Y: 5000, Z: 2000 }, // mm/min en G0
  probeZ: -60, // hauteur machine où le palpeur "touche" (dessus de la pièce virtuelle + touchplate)
  startInAlarm: false, // true = comme une machine avec prise d'origine obligatoire
  version: 'FluidNC v3.9.5 (simulateur)',
};

const fmt = (n) => (Math.abs(n) < 0.0005 ? 0 : n).toFixed(3);
const v3 = (a) => a.map(fmt).join(',');
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

class FluidNCSim extends EventEmitter {
  constructor(options = {}) {
    super();
    this.opt = { ...DEFAULTS, ...options };
    this.inputLine = '';
    this.pending = []; // lignes reçues pas encore acceptées (planificateur plein)
    this.timer = null;
    this.hardReset(true);
  }

  // ---------- cycle de vie ----------
  start() {
    if (this.timer) return;
    this.timer = setInterval(() => this.tick(TICK_MS / 1000), TICK_MS);
    setTimeout(() => this.banner(), 300);
  }

  stop() {
    clearInterval(this.timer);
    this.timer = null;
  }

  hardReset(first = false) {
    this.mpos = first ? [0, 0, 0] : this.mpos;
    this.state = this.opt.startInAlarm ? 'Alarm' : 'Idle';
    this.homed = false;
    this.offsets = Array.from({ length: 6 }, () => [0, 0, 0]); // G54..G59
    this.g28 = [0, 0, 0];
    this.g30 = [0, 0, 0];
    this.prb = [0, 0, 0];
    this.prbOk = 0;
    this.ov = { feed: 100, rapid: 100, spindle: 100 };
    this.settings = {
      '$0': 10, '$1': 25, '$2': 0, '$3': 0, '$4': 0, '$5': 0, '$6': 0, '$10': 1, '$11': 0.01, '$12': 0.002,
      '$13': 0, '$20': 0, '$21': 0, '$22': 1, '$23': 0, '$24': 100, '$25': 3000, '$26': 250, '$27': 2,
      '$30': 24000, '$31': 0, '$32': 0,
      '$100': 200, '$101': 200, '$102': 400,
      '$110': this.opt.maxRate.X, '$111': this.opt.maxRate.Y, '$112': this.opt.maxRate.Z,
      '$120': 500, '$121': 500, '$122': 300,
      '$130': this.opt.travel.X[1] - this.opt.travel.X[0],
      '$131': this.opt.travel.Y[1] - this.opt.travel.Y[0],
      '$132': this.opt.travel.Z[1] - this.opt.travel.Z[0],
    };
    this.softReset();
  }

  softReset() {
    this.modal = {
      motion: 'G0', wcs: 0, plane: 'G17', units: 'G21', distance: 'G90', feedMode: 'G94',
      spindle: 'M5', coolant: 'M9', tool: 0, feed: 0, speed: 0,
    };
    this.g92 = [0, 0, 0];
    this.tlo = 0;
    this.planner = [];
    this.pending = [];
    this.current = null;
    this.hold = false;
    this.checkMode = false;
    this.spindleOn = false;
    this.spindleDir = 'M3';
    this.coolant = { flood: false, mist: false };
    this.curFeed = 0;
  }

  // ---------- sortie ----------
  send(line) {
    this.emit('data', Buffer.from(line + '\r\n'));
  }

  banner() {
    this.send('');
    this.send(`Grbl 3.9 [${this.opt.version} '$' for help]`);
    this.send('[MSG:INFO: Simulateur FluidNC - aucune machine reelle]');
    if (this.state === 'Alarm') this.send("[MSG:'$H'|'$X' to unlock]");
  }

  // ---------- entrée ----------
  write(buf) {
    for (const byte of Buffer.from(buf)) {
      if (this.realtime(byte)) continue;
      const ch = String.fromCharCode(byte);
      if (ch === '\n' || ch === '\r') {
        const line = this.inputLine.trim();
        this.inputLine = '';
        if (line.length) {
          this.pending.push(line);
          this.processPending();
        }
      } else if (byte >= 0x20 && byte < 0x7f) {
        this.inputLine += ch;
      }
    }
  }

  realtime(b) {
    const o = this.ov;
    switch (b) {
      case 0x3f: this.statusReport(); return true; // ?
      case 0x21: // !
        if (this.state === 'Jog') { this.cancelJog(); return true; }
        if (this.state === 'Run' || (this.state === 'Idle' && this.planner.length)) {
          this.hold = true; this.state = 'Hold';
        }
        return true;
      case 0x7e: // ~
        if (this.state === 'Hold') {
          this.hold = false;
          this.state = this.planner.length || this.current ? 'Run' : 'Idle';
        }
        return true;
      case 0x18: { // Ctrl-X
        const moving = (this.state === 'Run' || this.state === 'Jog' || this.state === 'Home') && !!this.current;
        this.softReset();
        if (moving) {
          this.send('ALARM:3');
          this.state = 'Alarm';
          this.homed = false;
        } else if (this.state !== 'Alarm') {
          this.state = 'Idle';
        }
        this.inputLine = '';
        this.banner();
        return true;
      }
      case 0x85: if (this.state === 'Jog') this.cancelJog(); return true;
      case 0x90: o.feed = 100; return true;
      case 0x91: o.feed = clamp(o.feed + 10, 10, 200); return true;
      case 0x92: o.feed = clamp(o.feed - 10, 10, 200); return true;
      case 0x93: o.feed = clamp(o.feed + 1, 10, 200); return true;
      case 0x94: o.feed = clamp(o.feed - 1, 10, 200); return true;
      case 0x95: o.rapid = 100; return true;
      case 0x96: o.rapid = 50; return true;
      case 0x97: o.rapid = 25; return true;
      case 0x99: o.spindle = 100; return true;
      case 0x9a: o.spindle = clamp(o.spindle + 10, 10, 200); return true;
      case 0x9b: o.spindle = clamp(o.spindle - 10, 10, 200); return true;
      case 0x9c: o.spindle = clamp(o.spindle + 1, 10, 200); return true;
      case 0x9d: o.spindle = clamp(o.spindle - 1, 10, 200); return true;
      case 0x9e: if (this.state === 'Hold') this.spindleOn = !this.spindleOn; return true;
      case 0xa0: this.coolant.flood = !this.coolant.flood; return true;
      case 0xa1: this.coolant.mist = !this.coolant.mist; return true;
      default: return b >= 0x80; // autres octets temps réel ignorés
    }
  }

  cancelJog() {
    this.planner = this.planner.filter((bl) => !bl.jog);
    if (this.current && this.current.jog) this.current = null;
    this.hold = false;
    this.state = this.planner.length ? 'Run' : 'Idle';
  }

  processPending() {
    while (this.pending.length) {
      if (this.planner.length >= PLANNER_SIZE) return; // on répondra "ok" quand il y aura de la place
      if (this.state === 'Home') return;
      const line = this.pending.shift();
      let result;
      try {
        result = this.executeLine(line);
      } catch (e) {
        result = 'error:' + (e.code || 20);
      }
      if (result !== null) this.send(result || 'ok');
    }
  }

  // ---------- positions ----------
  wco() {
    const o = this.offsets[this.modal.wcs];
    return [o[0] + this.g92[0], o[1] + this.g92[1], o[2] + this.g92[2] + this.tlo];
  }

  plannedEnd() {
    if (this.planner.length) {
      for (let i = this.planner.length - 1; i >= 0; i--) if (this.planner[i].target) return this.planner[i].target.slice();
    }
    if (this.current && this.current.target) return this.current.target.slice();
    return this.mpos.slice();
  }

  statusReport() {
    let st = this.state;
    if (st === 'Hold') st = 'Hold:0';
    if (this.checkMode && st === 'Idle') st = 'Check';
    const sp = this.spindleOn ? Math.round(this.modal.speed * this.ov.spindle / 100) : 0;
    let acc = '';
    if (this.spindleOn) acc += this.spindleDir === 'M4' ? 'C' : 'S';
    if (this.coolant.flood) acc += 'F';
    if (this.coolant.mist) acc += 'M';
    const parts = [
      st,
      'MPos:' + v3(this.mpos),
      `FS:${Math.round(this.curFeed)},${sp}`,
      'WCO:' + v3(this.wco()),
      `Ov:${this.ov.feed},${this.ov.rapid},${this.ov.spindle}`,
    ];
    if (acc) parts.push('A:' + acc);
    this.send('<' + parts.join('|') + '>');
  }

  // ---------- commandes $ ----------
  dollar(line) {
    const up = line.toUpperCase();
    if (up === '$') { this.send('[HLP:$$ $+ $# $S $L $G $I $N $x=val $Nx=line $J=line $SLP $C $X $H $F ~ ! ? ctrl-x]'); return ''; }
    if (up === '$$') {
      Object.entries(this.settings).forEach(([k, v]) => this.send(`${k}=${v}`));
      return '';
    }
    if (up === '$#') {
      ['G54', 'G55', 'G56', 'G57', 'G58', 'G59'].forEach((n, i) => this.send(`[${n}:${v3(this.offsets[i])}]`));
      this.send(`[G28:${v3(this.g28)}]`);
      this.send(`[G30:${v3(this.g30)}]`);
      this.send(`[G92:${v3(this.g92)}]`);
      this.send(`[TLO:${fmt(this.tlo)}]`);
      this.send(`[PRB:${v3(this.prb)}:${this.prbOk}]`);
      return '';
    }
    if (up === '$G') {
      const m = this.modal;
      this.send(`[GC:${m.motion} G${54 + m.wcs} ${m.plane} ${m.units} ${m.distance} ${m.feedMode} ${m.spindle} ${m.coolant} T${m.tool} F${m.feed} S${m.speed}]`);
      return '';
    }
    if (up === '$I') { this.send(`[VER:3.9 ${this.opt.version}:]`); this.send('[OPT:PHSW]'); return ''; }
    if (up === '$N') { this.send('$N0='); this.send('$N1='); return ''; }
    if (up === '$X') {
      if (this.state === 'Alarm') { this.state = 'Idle'; this.send('[MSG:Caution: Unlocked]'); }
      return '';
    }
    if (up === '$C') {
      if (this.state !== 'Idle' && this.state !== 'Alarm') return 'error:8';
      this.checkMode = !this.checkMode;
      this.send(this.checkMode ? '[MSG:Enabled]' : '[MSG:Disabled]');
      return '';
    }
    if (up === '$H' || up === '$HX' || up === '$HY' || up === '$HZ') {
      if (this.state !== 'Idle' && this.state !== 'Alarm') return 'error:8';
      this.startHoming(up.length === 3 ? up[2] : null);
      return null; // "ok" envoyé à la fin de la prise d'origine
    }
    if (up.startsWith('$J=')) return this.gcode(line.slice(3), { jog: true });
    if (up === '$SD/LIST') {
      this.send('[FILE:/exemple_simulateur.nc|SIZE:1024]');
      return '';
    }
    if (up.startsWith('$SD/') || up.startsWith('$LOCALFS/')) return '';
    if (up === '$SS' || up === '$SYSTEM/STATS') { this.send('[MSG:INFO: Simulateur]'); return ''; }
    const m = up.match(/^\$(\d+)=(-?[\d.]+)$/);
    if (m) { this.settings['$' + m[1]] = Number(m[2]); return ''; }
    if (up.includes('=')) return ''; // réglages FluidNC du type $Report/Interval=200 : acceptés
    if (/^\$[A-Z/]+$/.test(up)) return ''; // $Sta, $Config/Dump... : on fait comme si
    return 'error:3';
  }

  startHoming(axis) {
    this.state = 'Home';
    this.softReset();
    this.state = 'Home';
    const target = this.mpos.slice();
    const home = [this.opt.travel.X[0], this.opt.travel.Y[0], this.opt.travel.Z[1]];
    AXES.forEach((a, i) => { if (!axis || axis === a) target[i] = home[i]; });
    // Z d'abord, puis XY, comme FluidNC
    const zFirst = this.mpos.slice(); zFirst[2] = target[2];
    this.planner.push({ target: zFirst, feed: 1500, homing: true });
    this.planner.push({ target, feed: 3000, homing: true, last: true });
  }

  // ---------- G-code ----------
  executeLine(raw) {
    let line = raw.replace(/\(.*?\)/g, '').replace(/;.*$/, '').trim();
    if (!line) return '';
    if (line.startsWith('$')) return this.dollar(line);
    if (this.state === 'Alarm') return 'error:9';
    if (this.state === 'Jog') return 'error:8';
    return this.gcode(line, { jog: false });
  }

  gcode(line, { jog }) {
    const words = [];
    const clean = line.toUpperCase().replace(/\s+/g, '').replace(/^N\d+/, '');
    const re = /([A-Z])([-+]?\d*\.?\d*)/g;
    let mm;
    while ((mm = re.exec(clean))) {
      if (mm[2] === '' || mm[2] === '.') { const e = new Error(); e.code = 2; throw e; }
      words.push([mm[1], Number(mm[2])]);
    }
    if (jog && this.state !== 'Idle' && this.state !== 'Jog') return 'error:8';

    const m = this.modal;
    const val = {};
    let nonModal = null;
    let motion = jog ? 'G1' : null;
    let distance = m.distance;
    let units = m.units;
    let g53 = false;
    let probe = null;
    const mCodes = [];
    for (const [L, n] of words) {
      if (L === 'G') {
        const g = Math.round(n * 10) / 10;
        if ([0, 1, 2, 3].includes(g)) motion = 'G' + g;
        else if ([38.2, 38.3, 38.4, 38.5].includes(g)) { motion = 'G38'; probe = g; }
        else if (g === 80) motion = 'G80';
        else if (g === 90 || g === 91) distance = 'G' + g;
        else if (g === 20 || g === 21) units = 'G' + g;
        else if (g === 17 || g === 18 || g === 19) { if (!jog) m.plane = 'G' + g; }
        else if (g >= 54 && g <= 59) { if (!jog) m.wcs = g - 54; }
        else if (g === 53) g53 = true;
        else if (g === 93 || g === 94) { if (!jog) m.feedMode = 'G' + g; }
        else if ([4, 10, 28, 28.1, 30, 30.1, 92, 92.1, 43.1, 49].includes(g)) nonModal = g;
        else if (g === 40 || g === 61 || g === 64) { /* accepté, sans effet */ }
        else { const e = new Error(); e.code = 20; throw e; }
      } else if (L === 'M') {
        if (jog) { const e = new Error(); e.code = 20; throw e; }
        mCodes.push(n);
      } else {
        val[L] = n;
      }
    }
    if (!jog) { m.distance = distance; m.units = units; }
    const k = units === 'G20' ? 25.4 : 1;
    if (val.F !== undefined) { if (!jog) m.feed = val.F; }
    if (val.S !== undefined) m.speed = val.S;
    if (val.T !== undefined) m.tool = val.T;
    const feed = (val.F !== undefined ? val.F : m.feed) * k;
    if (jog && val.F === undefined) { const e = new Error(); e.code = 22; throw e; }

    // M-codes (appliqués dans l'ordre du planificateur)
    for (const n of mCodes) {
      if (n === 3 || n === 4) { m.spindle = 'M' + n; this.queueAction({ spindle: 'M' + n }); }
      else if (n === 5) { m.spindle = 'M5'; this.queueAction({ spindle: 'M5' }); }
      else if (n === 7) { m.coolant = 'M7'; this.queueAction({ mist: true }); }
      else if (n === 8) { m.coolant = 'M8'; this.queueAction({ flood: true }); }
      else if (n === 9) { m.coolant = 'M9'; this.queueAction({ mist: false, flood: false }); }
      else if (n === 0 || n === 1) this.queueAction({ pause: true });
      else if (n === 2 || n === 30) { this.queueAction({ end: true }); }
      else if (n === 6) { /* changement d'outil : accepté */ }
      else { const e = new Error(); e.code = 20; throw e; }
    }

    const wco = this.wco();
    const start = this.plannedEnd();
    const has = AXES.some((a) => val[a] !== undefined);
    const targetFrom = (base) => AXES.map((a, i) => {
      if (val[a] === undefined) return base[i];
      const v = val[a] * k;
      if (g53) return v;
      return distance === 'G91' ? base[i] + v : v + wco[i];
    });

    // Non modaux
    if (nonModal !== null) {
      const p = val.P !== undefined ? Math.round(val.P) : 0;
      switch (nonModal) {
        case 4: this.queueAction({ dwell: (val.P || 0) }); return '';
        case 10: {
          const idx = p === 0 ? m.wcs : p - 1;
          if (idx < 0 || idx > 5) { const e = new Error(); e.code = 29; throw e; }
          const L = val.L;
          AXES.forEach((a, i) => {
            if (val[a] === undefined) return;
            if (L === 2) this.offsets[idx][i] = val[a] * k;
            else if (L === 20) this.offsets[idx][i] = start[i] - this.g92[i] - (i === 2 ? this.tlo : 0) - val[a] * k;
          });
          return '';
        }
        case 28: case 30: {
          const stored = nonModal === 28 ? this.g28 : this.g30;
          if (has) this.queueMove(targetFrom(start), Infinity, false);
          this.queueMove(stored.slice(), Infinity, false);
          return '';
        }
        case 28.1: this.g28 = start.slice(); return '';
        case 30.1: this.g30 = start.slice(); return '';
        case 92:
          AXES.forEach((a, i) => {
            if (val[a] !== undefined) this.g92[i] = start[i] - this.offsets[m.wcs][i] - (i === 2 ? this.tlo : 0) - val[a] * k;
          });
          return '';
        case 92.1: this.g92 = [0, 0, 0]; return '';
        case 43.1: if (val.Z !== undefined) this.tlo = val.Z * k; return '';
        case 49: this.tlo = 0; return '';
        default: return '';
      }
    }

    if (motion && !jog && motion !== 'G38') m.motion = motion;
    const mot = motion || m.motion;
    if (!has) return '';
    const target = targetFrom(start);

    if (jog || this.homed) {
      for (let i = 0; i < 3; i++) {
        const [lo, hi] = this.opt.travel[AXES[i]];
        if (target[i] < lo - 1e-6 || target[i] > hi + 1e-6) {
          if (jog) return 'error:15';
          this.send('ALARM:2');
          this.softReset();
          this.state = 'Alarm';
          return 'error:9';
        }
      }
    }

    if (mot === 'G38') {
      this.planner.push({ target, feed, probe, start: start.slice() });
      if (this.state === 'Idle') this.state = 'Run';
      return '';
    }
    if (mot === 'G0') { this.queueMove(target, Infinity, jog); return ''; }
    if (mot === 'G1') {
      if (!feed) { const e = new Error(); e.code = 22; throw e; }
      this.queueMove(target, feed, jog);
      return '';
    }
    if (mot === 'G2' || mot === 'G3') {
      if (!feed) { const e = new Error(); e.code = 22; throw e; }
      this.queueArc(start, target, val, k, mot === 'G2', feed);
      return '';
    }
    return '';
  }

  queueAction(action) {
    this.planner.push({ action });
    if (this.state === 'Idle' && !this.checkMode) this.state = 'Run';
  }

  queueMove(target, feed, jog) {
    if (this.checkMode) return;
    this.planner.push({ target, feed, jog });
    if (this.state === 'Idle') this.state = jog ? 'Jog' : 'Run';
  }

  queueArc(start, end, val, k, cw, feed) {
    // plan de l'arc
    const pl = this.modal.plane;
    const [a0, a1, lin] = pl === 'G17' ? [0, 1, 2] : pl === 'G18' ? [2, 0, 1] : [1, 2, 0];
    const offKeys = ['I', 'J', 'K'];
    let cx; let cy;
    const dx = end[a0] - start[a0];
    const dy = end[a1] - start[a1];
    if (val.R !== undefined) {
      let r = val.R * k;
      const d2 = dx * dx + dy * dy;
      let h = 4 * r * r - d2;
      if (h < 0) h = 0;
      let hx = -Math.sqrt(h) / Math.sqrt(d2 || 1);
      if (!cw) hx = -hx;
      if (r < 0) { hx = -hx; r = -r; }
      cx = start[a0] + 0.5 * (dx - dy * hx);
      cy = start[a1] + 0.5 * (dy + dx * hx);
    } else {
      cx = start[a0] + (val[offKeys[a0]] || 0) * k;
      cy = start[a1] + (val[offKeys[a1]] || 0) * k;
    }
    const r = Math.hypot(start[a0] - cx, start[a1] - cy);
    let t0 = Math.atan2(start[a1] - cy, start[a0] - cx);
    let t1 = Math.atan2(end[a1] - cy, end[a0] - cx);
    let sweep = t1 - t0;
    if (cw && sweep >= -1e-9) sweep -= 2 * Math.PI;
    if (!cw && sweep <= 1e-9) sweep += 2 * Math.PI;
    const segs = Math.max(1, Math.ceil(Math.abs(sweep) * r / 1.0)); // ~1 mm par segment
    for (let s = 1; s <= segs; s++) {
      const f = s / segs;
      const t = t0 + sweep * f;
      const p = start.slice();
      p[a0] = cx + r * Math.cos(t);
      p[a1] = cy + r * Math.sin(t);
      p[lin] = start[lin] + (end[lin] - start[lin]) * f;
      if (s === segs) { p[a0] = end[a0]; p[a1] = end[a1]; }
      this.queueMove(p, feed, false);
    }
  }

  // ---------- mouvement ----------
  tick(dt) {
    if (this.hold) { this.curFeed = 0; return; }
    let budget = dt;
    while (budget > 0) {
      if (!this.current) {
        this.current = this.planner.shift() || null;
        if (!this.current) break;
        this.processPending();
      }
      const bl = this.current;
      if (bl.action) {
        if (this.runAction(bl.action, budget)) { this.current = null; continue; }
        return;
      }
      const d = AXES.map((_, i) => bl.target[i] - this.mpos[i]);
      const dist = Math.hypot(...d);
      let rate = bl.feed;
      if (rate === Infinity) {
        // G0 : vitesse max de l'axe le plus lent concerné
        rate = Math.min(...AXES.map((a, i) => (Math.abs(d[i]) > 1e-9 ? this.opt.maxRate[a] * dist / Math.abs(d[i]) : Infinity)));
        if (!isFinite(rate)) rate = this.opt.maxRate.X;
        rate *= this.ov.rapid / 100;
      } else if (!bl.jog && !bl.homing) {
        rate *= this.ov.feed / 100;
      }
      this.curFeed = rate;
      const step = rate / 60 * budget;

      // palpage : contact virtuel à Z = probeZ
      if (bl.probe) {
        const pz = this.opt.probeZ;
        const crosses = (bl.start[2] - pz) * (bl.target[2] - pz) <= 0 && bl.target[2] !== bl.start[2];
        const towards = bl.probe === 38.2 || bl.probe === 38.3;
        if (towards && crosses && (this.mpos[2] - pz) * (bl.target[2] - pz) <= 0) {
          this.prb = this.mpos.slice(); this.prb[2] = pz; this.mpos = this.prb.slice(); this.prbOk = 1;
          this.send(`[PRB:${v3(this.prb)}:1]`);
          this.current = null;
          this.planner = [];
          continue;
        }
      }

      if (dist <= step) {
        this.mpos = bl.target.slice();
        budget -= dist / (rate / 60);
        if (bl.probe) {
          // fin de course sans contact
          this.prbOk = 0;
          this.prb = this.mpos.slice();
          if (bl.probe === 38.2 || bl.probe === 38.4) {
            this.send('ALARM:5');
            this.softReset();
            this.state = 'Alarm';
            return;
          }
          this.send(`[PRB:${v3(this.prb)}:0]`);
        }
        if (bl.homing && bl.last) {
          this.homed = true;
          this.state = 'Idle';
          this.current = null;
          this.send('ok');
          this.processPending();
          continue;
        }
        this.current = null;
      } else {
        this.mpos = this.mpos.map((p, i) => p + d[i] / dist * step);
        // en palpage, re-vérifier le contact après le pas
        if (bl.probe) {
          const pz = this.opt.probeZ;
          if ((bl.start[2] - pz) * (this.mpos[2] - pz) <= 0 && (bl.probe === 38.2 || bl.probe === 38.3)) {
            this.mpos[2] = pz; this.prb = this.mpos.slice(); this.prbOk = 1;
            this.send(`[PRB:${v3(this.prb)}:1]`);
            this.current = null;
            this.planner = [];
          }
        }
        budget = 0;
      }
    }
    if (!this.current && !this.planner.length) {
      this.curFeed = 0;
      if (this.state === 'Run' || this.state === 'Jog') this.state = 'Idle';
      this.processPending();
    }
  }

  runAction(a, budget) {
    if (a.dwell !== undefined) {
      a.left = (a.left === undefined ? a.dwell : a.left) - budget;
      return a.left <= 0;
    }
    if (a.spindle) { this.spindleOn = a.spindle !== 'M5'; if (this.spindleOn) this.spindleDir = a.spindle; }
    if (a.flood !== undefined) this.coolant.flood = a.flood;
    if (a.mist !== undefined) this.coolant.mist = a.mist;
    if (a.pause) { this.hold = true; this.state = 'Hold'; }
    if (a.end) {
      this.spindleOn = false;
      this.coolant = { flood: false, mist: false };
      this.modal.spindle = 'M5'; this.modal.coolant = 'M9';
      this.modal.motion = 'G1'; this.modal.distance = 'G90'; this.modal.wcs = 0; this.g92 = [0, 0, 0];
    }
    return true;
  }
}

module.exports = { FluidNCSim, DEFAULTS };
