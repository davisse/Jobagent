"use client";

import { useCallback, useEffect, useState } from "react";
import { api, Offre } from "@/lib/api";
import { DnaCard } from "@/components/DnaCard";
import { SearchBar } from "@/components/SearchBar";

export default function Home() {
  const [offres, setOffres] = useState<Offre[]>([]);
  const [erreur, setErreur] = useState<string | null>(null);
  const [chargement, setChargement] = useState(false);
  const [collage, setCollage] = useState("");
  const [cv, setCv] = useState("");

  const charger = useCallback(async () => {
    setErreur(null);
    try {
      setOffres(await api.listOffres());
    } catch (e) {
      setErreur(`Backend injoignable (${(e as Error).message}). Lance l'API sur :8000.`);
    }
  }, []);

  useEffect(() => {
    charger();
  }, [charger]);

  async function rechercher(q: string) {
    setChargement(true);
    setErreur(null);
    try {
      const res = await api.recherche(q);
      setOffres(res.map((r) => r.offre));
    } catch (e) {
      setErreur((e as Error).message);
    } finally {
      setChargement(false);
    }
  }

  async function ingerer() {
    if (!collage.trim()) return;
    setChargement(true);
    try {
      await api.ingestManuel(collage.trim());
      setCollage("");
      await charger();
    } catch (e) {
      setErreur((e as Error).message);
    } finally {
      setChargement(false);
    }
  }

  async function sauverCv() {
    if (!cv.trim()) return;
    setChargement(true);
    try {
      await api.setProfil(cv.trim());
      await charger();
    } catch (e) {
      setErreur((e as Error).message);
    } finally {
      setChargement(false);
    }
  }

  return (
    <main>
      <header className="hero">
        <h1>JobHunter</h1>
        <p>
          Cartes <strong>ADN d'offre</strong> + vignettes génératives. Le modèle
          comprend l'offre, l'interface la rend lisible et reconnaissable.
        </p>
      </header>

      <SearchBar onSearch={rechercher} onReset={charger} />

      <section className="panneaux">
        <div className="panneau">
          <h2>Mon CV</h2>
          <textarea
            value={cv}
            onChange={(e) => setCv(e.target.value)}
            placeholder="Colle ton CV ici — le scoring compare chaque offre à ce profil."
            rows={4}
          />
          <button onClick={sauverCv} disabled={chargement}>
            Enregistrer & re-scorer
          </button>
        </div>
        <div className="panneau">
          <h2>Ajouter une offre (collage manuel)</h2>
          <textarea
            value={collage}
            onChange={(e) => setCollage(e.target.value)}
            placeholder="Colle le texte d'une offre — extraction + scoring automatiques."
            rows={4}
          />
          <button onClick={ingerer} disabled={chargement}>
            Analyser l'offre
          </button>
        </div>
      </section>

      {erreur && <p className="erreur">{erreur}</p>}
      {chargement && <p className="info">Traitement…</p>}

      <section className="grille-offres">
        {offres.length === 0 && !erreur && (
          <p className="info">
            Aucune offre. Enregistre ton CV puis colle une offre, ou lance{" "}
            <code>python -m app.cli demo</code> côté backend.
          </p>
        )}
        {offres.map((o) => (
          <DnaCard key={o.id} offre={o} />
        ))}
      </section>
    </main>
  );
}
