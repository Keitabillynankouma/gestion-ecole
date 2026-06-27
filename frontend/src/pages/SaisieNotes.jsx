import { useEffect, useState } from "react";
import api from "../api/client";

export default function SaisieNotes() {
  const [classes, setClasses] = useState([]);
  const [classe, setClasse] = useState("");
  const [evaluations, setEvaluations] = useState([]);
  const [evaluation, setEvaluation] = useState("");
  const [lignes, setLignes] = useState([]); // { eleve, nom, valeur, observation }
  const [message, setMessage] = useState("");
  const [chargement, setChargement] = useState(false);

  useEffect(() => {
    api.get("/eleves/classes/").then(({ data }) => setClasses(data.results ?? data));
  }, []);

  // Quand on choisit une classe, charger ses évaluations
  useEffect(() => {
    setEvaluation("");
    setLignes([]);
    if (!classe) {
      setEvaluations([]);
      return;
    }
    api
      .get("/notes/evaluations/", { params: { classe } })
      .then(({ data }) => setEvaluations(data.results ?? data));
  }, [classe]);

  async function charger() {
    if (!classe || !evaluation) return;
    setChargement(true);
    setMessage("");
    try {
      const [insc, notes] = await Promise.all([
        api.get("/eleves/inscriptions/", { params: { classe } }),
        api.get("/notes/notes/", { params: { evaluation } }),
      ]);
      const inscriptions = insc.data.results ?? insc.data;
      const notesExistantes = notes.data.results ?? notes.data;
      const parEleve = {};
      notesExistantes.forEach((n) => {
        parEleve[n.eleve] = { valeur: n.valeur, observation: n.observation || "" };
      });
      setLignes(
        inscriptions.map((i) => ({
          eleve: i.eleve,
          nom: i.eleve_nom,
          valeur: parEleve[i.eleve]?.valeur ?? "",
          observation: parEleve[i.eleve]?.observation ?? "",
        }))
      );
    } finally {
      setChargement(false);
    }
  }

  function setLigne(idx, champ, val) {
    setLignes((prev) => prev.map((l, i) => (i === idx ? { ...l, [champ]: val } : l)));
  }

  async function enregistrer() {
    setMessage("");
    const notes = lignes
      .filter((l) => l.valeur !== "" && l.valeur !== null)
      .map((l) => ({ eleve: l.eleve, valeur: l.valeur, observation: l.observation }));
    try {
      const { data } = await api.post("/notes/notes/bulk/", { evaluation, notes });
      setMessage(`${data.enregistrees} note(s) enregistrée(s).`);
    } catch (err) {
      setMessage(err?.response?.data?.detail || "Erreur lors de l'enregistrement.");
    }
  }

  return (
    <div>
      <h2>Saisie des notes par classe</h2>
      <div className="barre-recherche">
        <select value={classe} onChange={(e) => setClasse(e.target.value)}>
          <option value="">— Classe —</option>
          {classes.map((c) => (
            <option key={c.id} value={c.id}>{c.nom}</option>
          ))}
        </select>
        <select value={evaluation} onChange={(e) => setEvaluation(e.target.value)} disabled={!classe}>
          <option value="">— Évaluation —</option>
          {evaluations.map((e) => (
            <option key={e.id} value={e.id}>
              {(e.titre || e.type) + " — " + e.matiere_nom}
            </option>
          ))}
        </select>
        <button onClick={charger} disabled={!classe || !evaluation}>
          Charger les élèves
        </button>
      </div>

      {message && <p className="info">{message}</p>}
      {chargement && <p>Chargement…</p>}

      {lignes.length > 0 && (
        <>
          <table className="tableau">
            <thead>
              <tr>
                <th>Élève</th>
                <th style={{ width: 120 }}>Note</th>
                <th>Observation</th>
              </tr>
            </thead>
            <tbody>
              {lignes.map((l, idx) => (
                <tr key={l.eleve}>
                  <td>{l.nom}</td>
                  <td>
                    <input
                      type="number"
                      step="0.25"
                      value={l.valeur}
                      onChange={(e) => setLigne(idx, "valeur", e.target.value)}
                    />
                  </td>
                  <td>
                    <input
                      type="text"
                      value={l.observation}
                      onChange={(e) => setLigne(idx, "observation", e.target.value)}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="formulaire-actions">
            <button className="btn-primaire" onClick={enregistrer}>
              Enregistrer toutes les notes
            </button>
          </div>
        </>
      )}
    </div>
  );
}
