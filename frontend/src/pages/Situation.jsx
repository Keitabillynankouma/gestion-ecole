import { useEffect, useState } from "react";
import api from "../api/client";

export default function Situation() {
  const [eleves, setEleves] = useState([]);
  const [eleve, setEleve] = useState("");
  const [situation, setSituation] = useState(null);
  const [erreur, setErreur] = useState("");

  useEffect(() => {
    api.get("/eleves/eleves/").then(({ data }) => setEleves(data.results ?? data));
  }, []);

  async function consulter(e) {
    e.preventDefault();
    setErreur("");
    setSituation(null);
    try {
      const { data } = await api.get("/paiements/situation/", { params: { eleve } });
      setSituation(data);
    } catch (err) {
      setErreur(err?.response?.data?.detail || "Impossible de récupérer la situation.");
    }
  }

  return (
    <div>
      <h2>Situation financière</h2>
      <form className="barre-recherche" onSubmit={consulter}>
        <select value={eleve} onChange={(e) => setEleve(e.target.value)} required>
          <option value="">— Élève —</option>
          {eleves.map((el) => (
            <option key={el.id} value={el.id}>{el.nom_complet}</option>
          ))}
        </select>
        <button type="submit">Consulter</button>
      </form>

      {erreur && <p className="erreur">{erreur}</p>}

      {situation && (
        <div className="cartes">
          <div className="carte" style={{ borderTopColor: "#16a34a" }}>
            <span className="carte-valeur">
              {Number(situation.total_paye).toLocaleString("fr-FR")} {situation.devise}
            </span>
            <span className="carte-label">Total payé — {situation.eleve}</span>
          </div>
        </div>
      )}
    </div>
  );
}
