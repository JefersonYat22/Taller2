import { apiRequest } from "./client"

export interface ClaseInput {
  curso: string
  dia: number
  inicio: string
  fin: string
  aula: string
}
export interface Clase extends ClaseInput { id: number; usuario_id: number }
export const WEEKDAYS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
export function limaDay() {
  const day = new Intl.DateTimeFormat("en-US", { weekday: "short", timeZone: "America/Lima" }).format(new Date())
  return ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].indexOf(day)
}
export function getSchedule() { return apiRequest<Clase[]>("/schedules") }
export function saveClass(data: ClaseInput, id?: number) {
  return apiRequest<Clase>(id ? `/schedules/${id}` : "/schedules", { method: id ? "PUT" : "POST", body: JSON.stringify(data) })
}
export function deleteClass(id: number) { return apiRequest<void>(`/schedules/${id}`, { method: "DELETE" }) }
