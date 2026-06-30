import { useEffect, useState } from "react";
import { Outlet, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import api, { urlMedia } from "../api/client";

// roles undefined = visible par tous. Sinon, liste des rôles autorisés
// (DIRECTION et superutilisateur voient toujours tout).
const GROUPES = [
  {
    titre: "Scolarité",
    liens: [
      { to: "/inscrire", label: "Inscrire un élève", roles: ["SECRETARIAT"] },
      { to: "/r/eleves", label: "Élèves" },
      { to: "/r/inscriptions", label: "Inscriptions", roles: ["SECRETARIAT"] },
      { to: "/r/classes", label: "Classes" },
      { to: "/r/niveaux", label: "Niveaux", roles: ["SECRETARIAT"] },
      { to: "/r/annees", label: "Années scolaires", roles: ["SECRETARIAT"] },
    ],
  },
  {
    titre: "Personnel",
    liens: [
      { to: "/r/enseignants", label: "Enseignants", roles: ["SECRETARIAT"] },
      { to: "/r/administratifs", label: "Administratifs", roles: ["SECRETARIAT"] },
    ],
  },
  {
    titre: "Notes",
    liens: [
      { to: "/r/matieres", label: "Matières", roles: ["SECRETARIAT", "ENSEIGNANT"] },
      { to: "/coefficients", label: "Coefficients (par classe)", roles: ["SECRETARIAT"] },
      { to: "/r/trimestres", label: "Trimestres", roles: ["SECRETARIAT"] },
      { to: "/r/evaluations", label: "Évaluations", roles: ["SECRETARIAT", "ENSEIGNANT"] },
      { to: "/saisie-notes", label: "Saisie notes (classe)", roles: ["ENSEIGNANT"] },
      { to: "/r/notes", label: "Notes (détail)", roles: ["ENSEIGNANT"] },
      { to: "/bulletin", label: "Bulletins" },
    ],
  },
  {
    titre: "Présences",
    liens: [
      { to: "/saisie-presences", label: "Saisie présences (classe)", roles: ["SECRETARIAT", "ENSEIGNANT"] },
      { to: "/r/presences", label: "Présences (détail)", roles: ["SECRETARIAT", "ENSEIGNANT"] },
    ],
  },
  {
    titre: "Paiements",
    liens: [
      { to: "/r/frais", label: "Frais de scolarité", roles: ["COMPTABLE"] },
      { to: "/r/paiements", label: "Paiements élèves", roles: ["COMPTABLE"] },
      { to: "/r/salaires", label: "Salaires du personnel", roles: ["COMPTABLE"] },
      { to: "/recap-salaires", label: "Récap. salaires (mois)", roles: ["COMPTABLE"] },
      { to: "/situation", label: "Situation financière", roles: ["COMPTABLE"] },
    ],
  },
  {
    titre: "Administration",
    liens: [
      { to: "/mon-ecole", label: "Mon école", roles: [] },
      { to: "/r/utilisateurs", label: "Utilisateurs", roles: [] },
      { to: "/etablissements", label: "Établissements", superOnly: true },
    ],
  },
];

function peutVoir(lien, u) {
  if (!u) return false;
  if (lien.superOnly) return !!u.is_superuser; // réservé au super-administrateur
  if (u.is_superuser || u.role === "DIRECTION") return true;
  if (!lien.roles) return true; // visible par tous les connectés
  return lien.roles.includes(u.role);
}

export default function Layout() {
  const { utilisateur, deconnexion } = useAuth();
  const navigate = useNavigate();
  const [ecole, setEcole] = useState(null);

  useEffect(() => {
    api.get("/comptes/ecole/").then(({ data }) => setEcole(data)).catch(() => {});
  }, []);

  function seDeconnecter() {
    deconnexion();
    navigate("/connexion");
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="logo">
          {ecole && ecole.logo ? (
            <img src={urlMedia(ecole.logo)} alt="Logo" className="logo-img" />
          ) : (
            <span className="logo-emoji">🎓</span>
          )}
          <span className="logo-nom">{(ecole && ecole.nom) || "Gestion École"}</span>
        </div>
        <nav>
          <NavLink to="/" end className="lien">
            Tableau de bord
          </NavLink>
          {GROUPES.map((g) => {
            const liens = g.liens.filter((l) => peutVoir(l, utilisateur));
            if (liens.length === 0) return null;
            return (
              <div className="nav-groupe" key={g.titre}>
                <div className="nav-groupe-titre">{g.titre}</div>
                {liens.map((l) => (
                  <NavLink key={l.to} to={l.to} className="lien">
                    {l.label}
                  </NavLink>
                ))}
              </div>
            );
          })}
        </nav>
      </aside>
      <div className="contenu">
        <header className="entete">
          <span>{utilisateur ? `${utilisateur.username} (${utilisateur.role || ""})` : ""}</span>
          <button onClick={seDeconnecter}>Déconnexion</button>
        </header>
        <main className="page">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
