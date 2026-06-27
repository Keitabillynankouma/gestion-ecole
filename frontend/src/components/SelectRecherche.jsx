import { useEffect, useRef, useState } from "react";

/**
 * Liste déroulante avec champ de recherche, pratique quand il y a beaucoup
 * d'options (élèves, enseignants…).
 * Props :
 *   options : [{ id, label }]
 *   value   : id sélectionné (string)
 *   onChange: (id) => void
 */
export default function SelectRecherche({ options, value, onChange, placeholder }) {
  const [ouvert, setOuvert] = useState(false);
  const [recherche, setRecherche] = useState("");
  const ref = useRef(null);

  const selection = options.find((o) => String(o.id) === String(value));

  useEffect(() => {
    function clicAilleurs(e) {
      if (ref.current && !ref.current.contains(e.target)) setOuvert(false);
    }
    document.addEventListener("mousedown", clicAilleurs);
    return () => document.removeEventListener("mousedown", clicAilleurs);
  }, []);

  const filtrees = recherche
    ? options.filter((o) => (o.label || "").toLowerCase().includes(recherche.toLowerCase()))
    : options;

  function choisir(id) {
    onChange(id);
    setOuvert(false);
    setRecherche("");
  }

  return (
    <div className="select-recherche" ref={ref}>
      <div className="select-recherche-champ" onClick={() => setOuvert((o) => !o)}>
        {selection ? (
          <span>{selection.label}</span>
        ) : (
          <span className="sr-placeholder">{placeholder || "— choisir —"}</span>
        )}
        <span className="sr-fleche">▾</span>
      </div>

      {ouvert && (
        <div className="select-recherche-liste">
          <input
            autoFocus
            className="select-recherche-input"
            placeholder="Rechercher…"
            value={recherche}
            onChange={(e) => setRecherche(e.target.value)}
          />
          <div className="select-recherche-options">
            <div className="sr-option" onClick={() => choisir("")}>
              — aucun —
            </div>
            {filtrees.slice(0, 200).map((o) => (
              <div key={o.id} className="sr-option" onClick={() => choisir(String(o.id))}>
                {o.label}
              </div>
            ))}
            {filtrees.length === 0 && <div className="sr-option sr-vide">Aucun résultat</div>}
          </div>
        </div>
      )}
    </div>
  );
}
