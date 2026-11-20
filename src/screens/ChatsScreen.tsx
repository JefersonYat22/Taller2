import { useState, useEffect } from "react"
import type { Screen } from "../types"
import { AppHeader } from "../components/common/AppHeader"
import { BottomNav } from "../components/common/BottomNav"
import { Icon } from "../components/common/Icon"
import { UiButton } from "../components/common/UiButton"
import { people } from "../data/mockData"
import { getUserChats, type ChatListItem } from "../api"

export function ChatsScreen({
  onNavigate,
  onOpenChat,
  userId,
}: {
  onNavigate: (screen: Screen) => void
  onOpenChat?: (chatId: number, otherUserId?: number) => void
  userId: number
}) {
  const [chats, setChats] = useState<ChatListItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [search, setSearch] = useState("")
  useEffect(() => {
    let isMounted = true
    async function loadChats() {
      try {
        const list = await getUserChats(userId)
        if (isMounted) {
          setChats(list)
          setError("")
        }
      } catch (reason) {
        if (isMounted)
          setError(
            reason instanceof Error
              ? reason.message
              : "No se pudieron cargar tus chats",
          )
      } finally {
        if (isMounted) setLoading(false)
      }
    }
    let timer: number
    async function refresh() { await loadChats(); if (isMounted) timer = window.setTimeout(refresh, 2500) }
    refresh()
    return () => {
      isMounted = false
      window.clearTimeout(timer)
    }
  }, [userId])
  const formatChatTime = (timeStr?: string | null) => {
    if (!timeStr) return ""
    try {
      const d = new Date(timeStr)
      if (isNaN(d.getTime())) return ""
      return d.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
        hour12: false,
      })
    } catch {
      return ""
    }
  }
  const handleChatClick = (chat: ChatListItem) => {
    if (onOpenChat) {
      onOpenChat(chat.id, chat.otro_usuario_id || undefined)
    } else onNavigate("conversation")
  }
  return (
    <main className="app-page chats-page screen-enter">
      <AppHeader />
      <section className="chats-content">
        <div className="page-title">Mensajes</div>
        <p className="chats-subtitle">Conexiones que empezaron en la UNI.</p>
        <div className="chat-search">
          <Icon name="search" size={19} />
          <input type="search" aria-label="Buscar conversaciones" placeholder="Buscar conversaciones" value={search} onChange={event => setSearch(event.target.value)} />
        </div>
        <div className="chat-section-label">RECIENTES</div>
        {error && chats.length > 0 && <p className="form-error" role="alert">{error}</p>}
        {search && chats.length > 0 && !chats.some(item => (item.otro_usuario_nombre || item.titulo || "").toLocaleLowerCase("es").includes(search.toLocaleLowerCase("es"))) && <p className="empty-state">No hay conversaciones con ese nombre.</p>}
        {/* Lista de chats cargados desde la base de datos MySQL */}
        {chats.length > 0 ? (
          chats.filter(item => (item.otro_usuario_nombre || item.titulo || "").toLocaleLowerCase("es").includes(search.toLocaleLowerCase("es"))).map((c) => {
            const avatar = c.otro_usuario_foto || "/avatar.svg"
            return (
              <UiButton
                key={c.id}
                className="chat-row"
                onClick={() => handleChatClick(c)}
              >
                <div className="chat-avatar">
                  <img src={avatar} alt="" />
                  <span />
                </div>
                <div className="chat-row__copy">
                  <div>
                    <strong>
                      {c.otro_usuario_nombre || c.titulo || "Conversación"}
                    </strong>
                    <time>{formatChatTime(c.ultimo_mensaje_hora)}</time>
                  </div>
                  <p>{c.ultimo_mensaje || "Aún no hay mensajes"}</p>
                </div>
              </UiButton>
            )
          })
        ) : (
          <p className="empty-state" role="status">
            {loading
              ? "Cargando conversaciones…"
              : error ||
                "Todavía no tienes conversaciones. Explora el mapa para conectar."}
          </p>
        )}
        <div className="chat-discovery">
          <div className="chat-discovery__faces">
            <img src={people.camila} alt="" />
            <img src={people.lucia} alt="" />
            <img src={people.mateo} alt="" />
          </div>
          <strong>Conoce a alguien nuevo</strong>
          <p>
            Activa el Modo Social y encuentra estudiantes con tus mismos
            intereses.
          </p>
          <UiButton className="text-button" onClick={() => onNavigate("map")}>
            Explorar el mapa →
          </UiButton>
        </div>
      </section>
      <BottomNav active="chats" onNavigate={onNavigate} />
    </main>
  )
}
