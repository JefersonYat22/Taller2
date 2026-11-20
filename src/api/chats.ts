import { apiRequest } from "./client"

export interface ChatListItem {
  id: number
  titulo?: string | null
  otro_usuario_id?: number | null
  otro_usuario_nombre?: string | null
  otro_usuario_foto?: string | null
  ultimo_mensaje?: string | null
  ultimo_mensaje_hora?: string | null
}

export interface Mensaje {
  id: number
  chat_id: number
  remitente_id: number
  remitente_nombre?: string | null
  contenido: string
  fecha_hora: string
}

export interface ChatCreate {
  participantes_ids: number[]
  titulo?: string | null
}

export interface MensajeCreate {
  remitente_id: number
  contenido: string
}

export async function createChat(data: ChatCreate): Promise<ChatListItem> {
  return apiRequest<ChatListItem>("/chats", {
    method: "POST",
    body: JSON.stringify(data),
  })
}

export async function getUserChats(userId: number): Promise<ChatListItem[]> {
  return apiRequest<ChatListItem[]>(`/chats/user/${userId}`)
}

export async function getChatMessages(chatId: number, afterId = 0): Promise<Mensaje[]> {
  return apiRequest<Mensaje[]>(`/chats/${chatId}/messages?after_id=${afterId}`)
}

export async function sendMessage(
  chatId: number,
  data: MensajeCreate,
): Promise<Mensaje> {
  return apiRequest<Mensaje>(`/chats/${chatId}/messages`, {
    method: "POST",
    body: JSON.stringify(data),
  })
}
