import { useEffect, useRef, useState, type PointerEvent } from "react"
import { UiButton } from "./common/UiButton"
import type { CampusZone, MatchItem } from "../api"

const WIDTH = 900
const HEIGHT = 1600

export function InteractiveCampusMap({ zones, students, ownZone, category, onSelect }: {
  zones: CampusZone[]
  students: MatchItem[]
  ownZone?: CampusZone
  category: string
  onSelect: (student: MatchItem) => void
}) {
  const svg = useRef<SVGSVGElement>(null)
  const drag = useRef<{ clientX: number; clientY: number; x: number; y: number; matrix: DOMMatrix } | undefined>(undefined)
  const [view, setView] = useState({ x: 225, y: 400, zoom: 2 })
  function bounded(x: number, y: number, zoom: number) {
    return { zoom, x: Math.max(0, Math.min(WIDTH - WIDTH / zoom, x)), y: Math.max(0, Math.min(HEIGHT - HEIGHT / zoom, y)) }
  }
  function zoom(next: number) {
    const value = Math.max(1, Math.min(4, next))
    setView(current => bounded(current.x + WIDTH / current.zoom / 2 - WIDTH / value / 2, current.y + HEIGHT / current.zoom / 2 - HEIGHT / value / 2, value))
  }
  useEffect(() => {
    if (ownZone) setView(bounded(ownZone.x * WIDTH - WIDTH / 4, ownZone.y * HEIGHT - HEIGHT / 4, 2))
  }, [ownZone?.nombre])
  function start(event: PointerEvent<SVGSVGElement>) {
    if ((event.target as Element).closest("[data-marker]")) return
    const matrix = svg.current?.getScreenCTM()?.inverse()
    if (!matrix) return
    const point = new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix)
    drag.current = { clientX: point.x, clientY: point.y, x: view.x, y: view.y, matrix }
    event.currentTarget.setPointerCapture(event.pointerId)
  }
  function move(event: PointerEvent<SVGSVGElement>) {
    if (!drag.current) return
    const point = new DOMPoint(event.clientX, event.clientY).matrixTransform(drag.current.matrix)
    const current = drag.current
    setView(value => bounded(current.x - point.x + current.clientX, current.y - point.y + current.clientY, value.zoom))
  }
  return <>
    <svg ref={svg} className="interactive-campus" viewBox={`${view.x} ${view.y} ${WIDTH / view.zoom} ${HEIGHT / view.zoom}`} aria-label="Mapa interactivo del campus FIIS" onPointerDown={start} onPointerMove={move} onPointerUp={() => { drag.current = undefined }} onPointerCancel={() => { drag.current = undefined }}>
      <image href="/campus-fiis-map.png" width={WIDTH} height={HEIGHT} />
      {zones.filter(zone => zone.categoria === category).map(zone => <g key={zone.nombre} transform={`translate(${zone.x * WIDTH} ${zone.y * HEIGHT})`} className="campus-place"><circle r="15" /><title>{zone.nombre}</title></g>)}
      {ownZone && <g transform={`translate(${ownZone.x * WIDTH} ${ownZone.y * HEIGHT})`} className="campus-own"><circle r="42" opacity=".25" /><circle r="18" /><text y="-47" textAnchor="middle">Tú</text></g>}
      {students.map((student, index) => {
        const colocated = students.filter(item => item.ubicacion === student.ubicacion)
        const offset = colocated.findIndex(item => item.id === student.id)
        const angle = offset * 2.4
        const radius = 50 + Math.floor(offset / 5) * 55
        const x = Math.max(55, Math.min(845, student.map_x! * WIDTH + Math.cos(angle) * radius))
        const y = Math.max(55, Math.min(1545, student.map_y! * HEIGHT + Math.sin(angle) * radius))
        const clip = `student-avatar-${student.id}-${index}`
        return <g key={student.id} data-marker="student" className="campus-student" transform={`translate(${x} ${y})`} role="button" tabIndex={0} aria-label={`Ver a ${student.nombre}`} onClick={() => onSelect(student)} onKeyDown={event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); onSelect(student) } }}>
          <title>{student.nombre} · {student.ubicacion}</title>
          <circle r="75" fill="transparent" />
          <defs><clipPath id={clip}><circle r="34" /></clipPath></defs>
          <circle r="42" fill="white" /><image href={student.foto || "/avatar.svg"} x="-34" y="-34" width="68" height="68" clipPath={`url(#${clip})`} preserveAspectRatio="xMidYMid slice" />
          <circle cx="30" cy="28" r="12" fill="#cbe94f" stroke="white" strokeWidth="5" />
        </g>
      })}
    </svg>
    <div className="map-controls" aria-label="Controles del mapa">
      <UiButton ariaLabel="Acercar mapa" disabled={view.zoom >= 4} onClick={() => zoom(view.zoom + .5)}>+</UiButton>
      <UiButton ariaLabel="Alejar mapa" disabled={view.zoom <= 1} onClick={() => zoom(view.zoom - .5)}>−</UiButton>
      <UiButton ariaLabel="Centrar mi zona" onClick={() => setView(ownZone ? bounded(ownZone.x * WIDTH - WIDTH / 4, ownZone.y * HEIGHT - HEIGHT / 4, 2) : { x: 0, y: 0, zoom: 1 })}>◎</UiButton>
      <UiButton ariaLabel="Ver todo el campus" onClick={() => setView({ x: 0, y: 0, zoom: 1 })}>↺</UiButton>
    </div>
  </>
}
