import { useState, useEffect } from "react"
import type { Screen } from "../types"
import { AppHeader } from "../components/common/AppHeader"
import { BottomNav } from "../components/common/BottomNav"
import { Icon } from "../components/common/Icon"
import { UiButton } from "../components/common/UiButton"
import { WorkshopDialog } from "../components/WorkshopDialog"
import { getMatches, getSchedule, getWorkshops, enrollWorkshop, limaDay, type Clase, type Taller } from "../api"
import { useAuth } from "../auth"

export function Home({ onNavigate, userId }: { onNavigate: (screen: Screen) => void; userId: number }) {
  const { user } = useAuth()
  const [classes, setClasses] = useState<Clase[]>([])
  const [workshops, setWorkshops] = useState<Taller[]>([])
  const [matchCount, setMatchCount] = useState(0)
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(true)
  const [selectedId, setSelectedId] = useState<number>()
  const [enrolling, setEnrolling] = useState(false)
  const [workshopError, setWorkshopError] = useState("")
  const [clock, setClock] = useState(() => new Date())
  useEffect(() => {
    const timer = window.setInterval(() => setClock(new Date()), 30000)
    return () => window.clearInterval(timer)
  }, [])
  useEffect(() => {
    let active = true
    async function load() {
      const results = await Promise.allSettled([getSchedule(), getWorkshops(), getMatches(userId)])
      if (!active) return
      const [schedule, catalog, matches] = results
      if (schedule.status === "fulfilled") setClasses(schedule.value)
      if (catalog.status === "fulfilled") setWorkshops(catalog.value)
      if (matches.status === "fulfilled") setMatchCount(matches.value.filter(item => item.zona_cercana).length)
      const failure = results.find(item => item.status === "rejected")
      if (failure?.status === "rejected") setError(failure.reason.message)
      setLoading(false)
    }
    load()
    return () => { active = false }
  }, [userId])
  const time = clock.toLocaleTimeString("en-GB", { timeZone: "America/Lima", hour: "2-digit", minute: "2-digit", hourCycle: "h23" })
  const today = classes.filter(item => item.dia === limaDay())
  const remaining = today.filter(item => item.fin.slice(0, 5) > time).length
  const selected = workshops.find(item => item.id === selectedId)
  async function toggleEnrollment() {
    if (!selected || enrolling) return
    setEnrolling(true); setWorkshopError("")
    try {
      await enrollWorkshop(selected.id, selected.inscrito)
      setWorkshops(await getWorkshops())
    } catch (reason) { setWorkshopError(reason instanceof Error ? reason.message : "No se pudo guardar tu inscripción") }
    finally { setEnrolling(false) }
  }
  return <main className="app-page screen-enter">
    <AppHeader />
    <section className="home-content">
      {error && <p className="form-error" role="alert">{error}</p>}
      <div className="greeting">
        <div className="eyebrow">{clock.toLocaleDateString("es-PE", { weekday: "long", day: "numeric", month: "long", timeZone: "America/Lima" }).toUpperCase()}</div>
        <div className="page-title">Hola, {user?.nombre.split(" ")[0]} <span>›</span></div>
        <p>{matchCount > 0 ? `Hay ${matchCount} estudiante${matchCount !== 1 ? "s" : ""} en zonas cercanas.` : "Conecta con tu comunidad en la UNI."}</p>
      </div>
      <div className="section-heading">
        <div><div className="section-title">Mi horario hoy</div><span className="section-caption">{loading ? "Cargando…" : `${remaining} clase${remaining !== 1 ? "s" : ""} pendiente${remaining !== 1 ? "s" : ""}`}</span></div>
        <UiButton className="text-button" onClick={() => onNavigate("schedule")}>Ver horario</UiButton>
      </div>
      <div className="class-scroller">
        {today.map((item, index) => <article key={item.id} className={`class-card class-card--${index % 2 ? "lime" : "blue"}`}>
          <div className="class-card__stripe" />
          <div className="class-card__time"><Icon name="clock" size={16} />{item.inicio.slice(0, 5)} — {item.fin.slice(0, 5)}</div>
          <div className="class-card__title">{item.curso}</div>
          <div className="class-card__place"><Icon name="pin" size={16} />{item.aula}</div>
          <div className="class-card__tag">{item.fin.slice(0, 5) <= time ? "FINALIZADA" : item.inicio.slice(0, 5) <= time ? "EN CURSO" : "PRÓXIMA CLASE"}</div>
        </article>)}
        {!loading && today.length === 0 && <div className="home-empty-schedule"><Icon name="calendar" size={24} /><p>No tienes clases registradas para hoy.</p><UiButton className="text-button" onClick={() => onNavigate("schedule")}>Registrar mi horario →</UiButton></div>}
      </div>
      <div className="section-heading events-heading"><div><div className="section-title">Talleres de tecnología</div><span className="section-caption">Aprende, crea y comparte en la UNI</span></div><Icon name="sparkles" size={22} /></div>
      <div className="event-list">
        {workshops.map((item, index) => <UiButton key={item.id} className={`event-card workshop-card ${index ? "event-card--small" : ""}`} ariaLabel={`Ver taller ${item.titulo}`} onClick={() => { setSelectedId(item.id); setWorkshopError("") }}>
          <img src={item.imagen} alt={`Ilustración de ${item.categoria.toLowerCase()}`} />
          <div className="event-card__overlay" />
          <div className="workshop-badge">{item.inscrito ? "INSCRITO" : "TALLER"}</div>
          <div className="event-card__content"><div className="event-category">{item.categoria}</div><div className="event-title">{item.titulo}</div><div className="event-location">{item.lugar}</div></div>
        </UiButton>)}
      </div>
    </section>
    <BottomNav active="home" onNavigate={onNavigate} />
    {selected && <WorkshopDialog workshop={selected} busy={enrolling} error={workshopError} onClose={() => setSelectedId(undefined)} onEnroll={toggleEnrollment} />}
  </main>
}
