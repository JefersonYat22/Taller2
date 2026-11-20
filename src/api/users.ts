import { apiRequest, API_BASE_URL, getToken } from "./client"

export interface Usuario {
  id: number
  nombre: string
  apellido: string
  correo_uni: string
  carrera?: string | null
  ciclo?: string | null
  foto?: string | null
  descripcion?: string | null
}

export interface UsuarioCreate {
  password: string
  nombre: string
  apellido: string
  correo_uni: string
  carrera?: string | null
  ciclo?: string | null
  foto?: string | null
  descripcion?: string | null
}

export function login(data: {
  correo_uni: string
  password: string
}) {
  return apiRequest<{
    access_token: string
    user: Usuario
  }>("/users/login", {
    method: "POST",
    body: JSON.stringify(data),
  })
}

export function googleLogin(credential: string) {
  return apiRequest<{
    access_token: string
    user: Usuario
  }>("/users/google", {
    method: "POST",
    body: JSON.stringify({ credential }),
  })
}
export function getCurrentUser() {
  return apiRequest<Usuario>("/users/me")
}
export function logout() {
  return apiRequest<void>("/users/logout", { method: "POST" })
}

export interface UsuarioUpdate {
  nombre?: string
  apellido?: string
  correo_uni?: string
  carrera?: string | null
  ciclo?: string | null
  foto?: string | null
  descripcion?: string | null
}

export async function getUsers(skip = 0, limit = 100): Promise<Usuario[]> {
  return apiRequest<Usuario[]>(`/users?skip=${skip}&limit=${limit}`)
}

export async function getUserById(id: number): Promise<Usuario> {
  return apiRequest<Usuario>(`/users/${id}`)
}

export async function createUser(data: UsuarioCreate): Promise<Usuario> {
  return apiRequest<Usuario>("/users", {
    method: "POST",
    body: JSON.stringify(data),
  })
}

export async function verifyEmail(data: {
  correo_uni: string
  codigo: string
}): Promise<{ message: string; verificado: boolean }> {
  return apiRequest<{ message: string; verificado: boolean }>("/users/verify-email", {
    method: "POST",
    body: JSON.stringify(data),
  })
}

export async function resendVerificationCode(correo_uni: string): Promise<{ message: string }> {
  return apiRequest<{ message: string }>("/users/resend-code", {
    method: "POST",
    body: JSON.stringify({ correo_uni }),
  })
}

export async function updateUser(
  id: number,
  data: UsuarioUpdate,
): Promise<Usuario> {
  return apiRequest<Usuario>(`/users/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  })
}

export async function uploadAvatar(
  file: File,
): Promise<{ url: string; user: Usuario; message: string }> {
  const formData = new FormData()
  formData.append("file", file)
  const token = getToken()
  const response = await fetch(`${API_BASE_URL}/users/me/avatar`, {
    method: "POST",
    headers: {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: formData,
  })
  if (!response.ok) {
    const err = await response.json().catch(() => ({}))
    throw new Error(err.detail || "Error al subir la imagen a Cloudflare R2")
  }
  return response.json()
}

export async function changePassword(data: {
  current_password?: string
  new_password: string
}): Promise<{ message: string }> {
  return apiRequest<{ message: string }>("/users/me/change-password", {
    method: "POST",
    body: JSON.stringify(data),
  })
}
