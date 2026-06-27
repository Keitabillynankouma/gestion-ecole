import { useEffect, useState } from "react";
import api, { telechargerFichier } from "../api/client";

export default function Bulletin() {
  const [eleves, setEleves] = useState([]);
  const [trimestres, setTrimestres] = useState([]);
  const [eleve, setEleve] = useState("");
  const [trimestre, setTrimestre] = useState("");
  const [bulletin, setBulletin] = useState(null);
  const [erreur, setErreur] = useState("");
  const [chargement, setChargement] = useState(false);

  useEffect(() => {
    api.get("/eleves/eleves/").then(({ data }) => setEleves(data.results ?? data));
    api.get("/notes/trimestres/").then(({ data }) => setTrimestres(data.results ?? data));
  }, []);

  async function generer(e) {
    e.preventDefault();
    setErreur("");
    setBulletin(null);
    setChargement(true);
    try {
      const { data } = await api.get("/notes/bulletin/", { params: { eleve, trimestre } });
      setBulletin(data);
    } catch (err) {
      setErreur(err?.response?.data?.detail || "Impossible de générer le bulletin.");
    } finally {
      setChargement(false);
    }
  }

  return (
    <div>
      <h2>Bulletin de notes</h2>
      <form className="barre-recherche" onSubmit={generer}>
        <select value={eleve} onChange={(e) => setEleve(e.target.value)} required>
          <option value="">— Élève —</option>
          {eleves.map((el) => (
            <option key={el.id} value={el.id}>{el.nom_complet}</option>
          ))}
        </select>
        <select value={trimestre} onChange={(e) => setTrimestre(e.target.value)} required>
          <option value="">— Trimestre —</option>
          {trimestres.map((t) => (
            <option key={t.id} value={t.id}>Trimestre {t.numero}</option>
          ))}
        </select>
        <button type="submit">Générer</button>
        <button
          type="button"
          className="btn-primaire"
          disabled={!eleve || !trimestre}
          onClick={() =>
            telechargerFichier("/notes/bulletin/pdf/", { eleve, trimestre }, "bulletin.pdf")
          }
        >
          Télécharger PDF
        </button>
      </form>

      {erreur && <p className="erreur">{erreur}</p>}
      {chargement && <p>Génération…</p>}

      {bulletin && (
        <div className="carte-bulletin">
          <h3>{bulletin.eleve} — Matricule {bulletin.matricule}</h3>
          <table className="tableau">
            <thead>
              <tr>
                <th>Matière</th>
                <th>Coef.</th>
                <th>Moyenne /20</th>
                <th>Points</th>
                <th>Nb notes</th>
              </tr>
            </thead>
            <tbody>
              {bulletin.lignes.length === 0 && (
                <tr><td colSpan="5" className="vide">Aucune note pour ce trimestre.</td></tr>
              )}
              {bulletin.lignes.map((l, i) => (
                <tr key={i}>
                  <td>{l.matiere}</td>
                  <td>{l.coefficient}</td>
                  <td>{l.moyenne}</td>
                  <td>{l.points}</td>
                  <td>{l.nb_notes}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="moyenne-generale">
            Moyenne générale : <strong>{bulletin.moyenne_generale ?? "—"} / 20</strong>
          </p>
        </div>
      )}
    </div>
  );
}
