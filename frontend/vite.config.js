import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Le serveur de développement écoute sur tous les sous-domaines *.localhost
// pour permettre l'accès multi-écoles (ex. ecole1.localhost:5173).
export default defineConfig({
  plugins: [react()],
  server: {
    // Écoute sur toutes les interfaces (IPv4 incluse) pour que les
    // sous-domaines *.localhost (résolus en 127.0.0.1) soient accessibles.
    host: true,
    port: 5173,
    strictPort: true,
    // Autorise les sous-domaines par école (ecole1.localhost, etc.)
    allowedHosts: [".localhost"],
  },
});
