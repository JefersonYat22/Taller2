import { useEffect, useRef } from "react"
import { UiButton } from "./common/UiButton"
import type { Taller } from "../api"

export function WorkshopDialog({ workshop, busy, error, onClose, onEnroll }: { workshop: Taller; busy: boolean; error: string; onClose: () => void; onEnroll: () => void }) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const dialog = ref.current
    dialog?.showModal()
    return () => { dialog?.close() }
  }, [])
  return <dialog ref={ref} className="workshop-dialog" aria-labelledby="workshop-title" onCancel={onClose} onClick={e => { if (e.target === e.currentTarget) onClose() }}>
    <div className="workshop-dialog-content">
      <UiButton className="workshop-close" ariaLabel="Cerrar taller" onClick={onClose}>×</UiButton>
      <img src={workshop.imagen} alt={workshop.categoria} />
      <div className="eyebrow">{workshop.categoria}</div>
      <h2 id="workshop-title" className="section-title">{workshop.titulo}</h2>
      <p>{workshop.descripcion}</p><p>{workshop.lugar}</p><p>{workshop.horario}</p>
      <p>{workshop.participantes} estudiante{workshop.participantes !== 1 ? "s" : ""} inscrito{workshop.participantes !== 1 ? "s" : ""}</p>
      {error && <p className="form-error" role="alert">{error}</p>}
      <UiButton className="primary-button" disabled={busy} onClick={onEnroll}>{busy ? "Guardando…" : workshop.inscrito ? "Cancelar inscripción" : "Inscribirme al taller"}</UiButton>
      {workshop.inscrito && <p className="success-message" role="status">Tu inscripción está guardada.</p>}
    </div>
  </dialog>
}
