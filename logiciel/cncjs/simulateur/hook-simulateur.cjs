'use strict';
/*
 * Ajoute un port série virtuel "SIMULATEUR" à CNCjs, sans pilote ni port COM.
 *
 * Utilisation (chargé avant CNCjs grâce à NODE_OPTIONS) :
 *   Windows (cmd)        : set NODE_OPTIONS=--require "C:\chemin\hook-simulateur.cjs" && cncjs
 *   Windows (PowerShell) : $env:NODE_OPTIONS='--require C:\chemin\hook-simulateur.cjs'; cncjs
 *   Linux / macOS        : NODE_OPTIONS="--require /chemin/hook-simulateur.cjs" cncjs
 * ou plus simple : double-clic sur lancer-cncjs-simulateur.bat
 *
 * Dans CNCjs : port "SIMULATEUR", 115200 bauds, contrôleur Grbl.
 *
 * Fonctionnement : quand CNCjs charge le module "serialport", on remplace la classe SerialPort
 * par une version qui, pour le chemin SIMULATEUR seulement, utilise un port en mémoire relié au
 * simulateur (fluidnc-sim.cjs). Les vrais ports COM restent utilisables normalement.
 */

const Module = require('module');
const path = require('path');
const { FluidNCSim } = require('./fluidnc-sim.cjs');

const SIM_PATH = process.env.SIM_PORT_NAME || 'SIMULATEUR';
const origLoad = Module._load;
const patched = new WeakMap();

function makeBinding(serialportFile) {
  const req = Module.createRequire(serialportFile);
  const { MockBinding } = req('@serialport/binding-mock');
  MockBinding.createPort(SIM_PATH, { echo: false, record: false, manufacturer: 'Simulateur FluidNC (projet CNC)' });
  return {
    list: () => MockBinding.list(),
    async open(options) {
      const pb = await MockBinding.open(options);
      const sim = new FluidNCSim({
        startInAlarm: process.env.SIM_ALARME === '1',
        probeZ: process.env.SIM_PALPEUR_Z ? Number(process.env.SIM_PALPEUR_Z) : undefined,
      });
      if (sim.opt.probeZ === undefined) sim.opt.probeZ = -60;
      sim.on('data', (buf) => { if (pb.isOpen) pb.emitData(buf); });
      const origWrite = pb.write.bind(pb);
      pb.write = async (buf) => { await origWrite(buf); sim.write(buf); };
      const origClose = pb.close.bind(pb);
      pb.close = async () => { sim.stop(); return origClose(); };
      sim.start();
      console.log(`[simulateur] port ${SIM_PATH} ouvert (FluidNC simulé)`);
      return pb;
    },
  };
}

Module._load = function (request, parent, isMain) {
  const exp = origLoad.apply(this, arguments);
  if (request !== 'serialport' || !exp || !exp.SerialPort) return exp;
  if (patched.has(exp)) return patched.get(exp);

  const file = Module._resolveFilename(request, parent, isMain);
  const req = Module.createRequire(file);
  const { SerialPortStream } = req('@serialport/stream');
  const binding = makeBinding(file);
  const Orig = exp.SerialPort;

  function SerialPort(options, cb) {
    if (options && options.path === SIM_PATH) {
      return new SerialPortStream({ ...options, binding }, cb);
    }
    return new Orig(options, cb);
  }
  SerialPort.prototype = Orig.prototype;
  SerialPort.list = async () => {
    let ports = [];
    try { ports = await Orig.list(); } catch (e) { /* aucun port réel : pas grave */ }
    return [{ path: SIM_PATH, manufacturer: 'Simulateur FluidNC' }, ...ports];
  };
  SerialPort.binding = Orig.binding;

  const out = Object.assign(Object.create(Object.getPrototypeOf(exp)), exp, { SerialPort });
  patched.set(exp, out);
  console.log(`[simulateur] port virtuel "${SIM_PATH}" ajouté (${path.basename(path.dirname(path.dirname(file)))})`);
  return out;
};
