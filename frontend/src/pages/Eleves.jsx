import { useEffect, useState } from "react";
import api from "../api/client";

export default function Eleves() {
  const [eleves, setEleves] = useState([]);
  const [recherche, setRecherche] = useState("");
  const [chargement, setChargement] = useState(true);

  async function charger(q = "") {
    setChargement(true);
    try {
      const { data } = await api.get("/eleves/eleves/", { params: { search: q } });
      setEleves(data.results ?? data);
    } finally {
      setChargement(false);
    }
  }

  useEffect(() => {
    charger();
  }, []);

  function rechercher(e) {
    e.preventDefault();
    charger(recherche);
  }

  return (
    <div>
      <h2>Élèves</h2>
      <form className="barre-recherche" onSubmit={rechercher}>
        <input
          placeholder="Rechercher par nom, matricule…"
          value={recherche}
          onChange={(e) => setRecherche(e.target.value)}
        />
        <button type="submit">Rechercher</button>
      </form>

      {chargement ? (
        <p>Chargement…</p>
      ) : (
        <table className="tableau">
          <thead>
            <tr>
              <th>Matricule</th>
              <th>Nom complet</th>
              <th>Sexe</th>
              <th>Date de naissance</th>
              <th>Tuteur</th>
            </tr>
          </thead>
          <tbody>
            {eleves.length === 0 && (
              <tr>
                <td colSpan="5" className="vide">Aucun élève enregistré.</td>
              </tr>
            )}
            {eleves.map((el) => (
              <tr key={el.id}>
                <td>{el.matricule}</td>
                <td>{el.nom_complet}</td>
                <td>{el.sexe === "M" ? "Masculin" : "Féminin"}</td>
                <td>{el.date_naissance}</td>
                <td>{el.nom_tuteur || "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
