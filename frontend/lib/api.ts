// Client API minimal vers le backend FastAPI.

export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";

export interface Offre {
  id: string;
  source: string;
  url?: string | null;
  titre: string;
  entreprise: string;
  secteur: string;
  type_poste: string;
  stack: string[];
  seniorite: string;
  langues: string[];
  type_contrat: string;
  lieu: string;
  remote: string;
  part_ia: string;
  score_global: number;
  scores: Record<string, "fort" | "partiel" | "faible">;
  explications: Record<string, string>;
}

export interface ResultatRecherche {
  offre: Offre;
  similarite: number;
}

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    cache: "no-store",
  });
  if (!res.ok) {
    const txt = await res.text().catch(() => "");
    throw new Error(`${res.status} ${res.statusText} — ${txt}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  listOffres: () => req<Offre[]>("/offres?limite=100"),
  recherche: (requete: string) =>
    req<ResultatRecherche[]>("/recherche", {
      method: "POST",
      body: JSON.stringify({ requete, limite: 50 }),
    }),
  ingestManuel: (texte: string) =>
    req<Offre>("/offres/ingest/manuel", {
      method: "POST",
      body: JSON.stringify({ texte }),
    }),
  setProfil: (cv_texte: string, preferences: Record<string, unknown> = {}) =>
    req<unknown>("/profil", {
      method: "POST",
      body: JSON.stringify({ cv_texte, preferences }),
    }),
};
