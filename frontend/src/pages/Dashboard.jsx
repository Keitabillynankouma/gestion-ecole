import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api/client";
import { useAuth } from "../auth/AuthContext";

// roles undefined = visible par tous. DIRECTION et superuser voient tout.
const CARTES = [
  { cle: "eleves", label: "Élèves", endpoint: "/eleves/eleves/", icone: "🎓", couleur: "#4f46e5", roles: ["SECRETARIAT"] },
  { cle: "classes", label: "Classes", endpoint: "/eleves/classes/", icone: "🏫", couleur: "#059669", roles: ["SECRETARIAT"] },
  { cle: "enseignants", label: "Enseignants", endpoint: "/personnel/enseignants/", icone: "👩‍🏫", couleur: "#d97706", roles: ["SECRETARIAT"] },
  { cle: "inscriptions", label: "Inscriptions", endpoint: "/eleves/inscriptions/", icone: "📝", couleur: "#0891b2", roles: ["SECRETARIAT"] },
  { cle: "paiements", label: "Paiements", endpoint: "/paiements/paiements/", icone: "💰", couleur: "#16a34a", roles: ["COMPTABLE"] },
  { cle: "salaires", label: "Salaires versés", endpoint: "/paiements/salaires/", icone: "🧾", couleur: "#9333ea", roles: ["COMPTABLE"] },
];

function peutVoir(roles, u) {
  if (!u) return false;
  if (u.is_superuser || u.role === "DIRECTION") return true;
  if (!roles) return true;
  return roles.includes(u.role);
}

export default function Dashboard() {
  const { utilisateur } = useAuth();
  const [stats, setStats] = useState({});

  const estEnseignant =
    utilisateur && !utilisateur.is_superuser && utilisateur.role === "ENSEIGNANT";

  const cartesVisibles = CARTES.filter((c) => peutVoir(c.roles, utilisateur));

  useEffect(() => {
    if (estEnseignant) return; // pas de statistiques pour l'enseignant
    cartesVisibles.forEach((c) => {
      api
        .get(c.endpoint)
        .then(({ data }) => {
          const valeur = data.count ?? (Array.isArray(data) ? data.length : 0);
          setStats((prev) => ({ ...prev, [c.cle]: valeur }));
        })
        .catch(() => setStats((prev) => ({ ...prev, [c.cle]: "—" })));
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [utilisateur]);

  const prenom = utilisateur ? utilisateur.first_name || utilisateur.username : "";

  return (
    <div>
      <div className="tdb-accueil">
        <h2>Bienvenue{prenom ? `, ${prenom}` : ""} 👋</h2>
        <p>
          {estEnseignant
            ? "Accédez directement à vos tâches."
            : "Vue d'ensemble de votre établissement."}
        </p>
      </div>

      {estEnseignant ? (
        <div className="cartes">
          <Link to="/saisie-notes" className="carte carte-action" style={{ borderTopColor: "#4f46e5" }}>
            <span className="carte-icone">✏️</span>
            <span className="carte-label">Saisir les notes</span>
          </Link>
          <Link to="/bulletin" className="carte carte-action" style={{ borderTopColor: "#059669" }}>
            <span className="carte-icone">📄</span>
            <span className="carte-label">Bulletins</span>
          </Link>
        </div>
      ) : (
        <div className="cartes">
          {cartesVisibles.map((c) => (
            <div key={c.cle} className="carte" style={{ borderTopColor: c.couleur }}>
              <span className="carte-icone">{c.icone}</span>
              <span className="carte-valeur">{stats[c.cle] ?? "…"}</span>
              <span className="carte-label">{c.label}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
