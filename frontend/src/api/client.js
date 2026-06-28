import axios from "axios";

// Détermine l'URL de l'API.
// En multi-tenant, l'API est sur le MÊME sous-domaine que le frontend,
// mais sur le port 8000 (ex. ecole1.localhost:8000).
function baseURL() {
  if (import.meta.env.VITE_API_BASE) return import.meta.env.VITE_API_BASE;
  // En développement, le backend tourne sur le port 8000.
  if (import.meta.env.DEV) {
    const { protocol, hostname } = window.location;
    return `${protocol}//${hostname}:8000/api`;
  }
  // En production, le frontend et l'API sont servis par le même domaine.
  return "/api";
}

const api = axios.create({ baseURL: baseURL() });

// Ajoute automatiquement le jeton JWT à chaque requête
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Si le jeton est expiré (401), renvoie vers la page de connexion
api.interceptors.response.use(
  (res) => res,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem("access");
      localStorage.removeItem("refresh");
      if (window.location.pathname !== "/connexion") {
        window.location.href = "/connexion";
      }
    }
    return Promise.reject(error);
  }
);

// Télécharge un fichier protégé (PDF) en envoyant le jeton d'authentification,
// puis déclenche le téléchargement / l'ouverture dans le navigateur.
export async function telechargerFichier(url, params, nomFichier) {
  const { data } = await api.get(url, { params, responseType: "blob" });
  const blobUrl = window.URL.createObjectURL(new Blob([data], { type: "application/pdf" }));
  const lien = document.createElement("a");
  lien.href = blobUrl;
  lien.setAttribute("download", nomFichier || "document.pdf");
  document.body.appendChild(lien);
  lien.click();
  lien.remove();
  window.URL.revokeObjectURL(blobUrl);
}

// Construit l'URL absolue d'un média (logo, photo) selon l'environnement.
export function urlMedia(chemin) {
  if (!chemin) return null;
  if (chemin.startsWith("http")) return chemin;
  if (import.meta.env.DEV) {
    const { protocol, hostname } = window.location;
    return `${protocol}//${hostname}:8000${chemin}`;
  }
  return chemin; // production : même domaine
}

// Ouvre un sélecteur de fichier image et l'envoie en PATCH (multipart) sur l'URL donnée.
export function choisirEtEnvoyerImage(patchUrl, champ = "photo", onDone) {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = "image/*";
  input.onchange = async () => {
    if (!input.files || !input.files.length) return;
    const fd = new FormData();
    fd.append(champ, input.files[0]);
    try {
      await api.patch(patchUrl, fd, { headers: { "Content-Type": "multipart/form-data" } });
      window.alert("Photo enregistrée.");
      if (onDone) onDone();
    } catch {
      window.alert("Échec de l'envoi de la photo.");
    }
  };
  input.click();
}

export default api;
