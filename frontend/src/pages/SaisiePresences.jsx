import { useEffect, useState } from "react";
import api from "../api/client";

const STATUTS = [
  { value: "PRESENT", label: "Présent" },
  { value: "ABSENT", label: "Absent" },
  { value: "RETARD", label: "Retard" },
];

export default function SaisiePresences() {
  const [classes, setClasses] = useState([]);
  const [classe, setClasse] = useState("");
  const [date, setDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [lignes, setLignes] = useState([]); // { eleve, nom, statut, justifie, motif }
  const [message, setMessage] = useState("");
  const [chargement, setChargement] = useState(false);

  useEffect(() => {
    api.get("/eleves/classes/").then(({ data }) => setClasses(data.results ?? data));
  }, []);

  async function charger() {
    if (!classe || !date) return;
    setChargement(true);
    setMessage("");
    try {
      const [insc, pres] = await Promise.all([
        api.get("/eleves/inscriptions/", { params: { classe } }),
        api.get("/presences/presences/", { params: { classe, date } }),
      ]);
      const inscriptions = insc.data.results ?? insc.data;
      const presences = pres.data.results ?? pres.data;
      const parEleve = {};
      presences.forEach((p) => {
        parEleve[p.eleve] = { statut: p.statut, justifie: p.justifie, motif: p.motif || "" };
      });
      setLignes(
        inscriptions.map((i) => ({
          eleve: i.eleve,
          nom: i.eleve_nom,
          statut: parEleve[i.eleve]?.statut ?? "PRESENT",
          justifie: parEleve[i.eleve]?.justifie ?? false,
          motif: parEleve[i.eleve]?.motif ?? "",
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
    try {
      const { data } = await api.post("/presences/presences/bulk/", {
        classe,
        date,
        presences: lignes.map((l) => ({
          eleve: l.eleve,
          statut: l.statut,
          justifie: l.justifie,
          motif: l.motif,
        })),
      });
      setMessage(`${data.enregistrees} présence(s) enregistrée(s).`);
    } catch (err) {
      setMessage(err?.response?.data?.detail || "Erreur lors de l'enregistrement.");
    }
  }

  return (
    <div>
      <h2>Saisie des présences par classe</h2>
      <div className="barre-recherche">
        <select value={classe} onChange={(e) => setClasse(e.target.value)}>
          <option value="">— Classe —</option>
          {classes.map((c) => (
            <option key={c.id} value={c.id}>{c.nom}</option>
          ))}
        </select>
        <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
        <button onClick={charger} disabled={!classe || !date}>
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
                <th style={{ width: 140 }}>Statut</th>
                <th style={{ width: 90 }}>Justifiée</th>
                <th>Motif</th>
              </tr>
            </thead>
            <tbody>
              {lignes.map((l, idx) => (
                <tr key={l.eleve}>
                  <td>{l.nom}</td>
                  <td>
                    <select value={l.statut} onChange={(e) => setLigne(idx, "statut", e.target.value)}>
                      {STATUTS.map((s) => (
                        <option key={s.value} value={s.value}>{s.label}</option>
                      ))}
                    </select>
                  </td>
                  <td style={{ textAlign: "center" }}>
                    <input
                      type="checkbox"
                      checked={l.justifie}
                      onChange={(e) => setLigne(idx, "justifie", e.target.checked)}
                    />
                  </td>
                  <td>
                    <input
                      type="text"
                      value={l.motif}
                      onChange={(e) => setLigne(idx, "motif", e.target.value)}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="formulaire-actions">
            <button className="btn-primaire" onClick={enregistrer}>
              Enregistrer les présences
            </button>
          </div>
        </>
      )}
    </div>
  );
}
