import { apiRequest } from "./client"

export interface CampusZone { nombre: string; x: number; y: number; categoria: string }
export function getCampusZones() { return apiRequest<CampusZone[]>("/locations/campus") }
export function setSocialMode(userId: number, activo: boolean, lugar?: string) {
  return apiRequest<Ubicacion>(`/locations/user/${userId}/social`, { method: "PUT", body: JSON.stringify({ activo, lugar }) })
}

export interface Ubicacion {
  id: number
  usuario_id: number
  lugar: string
  latitud?: number | null
  longitud?: number | null
  activo: boolean
}

export interface UbicacionCreate {
  usuario_id: number
  lugar: string
  latitud?: number | null
  longitud?: number | null
  activo?: boolean
}

export interface UbicacionUpdate {
  lugar?: string
  latitud?: number | null
  longitud?: number | null
  activo?: boolean
}

export interface EstudianteUbicacionActiva {
  usuario_id: number
  nombre: string
  apellido: string
  carrera?: string | null
  ciclo?: string | null
  foto?: string | null
  descripcion?: string | null
  lugar: string
  latitud?: number | null
  longitud?: number | null
  activo: boolean
  disponible: boolean
}

export async function saveLocation(data: UbicacionCreate): Promise<Ubicacion> {
  return apiRequest<Ubicacion>("/locations", {
    method: "POST",
    body: JSON.stringify(data),
  })
}

export async function updateUserLocation(
  userId: number,
  data: UbicacionUpdate,
): Promise<Ubicacion> {
  return apiRequest<Ubicacion>(`/locations/user/${userId}`, {
    method: "PUT",
    body: JSON.stringify(data),
  })
}

export async function getUserLocation(userId: number): Promise<Ubicacion | null> {
  return apiRequest<Ubicacion | null>(`/locations/user/${userId}?allow_missing=true`)
}

export async function getActiveLocations(): Promise<EstudianteUbicacionActiva[]> {
  return apiRequest<EstudianteUbicacionActiva[]>("/locations/active")
}
