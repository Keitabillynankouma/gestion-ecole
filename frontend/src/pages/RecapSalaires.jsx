import { useEffect, useMemo, useState } from "react";
import api, { telechargerFichier } from "../api/client";

export default function RecapSalaires() {
  const [salaires, setSalaires] = useState([]);
  const [periode, setPeriode] = useState("");

  useEffect(() => {
    api.get("/paiements/salaires/").then(({ data }) => setSalaires(data.results ?? data));
  }, []);

  const periodes = useMemo(
    () => Array.from(new Set(salaires.map((s) => s.periode).filter(Boolean))).sort(),
    [salaires]
  );

  const lignes = useMemo(
    () => salaires.filter((s) => s.periode === periode),
    [salaires, periode]
  );

  const total = lignes.reduce((acc, s) => acc + Number(s.montant || 0), 0);

  return (
    <div>
      <h2>Récapitulatif des salaires</h2>
      <div className="barre-recherche">
        <select value={periode} onChange={(e) => setPeriode(e.target.value)}>
          <option value="">— Choisir une période —</option>
          {periodes.map((p) => (
            <option key={p} value={p}>{p}</option>
          ))}
        </select>
        <button
          className="btn-primaire"
          disabled={!periode}
          onClick={() =>
            telechargerFichier("/paiements/salaires/recap/pdf/", { periode }, `recap_salaires_${periode}.pdf`)
          }
        >
          Télécharger PDF
        </button>
      </div>

      {periode && (
        <>
          <table className="tableau">
            <thead>
              <tr>
                <th>Bénéficiaire</th>
                <th>Mode</th>
                <th>Date</th>
                <th style={{ textAlign: "right" }}>Montant (GNF)</th>
              </tr>
            </thead>
            <tbody>
              {lignes.length === 0 && (
                <tr><td colSpan="4" className="vide">Aucun salaire pour cette période.</td></tr>
              )}
              {lignes.map((s) => (
                <tr key={s.id}>
                  <td>{s.beneficiaire}</td>
                  <td>{s.mode_libelle}</td>
                  <td>{s.date_paiement}</td>
                  <td style={{ textAlign: "right" }}>{Number(s.montant).toLocaleString("fr-FR")}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="moyenne-generale">
            {lignes.length} versement(s) — Total : <strong>{total.toLocaleString("fr-FR")} GNF</strong>
          </p>
        </>
      )}
    </div>
  );
}
