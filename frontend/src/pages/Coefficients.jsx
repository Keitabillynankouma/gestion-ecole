import { useEffect, useState } from "react";
import api from "../api/client";

// Coefficients des matières par classe : on choisit une classe, puis on édite
// le coefficient de chaque matière dans un tableau. Le coefficient peut varier
// d'une classe à l'autre (ex. Maths coef 4 en Terminale, coef 2 en 6e).
export default function Coefficients() {
  const [classes, setClasses] = useState([]);
  const [classe, setClasse] = useState("");
  const [lignes, setLignes] = useState([]); // { matiere, matiere_nom, coefficient, personnalise }
  const [message, setMessage] = useState("");
  const [chargement, setChargement] = useState(false);
  const [enregistrement, setEnregistrement] = useState(false);

  useEffect(() => {
    api.get("/eleves/classes/").then(({ data }) => setClasses(data.results ?? data));
  }, []);

  // Charge les coefficients dès qu'on choisit une classe.
  useEffect(() => {
    setLignes([]);
    setMessage("");
    if (!classe) return;
    setChargement(true);
    api
      .get("/notes/coefficients/", { params: { classe } })
      .then(({ data }) => setLignes(data.lignes))
      .finally(() => setChargement(false));
  }, [classe]);

  function setCoefficient(idx, val) {
    setLignes((prev) => prev.map((l, i) => (i === idx ? { ...l, coefficient: val } : l)));
  }

  async function enregistrer() {
    setMessage("");
    setEnregistrement(true);
    try {
      const payload = {
        classe,
        lignes: lignes
          .filter((l) => l.coefficient !== "" && l.coefficient !== null)
          .map((l) => ({ matiere: l.matiere, coefficient: l.coefficient })),
      };
      const { data } = await api.post("/notes/coefficients/", payload);
      setMessage(`${data.enregistrees} coefficient(s) enregistré(s) pour cette classe.`);
    } catch (err) {
      setMessage(err?.response?.data?.detail || "Erreur lors de l'enregistrement.");
    } finally {
      setEnregistrement(false);
    }
  }

  return (
    <div>
      <div className="page-entete">
        <h2>Coefficients par classe</h2>
      </div>
      <p style={{ color: "var(--texte-doux)", marginBottom: "0.5rem" }}>
        Choisissez une classe, puis ajustez le coefficient de chaque matière. Ces
        coefficients servent au calcul des moyennes et des bulletins de cette classe.
      </p>

      <div className="barre-recherche">
        <select value={classe} onChange={(e) => setClasse(e.target.value)}>
          <option value="">— Choisir une classe —</option>
          {classes.map((c) => (
            <option key={c.id} value={c.id}>{c.nom}</option>
          ))}
        </select>
      </div>

      {message && <p className="info">{message}</p>}
      {chargement && <p>Chargement…</p>}

      {classe && !chargement && lignes.length === 0 && (
        <p className="vide">Aucune matière. Créez d'abord des matières.</p>
      )}

      {lignes.length > 0 && (
        <>
          <table className="tableau">
            <thead>
              <tr>
                <th>Matière</th>
                <th style={{ width: 160 }}>Coefficient</th>
              </tr>
            </thead>
            <tbody>
              {lignes.map((l, idx) => (
                <tr key={l.matiere}>
                  <td>{l.matiere_nom}</td>
                  <td>
                    <input
                      type="number"
                      min="1"
                      step="1"
                      value={l.coefficient}
                      onChange={(e) => setCoefficient(idx, e.target.value)}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="formulaire-actions">
            <button className="btn-primaire" onClick={enregistrer} disabled={enregistrement}>
              {enregistrement ? "Enregistrement…" : "Enregistrer les coefficients"}
            </button>
          </div>
        </>
      )}
    </div>
  );
}
