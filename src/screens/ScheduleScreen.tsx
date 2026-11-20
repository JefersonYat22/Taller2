import { useEffect, useRef, useState, type FormEvent } from "react"
import type { Screen } from "../types"
import { AppHeader } from "../components/common/AppHeader"
import { BottomNav } from "../components/common/BottomNav"
import { UiButton } from "../components/common/UiButton"
import { Icon } from "../components/common/Icon"
import { getSchedule, saveClass, deleteClass, WEEKDAYS, limaDay, type Clase, type ClaseInput } from "../api"

const emptyClass = (): ClaseInput => ({ curso: "", dia: limaDay(), inicio: "08:00", fin: "09:00", aula: "" })

export function ScheduleScreen({ onNavigate }: { onNavigate: (screen: Screen) => void }) {
  const [classes, setClasses] = useState<Clase[]>([])
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState("")
  const [notice, setNotice] = useState("")
  const [day, setDay] = useState(-1)
  const [formOpen, setFormOpen] = useState(false)
  const [editing, setEditing] = useState<number>()
  const [form, setForm] = useState<ClaseInput>(emptyClass)
  const formRef = useRef<HTMLFormElement>(null)
  useEffect(() => {
    let active = true
    getSchedule().then(items => { if (active) setClasses(items) }).catch(reason => { if (active) setError(reason.message) }).finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [])
  useEffect(() => { if (formOpen) formRef.current?.scrollIntoView({ block: "start" }) }, [formOpen, editing])
  const update = (field: keyof ClaseInput, value: string | number) => setForm(current => ({ ...current, [field]: value }))
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy) return
    setError(""); setNotice("")
    if (form.fin <= form.inicio) { setError("La hora de fin debe ser posterior a la de inicio."); return }
    setBusy(true)
    try {
      const result = await saveClass(form, editing)
      setClasses(items => [...items.filter(item => item.id !== result.id), result].sort((a, b) => a.dia - b.dia || a.inicio.localeCompare(b.inicio)))
      setFormOpen(false); setEditing(undefined); setForm(emptyClass()); setNotice("Clase guardada en tu horario.")
    } catch (reason) { setError(reason instanceof Error ? reason.message : "No se pudo guardar la clase") }
    finally { setBusy(false) }
  }
  async function remove(item: Clase) {
    if (busy || !window.confirm(`¿Eliminar ${item.curso} de tu horario?`)) return
    setBusy(true); setError(""); setNotice("")
    try { await deleteClass(item.id); setClasses(items => items.filter(entry => entry.id !== item.id)); setNotice("Clase eliminada.") }
    catch (reason) { setError(reason instanceof Error ? reason.message : "No se pudo eliminar la clase") }
    finally { setBusy(false) }
  }
  return <main className="app-page screen-enter">
    <AppHeader />
    <section className="schedule-content">
      <div className="eyebrow">TU SEMANA EN LA UNI</div>
      <h1 className="page-title">Mi horario</h1>
      <p className="lead schedule-lead">Registra tus cursos y consulta tus clases de cada día.</p>
      <UiButton className="primary-button" disabled={loading || busy} onClick={() => { setEditing(undefined); setForm(emptyClass()); setFormOpen(true); setError(""); setNotice("") }}><Icon name="calendar" size={18} />Agregar clase</UiButton>
      <div className="schedule-tabs" aria-label="Filtrar horario por día">
        <UiButton className={day === -1 ? "day-tab day-tab--active" : "day-tab"} onClick={() => setDay(-1)}>Semana</UiButton>
        {WEEKDAYS.map((label, index) => <UiButton key={label} className={day === index ? "day-tab day-tab--active" : "day-tab"} ariaLabel={label} onClick={() => setDay(index)}>{label.slice(0, 3)}</UiButton>)}
      </div>
      {error && !formOpen && <p className="form-error" role="alert">{error}</p>}
      {notice && <p className="success-message" role="status">{notice}</p>}
      {formOpen && <form ref={formRef} className="schedule-form" onSubmit={submit}>
        <h2 className="section-title">{editing ? "Editar clase" : "Nueva clase"}</h2>
        <fieldset disabled={busy}>
          <label>Curso<input name="curso" required maxLength={120} value={form.curso} onChange={e => update("curso", e.target.value)} /></label>
          <label>Día<select name="dia" value={form.dia} onChange={e => update("dia", Number(e.target.value))}>{WEEKDAYS.map((label, index) => <option key={label} value={index}>{label}</option>)}</select></label>
          <div className="schedule-times"><label>Inicio<input name="inicio" type="time" required value={form.inicio.slice(0, 5)} onChange={e => update("inicio", e.target.value)} /></label><label>Fin<input name="fin" type="time" required value={form.fin.slice(0, 5)} onChange={e => update("fin", e.target.value)} /></label></div>
          <label>Aula o lugar<input name="aula" required maxLength={100} value={form.aula} onChange={e => update("aula", e.target.value)} placeholder="Ej. FIIS 301" /></label>
          {error && <p className="form-error" role="alert">{error}</p>}
          <UiButton className="primary-button" type="submit" disabled={busy}>{busy ? "Guardando…" : "Guardar clase"}</UiButton>
          <UiButton className="text-button" onClick={() => { setFormOpen(false); setError("") }}>Cancelar</UiButton>
        </fieldset>
      </form>}
      {loading ? <p className="empty-state">Cargando tu horario…</p> : classes.filter(item => day === -1 || item.dia === day).length === 0 ? <p className="empty-state">No tienes clases registradas{day >= 0 ? ` el ${WEEKDAYS[day].toLowerCase()}` : " todavía"}. Agrega tu primera clase.</p> : WEEKDAYS.map((label, index) => {
        const items = classes.filter(item => item.dia === index && (day === -1 || day === index))
        return items.length > 0 && <section key={label} className="schedule-day"><h2 className="section-title">{label}</h2>{items.map(item => <article className="schedule-class" key={item.id}>
          <div className="eyebrow">{item.inicio.slice(0, 5)} — {item.fin.slice(0, 5)}</div>
          <h3>{item.curso}</h3><p><Icon name="pin" size={14} />{item.aula}</p>
          <div className="schedule-class-actions"><UiButton className="text-button" disabled={busy} ariaLabel={`Editar ${item.curso}`} onClick={() => { setEditing(item.id); setForm({ curso: item.curso, dia: item.dia, inicio: item.inicio.slice(0, 5), fin: item.fin.slice(0, 5), aula: item.aula }); setFormOpen(true); setError("") }}>Editar</UiButton><UiButton className="text-button danger-button" disabled={busy} ariaLabel={`Eliminar ${item.curso}`} onClick={() => remove(item)}>Eliminar</UiButton></div>
        </article>)}</section>
      })}
    </section>
    <BottomNav active="schedule" onNavigate={onNavigate} />
  </main>
}
