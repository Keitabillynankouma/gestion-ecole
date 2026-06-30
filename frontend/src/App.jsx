import { Routes, Route, Navigate, useParams } from "react-router-dom";
import { useAuth } from "./auth/AuthContext";
import Layout from "./components/Layout";
import ResourcePage from "./components/ResourcePage";
import resources from "./config/resources";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Bulletin from "./pages/Bulletin";
import Coefficients from "./pages/Coefficients";
import Situation from "./pages/Situation";
import SaisieNotes from "./pages/SaisieNotes";
import SaisiePresences from "./pages/SaisiePresences";
import Inscrire from "./pages/Inscrire";
import MonEcole from "./pages/MonEcole";
import RecapSalaires from "./pages/RecapSalaires";
import Etablissements from "./pages/Etablissements";

// Protège les routes : redirige vers la connexion si non authentifié
function RoutePrivee({ children }) {
  const { authentifie } = useAuth();
  return authentifie ? children : <Navigate to="/connexion" replace />;
}

// Rend la page CRUD correspondant à la clé de l'URL (/r/<cle>)
function RessourceRoute() {
  const { cle } = useParams();
  const config = resources[cle];
  if (!config) return <p>Ressource inconnue.</p>;
  // key force le remontage du composant quand on change de ressource
  return <ResourcePage key={cle} config={config} />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/connexion" element={<Login />} />
      <Route
        path="/"
        element={
          <RoutePrivee>
            <Layout />
          </RoutePrivee>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="r/:cle" element={<RessourceRoute />} />
        <Route path="bulletin" element={<Bulletin />} />
        <Route path="coefficients" element={<Coefficients />} />
        <Route path="situation" element={<Situation />} />
        <Route path="saisie-notes" element={<SaisieNotes />} />
        <Route path="saisie-presences" element={<SaisiePresences />} />
        <Route path="inscrire" element={<Inscrire />} />
        <Route path="mon-ecole" element={<MonEcole />} />
        <Route path="recap-salaires" element={<RecapSalaires />} />
        <Route path="etablissements" element={<Etablissements />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
