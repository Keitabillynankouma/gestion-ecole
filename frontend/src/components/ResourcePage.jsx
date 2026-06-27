import { useEffect, useMemo, useState } from "react";
import api from "../api/client";
import Modal from "./Modal";
import SelectRecherche from "./SelectRecherche";

// Transforme une erreur DRF en message lisible
function formatError(err) {
  const data = err?.response?.data;
  if (!data) return "Une erreur est survenue.";
  if (typeof data === "string") return data;
  if (data.detail) return data.detail;
  try {
    return Object.entries(data)
      .map(([champ, msgs]) => `${champ} : ${Array.isArray(msgs) ? msgs.join(", ") : msgs}`)
      .join(" | ");
  } catch {
    return "Une erreur est survenue.";
  }
}

export default function ResourcePage({ config }) {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState({});
  const [refOptions, setRefOptions] = useState({});
  const [error, setError] = useState("");

  const refFields = useMemo(
    () => config.fields.filter((f) => f.type === "ref" || f.type === "multiref"),
    [config]
  );

  async function load() {
    setLoading(true);
    try {
      const params = config.searchable && search ? { search } : {};
      const { data } = await api.get(config.endpoint, { params });
      setRows(data.results ?? data);
    } catch (e) {
      setError(formatError(e));
    } finally {
      setLoading(false);
    }
  }

  async function loadRefs() {
    const entries = {};
    await Promise.all(
      refFields.map(async (f) => {
        try {
          const { data } = await api.get(f.endpoint);
          entries[f.name] = data.results ?? data;
        } catch {
          entries[f.name] = [];
        }
      })
    );
    setRefOptions(entries);
  }

  useEffect(() => {
    setSearch("");
    load();
    loadRefs();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [config]);

  function valeurVide(f) {
    if (f.type === "multiref") return [];
    if (f.type === "checkbox") return false;
    return "";
  }

  function openCreate() {
    setEditing(null);
    const init = {};
    config.fields.forEach((f) => {
      init[f.name] = valeurVide(f);
    });
    setForm(init);
    setError("");
    setModalOpen(true);
  }

  function openEdit(row) {
    setEditing(row);
    const init = {};
    config.fields.forEach((f) => {
      let v = row[f.name];
      if (v === null || v === undefined) v = valeurVide(f);
      init[f.name] = v;
    });
    setForm(init);
    setError("");
    setModalOpen(true);
  }

  function setField(name, value) {
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  async function submit(e) {
    e.preventDefault();
    setError("");
    const payload = { ...form };
    config.fields.forEach((f) => {
      if (payload[f.name] === "" && !f.required) delete payload[f.name];
    });
    try {
      if (editing) await api.patch(`${config.endpoint}${editing.id}/`, payload);
      else await api.post(config.endpoint, payload);
      setModalOpen(false);
      load();
    } catch (err) {
      setError(formatError(err));
    }
  }

  async function remove(row) {
    if (!window.confirm("Supprimer définitivement cet élément ?")) return;
    try {
      await api.delete(`${config.endpoint}${row.id}/`);
      load();
    } catch (err) {
      window.alert(formatError(err));
    }
  }

  function optionLabel(f, opt) {
    if (typeof f.optionLabel === "function") return f.optionLabel(opt);
    return opt[f.optionLabel] ?? opt.id;
  }

  function renderField(f) {
    const val = form[f.name];
    if (f.type === "ref") {
      const opts = (refOptions[f.name] || []).map((opt) => ({
        id: opt.id,
        label: optionLabel(f, opt),
      }));
      return (
        <SelectRecherche
          options={opts}
          value={val ?? ""}
          onChange={(id) => setField(f.name, id)}
        />
      );
    }
    if (f.type === "multiref") {
      const opts = refOptions[f.name] || [];
      const selected = Array.isArray(val) ? val.map(String) : [];
      const basculer = (id) => {
        const s = new Set(selected);
        const k = String(id);
        if (s.has(k)) s.delete(k);
        else s.add(k);
        setField(f.name, Array.from(s));
      };
      return (
        <div className="multiref">
          {opts.length === 0 && <span className="sr-placeholder">Aucune option disponible</span>}
          {opts.map((opt) => (
            <label key={opt.id} className="multiref-item">
              <input
                type="checkbox"
                checked={selected.includes(String(opt.id))}
                onChange={() => basculer(opt.id)}
              />
              {optionLabel(f, opt)}
            </label>
          ))}
        </div>
      );
    }
    if (f.type === "select") {
      return (
        <select value={val ?? ""} onChange={(e) => setField(f.name, e.target.value)} required={f.required}>
          <option value="">— choisir —</option>
          {f.options.map((o) => (
            <option key={o.value} value={o.value}>
              {o.label}
            </option>
          ))}
        </select>
      );
    }
    if (f.type === "checkbox") {
      return (
        <input type="checkbox" checked={!!val} onChange={(e) => setField(f.name, e.target.checked)} />
      );
    }
    if (f.type === "textarea") {
      return <textarea value={val ?? ""} onChange={(e) => setField(f.name, e.target.value)} />;
    }
    const htmlType =
      f.type === "number" ? "number" : f.type === "date" ? "date" : f.type === "password" ? "password" : "text";
    return (
      <input
        type={htmlType}
        value={val ?? ""}
        onChange={(e) => setField(f.name, e.target.value)}
        required={f.required}
      />
    );
  }

  function renderCell(row, col) {
    const v = row[col.key];
    if (typeof col.render === "function") return col.render(row);
    if (typeof v === "boolean") return v ? "Oui" : "Non";
    return v === null || v === undefined || v === "" ? "—" : String(v);
  }

  return (
    <div>
      <div className="page-entete">
        <h2>{config.title}</h2>
        <button className="btn-primaire" onClick={openCreate}>
          + Ajouter
        </button>
      </div>

      {config.searchable && (
        <form
          className="barre-recherche"
          onSubmit={(e) => {
            e.preventDefault();
            load();
          }}
        >
          <input
            placeholder="Rechercher…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button type="submit">Rechercher</button>
        </form>
      )}

      {error && <p className="erreur">{error}</p>}

      {loading ? (
        <p>Chargement…</p>
      ) : (
        <table className="tableau">
          <thead>
            <tr>
              {config.columns.map((c) => (
                <th key={c.key}>{c.label}</th>
              ))}
              <th style={{ width: 140 }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 && (
              <tr>
                <td colSpan={config.columns.length + 1} className="vide">
                  Aucun élément.
                </td>
              </tr>
            )}
            {rows.map((row) => (
              <tr key={row.id}>
                {config.columns.map((c) => (
                  <td key={c.key}>{renderCell(row, c)}</td>
                ))}
                <td>
                  {(config.rowActions || []).map((a) => (
                    <button
                      key={a.label}
                      className={`btn-lien ${a.danger ? "danger" : ""}`}
                      onClick={() => a.onClick(row)}
                    >
                      {a.label}
                    </button>
                  ))}
                  <button className="btn-lien" onClick={() => openEdit(row)}>
                    Modifier
                  </button>
                  <button className="btn-lien danger" onClick={() => remove(row)}>
                    Suppr.
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {modalOpen && (
        <Modal
          titre={`${editing ? "Modifier" : "Ajouter"} — ${config.singular || config.title}`}
          onClose={() => setModalOpen(false)}
        >
          <form className="formulaire" onSubmit={submit}>
            {config.fields.map((f) => (
              <div className={`champ ${f.type === "checkbox" ? "champ-inline" : ""}`} key={f.name}>
                <label>
                  {f.label}
                  {f.required ? " *" : ""}
                </label>
                {renderField(f)}
              </div>
            ))}
            {error && <p className="erreur">{error}</p>}
            <div className="formulaire-actions">
              <button type="button" onClick={() => setModalOpen(false)}>
                Annuler
              </button>
              <button type="submit" className="btn-primaire">
                Enregistrer
              </button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
