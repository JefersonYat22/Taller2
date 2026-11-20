import { useEffect, useState } from "react"
import type { Screen } from "../types"
import { Logo } from "../components/common/Logo"
import { BottomNav } from "../components/common/BottomNav"
import { Icon } from "../components/common/Icon"
import { UiButton } from "../components/common/UiButton"
import { InteractiveCampusMap } from "../components/InteractiveCampusMap"
import { getMatches, getUserLocation, updateUserLocation, getUserAvailability, getCampusZones, setSocialMode as saveSocialMode, type CampusZone, type MatchItem } from "../api"

export function MapScreen({ onNavigate, onOpenProfile, onOpenChat, userId }: {
  onNavigate: (screen: Screen) => void
  onOpenProfile: (userId: number) => void
  onOpenChat: (userId: number) => void
  userId: number
}) {
  const [zones, setZones] = useState<CampusZone[]>([])
  const [selectedLocation, setSelectedLocation] = useState("")
  const [socialMode, setSocialMode] = useState(false)
  const [matches, setMatches] = useState<MatchItem[]>([])
  const [selectedId, setSelectedId] = useState<number>()
  const [locationOpen, setLocationOpen] = useState(false)
  const [saving, setSaving] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [refreshError, setRefreshError] = useState("")
  const [filter, setFilter] = useState("Aulas")
  const [nearbyOnly, setNearbyOnly] = useState(true)
  useEffect(() => {
    let active = true
    Promise.all([getCampusZones(), getUserLocation(userId), getUserAvailability(userId)]).then(([catalog, location, availability]) => {
      if (!active) return
      setZones(catalog)
      setSelectedLocation(location?.lugar || "")
      setSocialMode(!!location?.activo && !!availability?.activo && !!availability?.disponible)
    }).catch(reason => { if (active) setError(reason.message) }).finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [userId])
  useEffect(() => {
    if (!socialMode) { setMatches([]); setSelectedId(undefined); return }
    let active = true
    let timer: number
    async function refresh() {
      try {
        const items = await getMatches(userId)
        if (active) { setMatches(items); setRefreshError("") }
      } catch (reason) { if (active) setRefreshError(reason instanceof Error ? reason.message : "No se pudo actualizar el mapa") }
      finally { if (active) timer = window.setTimeout(refresh, 3000) }
    }
    refresh()
    return () => { active = false; window.clearTimeout(timer) }
  }, [userId, socialMode, selectedLocation])
  const ownZone = zones.find(zone => zone.nombre === selectedLocation)
  const visible = matches.filter(item => item.map_x != null && item.map_y != null && (!nearbyOnly || item.zona_cercana))
  const selected = visible.find(item => item.id === selectedId)
  async function toggle() {
    if (loading || saving) return
    if (!socialMode && !ownZone) { setLocationOpen(true); setError("Elige tu zona del campus antes de activar el Modo Social."); return }
    setSaving(true); setError("")
    try { await saveSocialMode(userId, !socialMode, selectedLocation); setSocialMode(!socialMode) }
    catch (reason) { setError(reason instanceof Error ? reason.message : "No se pudo cambiar el Modo Social") }
    finally { setSaving(false) }
  }
  async function choosePlace(zone: CampusZone) {
    if (saving) return
    setSaving(true); setError("")
    try {
      await updateUserLocation(userId, { lugar: zone.nombre, activo: socialMode })
      setSelectedLocation(zone.nombre); setLocationOpen(false); setSelectedId(undefined)
    } catch (reason) { setError(reason instanceof Error ? reason.message : "No se pudo guardar tu ubicación") }
    finally { setSaving(false) }
  }
  return <main className="map-page screen-enter">
    <div className="map-canvas">
      <InteractiveCampusMap zones={zones} students={socialMode ? visible : []} ownZone={ownZone} category={filter} onSelect={item => { setSelectedId(item.id); setLocationOpen(false) }} />
      <div className="map-top">
        <div className="map-brand-row"><Logo compact /><div className="campus-pill"><span />CAMPUS UNI · FIIS</div></div>
        <div className="social-toggle-card">
          <div className="social-toggle-card__icon"><Icon name="sparkles" size={18} /></div>
          <div className="social-toggle-card__copy"><strong>Modo Social</strong><span>{socialMode ? "Compartes la zona que elegiste" : "Tu ubicación está oculta"}</span></div>
          <UiButton ariaLabel={socialMode ? "Desactivar modo social" : "Activar modo social"} disabled={loading || saving} className={`toggle ${socialMode ? "toggle--on" : ""}`} onClick={toggle}><span /></UiButton>
        </div>
        <UiButton ariaLabel="Seleccionar ubicación actual" className={`search-bar ${locationOpen ? "search-bar--open" : ""}`} disabled={loading || saving} onClick={() => { setLocationOpen(true); setSelectedId(undefined) }}>
          <Icon name="pin" size={21} /><span className="search-bar__copy"><strong>¿Dónde te encuentras?</strong><small>{selectedLocation || "Selecciona un lugar del campus"}</small></span><Icon name="chevron" size={18} />
        </UiButton>
        <div className="filter-row">{["Aulas", "Zonas de estudio", "Eventos"].map(label => <UiButton key={label} className={`filter-chip ${filter === label ? "filter-chip--active" : ""}`} onClick={() => setFilter(label)}>{label}</UiButton>)}</div>
        <div className="map-proximity"><UiButton className="proximity-button" ariaLabel={nearbyOnly ? "Mostrar todo el campus" : "Mostrar solo zonas cercanas"} onClick={() => { setNearbyOnly(!nearbyOnly); setSelectedId(undefined) }}>{nearbyOnly ? "Zonas cercanas" : "Todo el campus"} ▾</UiButton><span>{socialMode ? `${visible.length} estudiante${visible.length === 1 ? "" : "s"}` : "Modo Social desactivado"}</span></div>
      </div>
      {locationOpen && <><div className="location-backdrop" onClick={() => setLocationOpen(false)} /><div className="location-sheet" role="dialog" aria-modal="true" aria-label="Seleccionar ubicación actual">
        <div className="sheet-handle" /><div className="location-sheet__header"><div><strong>¿Dónde te encuentras?</strong><span>Tu zona se guarda al seleccionarla</span></div><UiButton className="location-sheet__close" ariaLabel="Cerrar selector de ubicación" disabled={saving} onClick={() => setLocationOpen(false)}>×</UiButton></div>
        <div className="location-sheet__options">{zones.map(zone => <UiButton key={zone.nombre} className={`location-option ${selectedLocation === zone.nombre ? "location-option--selected" : ""}`} disabled={saving} onClick={() => choosePlace(zone)}><span>{zone.nombre}</span>{selectedLocation === zone.nombre && <Icon name="check" size={16} />}</UiButton>)}</div>
      </div></>}
      {selected && !locationOpen && <div className="map-profile-sheet">
        <div className="sheet-handle" />
        <div className="map-profile-sheet__top"><img src={selected.foto || "/avatar.svg"} alt="" /><div className="map-profile-sheet__identity"><strong>{selected.nombre}</strong><span>{selected.carrera || "Estudiante UNI"}</span><div className="profile-location"><Icon name="pin" size={14} /><span>{selected.ubicacion}</span></div></div><UiButton className="sheet-close" ariaLabel="Cerrar tarjeta" onClick={() => setSelectedId(undefined)}>×</UiButton></div>
        <div className="common-pill"><Icon name="sparkles" size={14} />{selected.intereses_comunes.length ? `En común: ${selected.intereses_comunes.join(", ")}` : "Conecta con alguien del campus"}</div>
        <p className="map-profile-description">{selected.descripcion || "Este estudiante aún no ha añadido una descripción."}</p>
        <div className="map-person-actions"><UiButton className="sheet-action" onClick={() => onOpenProfile(selected.id)}>Ver perfil<Icon name="arrow" size={17} /></UiButton><UiButton className="primary-button" onClick={() => onOpenChat(selected.id)}><Icon name="chat" size={17} />Enviar mensaje</UiButton></div>
      </div>}
      <div className="map-attribution">Plano del campus · ubicación elegida por cada estudiante</div>
      {(error || refreshError) && <p className="map-error form-error" role="alert">{error || refreshError}</p>}
      {loading && <div className="map-loading" role="status">Cargando campus…</div>}
    </div>
    <BottomNav active="map" onNavigate={onNavigate} />
  </main>
}
