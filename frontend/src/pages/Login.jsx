import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export default function Login() {
  const { connexion } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [erreur, setErreur] = useState("");

  async function soumettre(e) {
    e.preventDefault();
    setErreur("");
    try {
      await connexion(username, password);
      navigate("/");
    } catch {
      setErreur("Identifiants incorrects.");
    }
  }

  return (
    <div className="login-page">
      <form className="login-card" onSubmit={soumettre}>
        <h1>🎓 Gestion École</h1>
        <p className="sous-titre">Connectez-vous à votre établissement</p>
        <label>Identifiant</label>
        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="Votre identifiant"
          required
        />
        <label>Mot de passe</label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        {erreur && <p className="erreur">{erreur}</p>}
        <button type="submit">Se connecter</button>
      </form>
    </div>
  );
}
