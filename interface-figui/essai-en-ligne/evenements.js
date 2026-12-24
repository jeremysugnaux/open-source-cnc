// Remplace « node:events » dans le navigateur : le strict nécessaire pour la liaison et le simulateur.
export class EventEmitter {
  #ecouteurs = new Map();
  on(nom, f) { this.#ecouteurs.set(nom, [...(this.#ecouteurs.get(nom) ?? []), f]); return this; }
  off(nom, f) { this.#ecouteurs.set(nom, (this.#ecouteurs.get(nom) ?? []).filter((g) => g !== f)); return this; }
  once(nom, f) { const g = (...a) => { this.off(nom, g); f(...a); }; return this.on(nom, g); }
  emit(nom, ...args) { const l = this.#ecouteurs.get(nom) ?? []; for (const f of l) f(...args); return l.length > 0; }
}
