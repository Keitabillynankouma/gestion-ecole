import { createContext, useContext, useEffect, useState } from "react";
import api from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [utilisateur, setUtilisateur] = useState(null);
  const [authentifie, setAuthentifie] = useState(
    () => !!localStorage.getItem("access")
  );

  async function connexion(username, password) {
    const { data } = await api.post("/auth/token/", { username, password });
    localStorage.setItem("access", data.access);
    localStorage.setItem("refresh", data.refresh);
    setAuthentifie(true);
    await chargerProfil();
  }

  async function chargerProfil() {
    try {
      const { data } = await api.get("/comptes/utilisateurs/moi/");
      setUtilisateur(data);
    } catch {
      setUtilisateur(null);
    }
  }

  // Recharge le profil au démarrage si un jeton est présent (ex. après refresh)
  useEffect(() => {
    if (authentifie && !utilisateur) {
      chargerProfil();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function deconnexion() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    setAuthentifie(false);
    setUtilisateur(null);
  }

  return (
    <AuthContext.Provider
      value={{ utilisateur, authentifie, connexion, deconnexion, chargerProfil }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
