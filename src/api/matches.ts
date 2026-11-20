import { apiRequest } from "./client"

export interface MatchItem {
  id: number
  nombre: string
  apellido?: string | null
  carrera?: string | null
  ciclo?: string | null
  foto?: string | null
  descripcion?: string | null
  ubicacion?: string | null
  map_x?: number | null
  map_y?: number | null
  zona_cercana?: boolean
  intereses_comunes: string[]
  cantidad_intereses_comunes: number
}

export async function getMatches(userId: number): Promise<MatchItem[]> {
  return apiRequest<MatchItem[]>(`/matches/${userId}`)
}
