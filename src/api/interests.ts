import { apiRequest } from "./client"

export interface Interes {
  id: number
  nombre: string
}

export interface AsignarInteresesPayload {
  intereses_ids?: number[]
  intereses_nombres?: string[]
}

export async function getInterests(skip = 0, limit = 100): Promise<Interes[]> {
  return apiRequest<Interes[]>(`/interests?skip=${skip}&limit=${limit}`)
}

export async function createInterest(nombre: string): Promise<Interes> {
  return apiRequest<Interes>("/interests", {
    method: "POST",
    body: JSON.stringify({ nombre }),
  })
}

export async function getUserInterests(userId: number): Promise<Interes[]> {
  return apiRequest<Interes[]>(`/interests/user/${userId}`)
}

export async function assignUserInterests(
  userId: number,
  payload: AsignarInteresesPayload,
): Promise<Interes[]> {
  return apiRequest<Interes[]>(`/interests/user/${userId}`, {
    method: "POST",
    body: JSON.stringify(payload),
  })
}
