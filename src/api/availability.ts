import { apiRequest } from "./client"

export interface Disponibilidad {
  id: number
  usuario_id: number
  disponible: boolean
  fecha?: string | null
  hora_inicio?: string | null
  hora_fin?: string | null
  activo: boolean
}

export interface DisponibilidadCreate {
  usuario_id: number
  disponible?: boolean
  fecha?: string
  hora_inicio?: string
  hora_fin?: string
  activo?: boolean
}

export interface DisponibilidadUpdate {
  disponible?: boolean
  fecha?: string
  hora_inicio?: string
  hora_fin?: string
  activo?: boolean
}

export interface UsuarioDisponible {
  id: number
  nombre: string
  apellido: string
  correo_uni: string
  carrera?: string | null
  ciclo?: string | null
  foto?: string | null
  descripcion?: string | null
  disponibilidad: Disponibilidad
}

export async function registerAvailability(
  data: DisponibilidadCreate,
): Promise<Disponibilidad> {
  return apiRequest<Disponibilidad>("/availability", {
    method: "POST",
    body: JSON.stringify(data),
  })
}

export async function setUserAvailability(
  userId: number,
  data: DisponibilidadUpdate,
): Promise<Disponibilidad> {
  return apiRequest<Disponibilidad>(`/availability/user/${userId}`, {
    method: "PUT",
    body: JSON.stringify(data),
  })
}

export async function updateAvailability(
  id: number,
  data: DisponibilidadUpdate,
): Promise<Disponibilidad> {
  return apiRequest<Disponibilidad>(`/availability/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  })
}

export async function getUserAvailability(
  userId: number,
): Promise<Disponibilidad | null> {
  return apiRequest<Disponibilidad | null>(`/availability/user/${userId}?allow_missing=true`)
}

export async function getCurrentlyAvailableUsers(): Promise<UsuarioDisponible[]> {
  return apiRequest<UsuarioDisponible[]>("/availability/currently-available")
}
