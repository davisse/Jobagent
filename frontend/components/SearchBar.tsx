"use client";

import { useState } from "react";

export function SearchBar({
  onSearch,
  onReset,
}: {
  onSearch: (q: string) => void;
  onReset: () => void;
}) {
  const [q, setQ] = useState("");

  return (
    <form
      className="searchbar"
      onSubmit={(e) => {
        e.preventDefault();
        if (q.trim()) onSearch(q.trim());
      }}
    >
      <input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Recherche en langage naturel — ex. « poste IA orienté produit, pas recherche »"
        aria-label="Recherche"
      />
      <button type="submit">Rechercher</button>
      {q && (
        <button
          type="button"
          className="ghost"
          onClick={() => {
            setQ("");
            onReset();
          }}
        >
          Réinitialiser
        </button>
      )}
    </form>
  );
}
