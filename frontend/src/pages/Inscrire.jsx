import { useEffect, useMemo, useState } from "react";
import api from "../api/client";

const VIDE = {
  matricule: "",
  nom: "",
  prenom: "",
  sexe: "",
  date_naissance: "",
  lieu_naissance: "",
  nom_tuteur: "",
  telephone_tuteur: "",
  adresse: "",
  classe: "",
};

export default function Inscrire() {
  const [classes, setClasses] = useState([]);
  const [annees, setAnnees] = useState([]);
  const [annee, setAnnee] = useState("");
  const [form, setForm] = useState(VIDE);
  const [photo, setPhoto] = useState(null);
  const [message, setMessage] = useState("");
  const [erreur, setErreur] = useState("");
  const [envoi, setEnvoi] = useState(false);

  useEffect(() => {
    api.get("/eleves/classes/").then(({ data }) => setClasses(data.results ?? data));
    api.get("/eleves/annees/").then(({ data }) => {
      const liste = data.results ?? data;
      setAnnees(liste);
      const active = liste.find((a) => a.active) || liste[0];
      if (active) setAnnee(String(active.id));
    });
  }, []);

  // Classes de l'année sélectionnée
  const classesAnnee = useMemo(
    () => classes.filter((c) => String(c.annee) === String(annee)),
    [classes, annee]
  );

  function set(champ, val) {
    setForm((p) => ({ ...p, [champ]: val }));
  }

  async function soumettre(e) {
    e.preventDefault();
    setErreur("");
    setMessage("");
    setEnvoi(true);
    try {
      const { data } = await api.post("/eleves/inscription-rapide/", form);
      if (photo && data.eleve_id) {
        const fd = new FormData();
        fd.append("photo", photo);
        await api.patch(`/eleves/eleves/${data.eleve_id}/`, fd, {
          headers: { "Content-Type": "multipart/form-data" },
        });
      }
      setMessage(`${data.eleve} inscrit(e) en « ${data.classe} ». Il/elle apparaît maintenant dans les élèves.`);
      setForm({ ...VIDE, classe: form.classe });
      setPhoto(null);
    } catch (err) {
      setErreur(err?.response?.data?.detail || "Échec de l'inscription. Vérifiez les champs.");
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <div>
      <h2>Inscrire un élève</h2>
      <p style={{ color: "var(--texte-doux)", marginTop: 4, marginBottom: 16 }}>
        Renseignez l'élève et choisissez sa classe. Il sera créé puis inscrit, et apparaîtra dans la liste des élèves.
      </p>

      {message && <p className="info">{message}</p>}
      {erreur && <p className="erreur">{erreur}</p>}
      {classesAnnee.length === 0 && (
        <p className="erreur">
          Aucune classe pour cette année. Créez d'abord des classes (menu Scolarité → Classes).
        </p>
      )}

      <form className="formulaire-inscription" onSubmit={soumettre}>
        <div className="grille-2">
          <div className="champ">
            <label>Année scolaire *</label>
            <select value={annee} onChange={(e) => { setAnnee(e.target.value); set("classe", ""); }} required>
              <option value="">— choisir —</option>
              {annees.map((a) => (
                <option key={a.id} value={a.id}>{a.libelle}{a.active ? " (en cours)" : ""}</option>
              ))}
            </select>
          </div>
          <div className="champ">
            <label>Classe *</label>
            <select value={form.classe} onChange={(e) => set("classe", e.target.value)} required>
              <option value="">— choisir —</option>
              {classesAnnee.map((c) => (
                <option key={c.id} value={c.id}>{c.nom}</option>
              ))}
            </select>
          </div>

          <div className="champ">
            <label>Matricule *</label>
            <input value={form.matricule} onChange={(e) => set("matricule", e.target.value)} required />
          </div>
          <div className="champ">
            <label>Sexe *</label>
            <select value={form.sexe} onChange={(e) => set("sexe", e.target.value)} required>
              <option value="">— choisir —</option>
              <option value="M">Masculin</option>
              <option value="F">Féminin</option>
            </select>
          </div>
          <div className="champ">
            <label>Nom *</label>
            <input value={form.nom} onChange={(e) => set("nom", e.target.value)} required />
          </div>
          <div className="champ">
            <label>Prénom(s) *</label>
            <input value={form.prenom} onChange={(e) => set("prenom", e.target.value)} required />
          </div>
          <div className="champ">
            <label>Date de naissance *</label>
            <input type="date" value={form.date_naissance} onChange={(e) => set("date_naissance", e.target.value)} required />
          </div>
          <div className="champ">
            <label>Lieu de naissance</label>
            <input value={form.lieu_naissance} onChange={(e) => set("lieu_naissance", e.target.value)} />
          </div>
          <div className="champ">
            <label>Nom du tuteur</label>
            <input value={form.nom_tuteur} onChange={(e) => set("nom_tuteur", e.target.value)} />
          </div>
          <div className="champ">
            <label>Téléphone du tuteur</label>
            <input value={form.telephone_tuteur} onChange={(e) => set("telephone_tuteur", e.target.value)} />
          </div>
          <div className="champ">
            <label>Adresse</label>
            <input value={form.adresse} onChange={(e) => set("adresse", e.target.value)} />
          </div>
          <div className="champ">
            <label>Photo (facultatif)</label>
            <input type="file" accept="image/*" onChange={(e) => setPhoto(e.target.files[0] || null)} />
          </div>
        </div>

        <div className="formulaire-actions">
          <button type="submit" className="btn-primaire" disabled={envoi}>
            {envoi ? "Inscription…" : "Inscrire l'élève"}
          </button>
        </div>
      </form>
    </div>
  );
}
