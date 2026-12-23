// Calcul des collisions dans un fil séparé, pour que la page reste fluide.
import { verifier } from './collision.js';

self.onmessage = ({ data }) => {
  const debut = performance.now();
  try {
    self.postMessage({ id: data.id, problemes: verifier(data), ms: Math.round(performance.now() - debut) });
  } catch (e) {
    self.postMessage({ id: data.id, erreur: e.message });
  }
};
