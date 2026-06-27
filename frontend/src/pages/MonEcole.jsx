import { useEffect, useState } from "react";
import api from "../api/client";

// Construit l'URL absolue du média (servi par le backend sur le port 8000)
function urlMedia(chemin) {
  if (!chemin) return null;
  if (chemin.startsWith("http")) return chemin;
  const { protocol, hostname } = window.location;
  return `${protocol}//${hostname}:8000${chemin}`;
}

const CHAMPS = [
  { name: "nom", label: "Nom de l'école" },
  { name: "sigle", label: "Sigle" },
  { name: "ville", label: "Ville" },
  { name: "commune", label: "Commune / Préfecture" },
  { name: "adresse", label: "Adresse" },
  { name: "telephone", label: "Téléphone" },
  { name: "email", label: "Email" },
];

export default function MonEcole() {
  const [ecole, setEcole] = useState({});
  const [logo, setLogo] = useState(null);
  const [message, setMessage] = useState("");
  const [erreur, setErreur] = useState("");
  const [envoi, setEnvoi] = useState(false);

  function charger() {
    api.get("/comptes/ecole/").then(({ data }) => setEcole(data));
  }
  useEffect(() => {
    charger();
  }, []);

  function set(champ, val) {
    setEcole((p) => ({ ...p, [champ]: val }));
  }

  async function soumettre(e) {
    e.preventDefault();
    setMessage("");
    setErreur("");
    setEnvoi(true);
    try {
      const fd = new FormData();
      CHAMPS.forEach((c) => {
        if (ecole[c.name] !== undefined && ecole[c.name] !== null) {
          fd.append(c.name, ecole[c.name]);
        }
      });
      if (logo) fd.append("logo", logo);
      const { data } = await api.patch("/comptes/ecole/", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setEcole(data);
      setLogo(null);
      setMessage("École mise à jour. Le logo apparaîtra sur les cartes scolaires.");
    } catch (err) {
      setErreur(err?.response?.data?.detail || "Échec de la mise à jour.");
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <div>
      <h2>Mon école</h2>
      <p style={{ color: "var(--texte-doux)", marginTop: 4, marginBottom: 16 }}>
        Ces informations et le logo apparaissent sur les cartes scolaires et les documents.
      </p>

      {message && <p className="info">{message}</p>}
      {erreur && <p className="erreur">{erreur}</p>}

      <form className="formulaire-inscription" onSubmit={soumettre}>
        <div className="grille-2">
          {CHAMPS.map((c) => (
            <div className="champ" key={c.name}>
              <label>{c.label}</label>
              <input value={ecole[c.name] || ""} onChange={(e) => set(c.name, e.target.value)} />
            </div>
          ))}
        </div>

        <div style={{ marginTop: 16, display: "flex", alignItems: "center", gap: 20 }}>
          {ecole.logo && (
            <img
              src={urlMedia(ecole.logo)}
              alt="Logo"
              style={{ width: 70, height: 70, objectFit: "contain", border: "1px solid var(--bordure)", borderRadius: 8, background: "#fff" }}
            />
          )}
          <div className="champ" style={{ flex: 1 }}>
            <label>Logo de l'école (image)</label>
            <input type="file" accept="image/*" onChange={(e) => setLogo(e.target.files[0] || null)} />
          </div>
        </div>

        <div className="formulaire-actions">
          <button type="submit" className="btn-primaire" disabled={envoi}>
            {envoi ? "Enregistrement…" : "Enregistrer"}
          </button>
        </div>
      </form>
    </div>
  );
}
