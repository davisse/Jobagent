// Vignette générative déterministe (spec §5).
// Composée par code (pas de modèle image) : initiale + palette (secteur) +
// motif (type de poste) + graine = hash(nom entreprise). Même offre => même
// vignette. Ce module ne contient que de la logique pure (testable) ; le rendu
// SVG est dans components/Vignette.tsx.

export interface Palette {
  fond: string;
  clair: string;
  vif: string;
}

// Table secteur -> palette (spec §5).
export const PALETTES: Record<string, Palette> = {
  conseil_ia: { fond: "#0F6E56", clair: "#9FE1CB", vif: "#5DCAA5" },
  ai_services: { fond: "#0F6E56", clair: "#9FE1CB", vif: "#5DCAA5" },
  fintech: { fond: "#185FA5", clair: "#B5D4F4", vif: "#85B7EB" },
  banque: { fond: "#185FA5", clair: "#B5D4F4", vif: "#85B7EB" },
  esn: { fond: "#993C1D", clair: "#F5C4B3", vif: "#D85A30" },
  consulting_it: { fond: "#993C1D", clair: "#F5C4B3", vif: "#D85A30" },
  energie: { fond: "#854F0B", clair: "#FAC775", vif: "#EF9F27" },
  industrie: { fond: "#854F0B", clair: "#FAC775", vif: "#EF9F27" },
  sante: { fond: "#72243E", clair: "#F4C0D1", vif: "#ED93B1" },
  biotech: { fond: "#72243E", clair: "#F4C0D1", vif: "#ED93B1" },
  startup: { fond: "#3C3489", clair: "#CECBF6", vif: "#7F77DD" },
  produit: { fond: "#3C3489", clair: "#CECBF6", vif: "#7F77DD" },
  defaut: { fond: "#444441", clair: "#D3D1C7", vif: "#888780" },
};

export function paletteFor(secteur: string | undefined): Palette {
  return PALETTES[secteur ?? "defaut"] ?? PALETTES.defaut;
}

// Table type de poste -> motif (spec §5).
export type Motif =
  | "reseau"
  | "circuit"
  | "grille"
  | "blocs"
  | "trame"
  | "identicon";

const MOTIFS: Record<string, Motif> = {
  ia_pure: "reseau",
  llm_engineer: "reseau",
  data: "circuit",
  fintech: "circuit",
  consulting: "grille",
  multi_projets: "grille",
  fullstack: "blocs",
  web: "blocs",
  embarque: "trame",
  systeme: "trame",
  defaut: "identicon",
};

export function motifFor(typePoste: string | undefined): Motif {
  return MOTIFS[typePoste ?? "defaut"] ?? "identicon";
}

// Hash déterministe d'une chaîne (FNV-1a 32 bits).
export function hashStr(s: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

// PRNG déterministe (mulberry32) amorcé par la graine.
export function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export interface Shape {
  t: "circle" | "line" | "rect" | "polyline";
  fill?: string;
  stroke?: string;
  sw?: number;
  opacity?: number;
  // selon t :
  cx?: number;
  cy?: number;
  r?: number;
  x?: number;
  y?: number;
  w?: number;
  h?: number;
  rx?: number;
  x1?: number;
  y1?: number;
  x2?: number;
  y2?: number;
  points?: string;
}

export interface VignetteSpec {
  size: number; // viewBox carré (100)
  bg: string;
  initiale: string;
  shapes: Shape[];
}

const VB = 100;

// Construit la spec déterministe d'une vignette pour une entreprise.
export function buildVignette(
  entreprise: string,
  secteur: string | undefined,
  typePoste: string | undefined,
): VignetteSpec {
  const pal = paletteFor(secteur);
  const seed = hashStr(entreprise || "?");
  const rng = mulberry32(seed);
  const motif = motifFor(typePoste);
  const initiale = (entreprise.trim()[0] || "?").toUpperCase();

  let shapes: Shape[];
  switch (motif) {
    case "reseau":
      shapes = motifReseau(rng, pal);
      break;
    case "circuit":
      shapes = motifCircuit(rng, pal);
      break;
    case "grille":
      shapes = motifGrille(rng, pal);
      break;
    case "blocs":
      shapes = motifBlocs(rng, pal);
      break;
    case "trame":
      shapes = motifTrame(rng, pal);
      break;
    default:
      shapes = motifIdenticon(rng, pal);
  }
  return { size: VB, bg: pal.fond, initiale, shapes };
}

// --- Motifs ---

// Réseau de nœuds connectés (ia_pure / llm_engineer).
function motifReseau(rng: () => number, pal: Palette): Shape[] {
  const n = 6 + Math.floor(rng() * 4);
  const pts: { x: number; y: number }[] = [];
  for (let i = 0; i < n; i++) {
    pts.push({ x: 12 + rng() * 76, y: 12 + rng() * 76 });
  }
  const shapes: Shape[] = [];
  for (let i = 0; i < pts.length; i++) {
    for (let j = i + 1; j < pts.length; j++) {
      const d = Math.hypot(pts[i].x - pts[j].x, pts[i].y - pts[j].y);
      if (d < 42) {
        shapes.push({
          t: "line", x1: pts[i].x, y1: pts[i].y, x2: pts[j].x, y2: pts[j].y,
          stroke: pal.clair, sw: 1.2, opacity: 0.5,
        });
      }
    }
  }
  for (const p of pts) {
    shapes.push({
      t: "circle", cx: p.x, cy: p.y, r: 3 + rng() * 3,
      fill: pal.vif, opacity: 0.85,
    });
  }
  return shapes;
}

// Circuit + flux de lignes (data / fintech).
function motifCircuit(rng: () => number, pal: Palette): Shape[] {
  const shapes: Shape[] = [];
  const lignes = 4 + Math.floor(rng() * 3);
  for (let i = 0; i < lignes; i++) {
    const y = 14 + (rng() * 72);
    const bend = 20 + rng() * 60;
    shapes.push({
      t: "polyline", stroke: pal.clair, sw: 1.4, opacity: 0.55,
      points: `0,${y.toFixed(1)} ${bend.toFixed(1)},${y.toFixed(1)} ${(bend + 8).toFixed(1)},${(y + (rng() < 0.5 ? -10 : 10)).toFixed(1)} 100,${(y + (rng() < 0.5 ? -10 : 10)).toFixed(1)}`,
    });
    shapes.push({
      t: "rect", x: bend - 2, y: y - 2, w: 4, h: 4,
      fill: pal.vif, opacity: 0.9,
    });
  }
  return shapes;
}

// Grille modulaire de carrés (consulting / multi_projets).
function motifGrille(rng: () => number, pal: Palette): Shape[] {
  const shapes: Shape[] = [];
  const cells = 4;
  const cell = 88 / cells;
  for (let i = 0; i < cells; i++) {
    for (let j = 0; j < cells; j++) {
      const on = rng() > 0.45;
      shapes.push({
        t: "rect", x: 6 + i * cell, y: 6 + j * cell,
        w: cell - 4, h: cell - 4, rx: 1.5,
        fill: on ? pal.vif : pal.clair,
        opacity: on ? 0.85 : 0.3,
      });
    }
  }
  return shapes;
}

// Blocs empilés / couches (fullstack / web).
function motifBlocs(rng: () => number, pal: Palette): Shape[] {
  const shapes: Shape[] = [];
  const couches = 4 + Math.floor(rng() * 2);
  const h = 80 / couches;
  for (let i = 0; i < couches; i++) {
    const inset = rng() * 18;
    shapes.push({
      t: "rect", x: 8 + inset, y: 10 + i * h, w: 84 - inset * 1.5, h: h - 4,
      rx: 2, fill: i % 2 ? pal.vif : pal.clair, opacity: 0.8 - i * 0.06,
    });
  }
  return shapes;
}

// Trame de lignes parallèles (embarqué / systeme).
function motifTrame(rng: () => number, pal: Palette): Shape[] {
  const shapes: Shape[] = [];
  const n = 7 + Math.floor(rng() * 5);
  const gap = 92 / n;
  for (let i = 0; i <= n; i++) {
    const jitter = (rng() - 0.5) * 4;
    shapes.push({
      t: "line", x1: 4, y1: 4 + i * gap + jitter, x2: 96, y2: 4 + i * gap - jitter,
      stroke: i % 3 === 0 ? pal.vif : pal.clair, sw: i % 3 === 0 ? 2 : 1,
      opacity: 0.6,
    });
  }
  return shapes;
}

// Identicon symétrique 5x5 (defaut).
function motifIdenticon(rng: () => number, pal: Palette): Shape[] {
  const shapes: Shape[] = [];
  const grid = 5;
  const cell = 80 / grid;
  for (let row = 0; row < grid; row++) {
    for (let col = 0; col < Math.ceil(grid / 2); col++) {
      if (rng() > 0.5) continue;
      const x = 10 + col * cell;
      const y = 10 + row * cell;
      const mirror = 10 + (grid - 1 - col) * cell;
      shapes.push({ t: "rect", x, y, w: cell, h: cell, fill: pal.vif, opacity: 0.85 });
      if (col !== mirror) {
        shapes.push({ t: "rect", x: mirror, y, w: cell, h: cell, fill: pal.vif, opacity: 0.85 });
      }
    }
  }
  return shapes;
}
