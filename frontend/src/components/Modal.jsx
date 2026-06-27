export default function Modal({ titre, onClose, children }) {
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-entete">
          <h3>{titre}</h3>
          <button className="modal-fermer" onClick={onClose} aria-label="Fermer">
            ×
          </button>
        </div>
        <div className="modal-corps">{children}</div>
      </div>
    </div>
  );
}
