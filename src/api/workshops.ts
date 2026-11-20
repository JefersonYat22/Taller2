import { apiRequest } from "./client"

export interface Taller {
  id: number
  titulo: string
  categoria: string
  descripcion: string
  imagen: string
  lugar: string
  horario: string
  inscrito: boolean
  participantes: number
}
export function getWorkshops() { return apiRequest<Taller[]>("/workshops") }
export function enrollWorkshop(id: number, enrolled: boolean) {
  return apiRequest<void>(`/workshops/${id}/enrollment`, { method: enrolled ? "DELETE" : "POST" })
}
