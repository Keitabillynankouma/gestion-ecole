import { useEffect, useState } from "react";
import api from "../api/client";

// Domaine de base déduit de l'URL actuelle (ex. "localhost" ou "mondomaine.com")
const BASE_DOMAINE =
  window.location.hostname.split(".").slice(1).join(".") || "localhost";

const VIDE = {
  nom: "",
  schema: "",
  ville: "Conakry",
  domaine: "",
  admin_username: "directeur",
  admin_password: "",
};

export default function Etablissements() {
  const [ecoles, setEcoles] = useState([]);
  const [form, setForm] = useState(VIDE);
  const [message, setMessage] = useState("");
  const [erreur, setErreur] = useState("");
  const [envoi, setEnvoi] = useState(false);

  function charger() {
    api.get("/super/ecoles/").then(({ data }) => setEcoles(data)).catch(() => {});
  }
  useEffect(() => {
    charger();
  }, []);

  function set(champ, val) {
    setForm((p) => ({ ...p, [champ]: val }));
  }

  // Quand l'identifiant change, propose un domaine automatique
  function setSchema(val) {
    const propre = val.toLowerCase().replace(/[^a-z0-9_]/g, "");
    setForm((p) => ({
      ...p,
      schema: propre,
      domaine: propre ? `${propre}.${BASE_DOMAINE}` : "",
    }));
  }

  async function soumettre(e) {
    e.preventDefault();
    setMessage("");
    setErreur("");
    setEnvoi(true);
    try {
      const { data } = await api.post("/super/ecoles/", form);
      setMessage(`${data.detail} Accessible sur http://${data.domaine}` +
        (BASE_DOMAINE === "localhost" ? ":5173/" : "/"));
      setForm(VIDE);
      charger();
    } catch (err) {
      setErreur(err?.response?.data?.detail || "Échec de la création.");
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <div>
      <h2>Établissements (super-admin)</h2>
      <p style={{ color: "var(--texte-doux)", marginTop: 4, marginBottom: 16 }}>
        Crée une nouvelle école, totalement isolée, avec son propre compte directeur.
      </p>

      {message && <p className="info">{message}</p>}
      {erreur && <p className="erreur">{erreur}</p>}

      <form className="formulaire-inscription" onSubmit={soumettre}>
        <div className="grille-2">
          <div className="champ">
            <label>Nom de l'établissement *</label>
            <input value={form.nom} onChange={(e) => set("nom", e.target.value)} required />
          </div>
          <div className="champ">
            <label>Identifiant technique * (minuscules, ex. ecole2)</label>
            <input value={form.schema} onChange={(e) => setSchema(e.target.value)} required />
          </div>
          <div className="champ">
            <label>Ville</label>
            <input value={form.ville} onChange={(e) => set("ville", e.target.value)} />
          </div>
          <div className="champ">
            <label>Domaine d'accès *</label>
            <input value={form.domaine} onChange={(e) => set("domaine", e.target.value)} required />
          </div>
          <div className="champ">
            <label>Identifiant du directeur *</label>
            <input value={form.admin_username} onChange={(e) => set("admin_username", e.target.value)} required />
          </div>
          <div className="champ">
            <label>Mot de passe du directeur *</label>
            <input type="password" value={form.admin_password} onChange={(e) => set("admin_password", e.target.value)} required />
          </div>
        </div>
        <div className="formulaire-actions">
          <button type="submit" className="btn-primaire" disabled={envoi}>
            {envoi ? "Création… (quelques secondes)" : "Créer l'établissement"}
          </button>
        </div>
      </form>

      <h3 style={{ marginTop: 28, marginBottom: 8 }}>Établissements existants</h3>
      <table className="tableau">
        <thead>
          <tr>
            <th>Nom</th>
            <th>Identifiant</th>
            <th>Ville</th>
            <th>Domaine(s)</th>
            <th>Active</th>
          </tr>
        </thead>
        <tbody>
          {ecoles.length === 0 && (
            <tr><td colSpan="5" className="vide">Aucun établissement.</td></tr>
          )}
          {ecoles.map((e) => (
            <tr key={e.id}>
              <td>{e.nom}</td>
              <td>{e.schema_name}</td>
              <td>{e.ville}</td>
              <td>{(e.domaines || []).join(", ") || "—"}</td>
              <td>{e.active ? "Oui" : "Non"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
