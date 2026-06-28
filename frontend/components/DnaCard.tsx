"use client";

import { Offre } from "@/lib/api";
import { Vignette } from "./Vignette";

// Couleurs de match (spec §4).
const COULEUR: Record<string, string> = {
  fort: "#1D9E75",
  partiel: "#EF9F27",
  faible: "#E24B4A",
};

// Ordre + libellés des 6 dimensions de la bande ADN.
const DIMENSIONS: { cle: string; label: string }[] = [
  { cle: "stack", label: "Stack" },
  { cle: "seniorite", label: "Séniorité" },
  { cle: "langue", label: "Langue" },
  { cle: "contrat", label: "Contrat" },
  { cle: "lieu", label: "Lieu" },
  { cle: "part_ia", label: "Part IA" },
];

function couleurScore(score: number): string {
  if (score >= 70) return COULEUR.fort;
  if (score >= 45) return COULEUR.partiel;
  return COULEUR.faible;
}

export function DnaCard({ offre }: { offre: Offre }) {
  const explications = Object.entries(offre.explications ?? {});

  return (
    <article className="card">
      <div className="card-head">
        <Vignette
          entreprise={offre.entreprise || offre.titre || "?"}
          secteur={offre.secteur}
          typePoste={offre.type_poste}
        />
        <div className="card-title">
          <h3>{offre.titre || "Sans titre"}</h3>
          <p className="entreprise">
            {offre.entreprise || "Entreprise inconnue"}
            {offre.lieu ? ` · ${offre.lieu}` : ""}
            {offre.remote ? ` · ${offre.remote.replace("_", " ")}` : ""}
          </p>
          <div className="tags">
            {offre.stack.slice(0, 5).map((t) => (
              <span className="tag" key={t}>{t}</span>
            ))}
          </div>
        </div>
        <div className="score" style={{ color: couleurScore(offre.score_global) }}>
          <strong>{offre.score_global}</strong>
          <span>/100</span>
        </div>
      </div>

      {/* Bande ADN : 6 segments colorés */}
      <div className="dna" role="img" aria-label="ADN de match">
        {DIMENSIONS.map(({ cle, label }) => {
          const niveau = offre.scores?.[cle] ?? "partiel";
          return (
            <div
              key={cle}
              className="dna-seg"
              style={{ background: COULEUR[niveau] }}
              title={`${label} : ${niveau}${
                offre.explications?.[cle] ? " — " + offre.explications[cle] : ""
              }`}
            >
              <span>{label}</span>
            </div>
          );
        })}
      </div>

      {explications.length > 0 && (
        <ul className="explications">
          {explications.map(([cle, txt]) => (
            <li key={cle}>
              <span className="dot" style={{ background: COULEUR[offre.scores?.[cle] ?? "partiel"] }} />
              {txt}
            </li>
          ))}
        </ul>
      )}

      {offre.url && (
        <a className="lien" href={offre.url} target="_blank" rel="noreferrer">
          Voir l'offre ↗
        </a>
      )}
    </article>
  );
}
