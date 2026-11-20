import { useState, useEffect, useRef } from "react"
import { Icon } from "../components/common/Icon"
import { UiButton } from "../components/common/UiButton"
import {
  getChatMessages,
  sendMessage,
  createChat,
  getUserById,
  type Mensaje,
  type Usuario,
} from "../api"

export function Conversation({
  onBack,
  chatId,
  currentUserId,
  otherUserId,
  onOpenProfile,
}: {
  onBack: () => void
  chatId?: number
  currentUserId: number
  otherUserId: number
  onOpenProfile?: () => void
}) {
  const [activeChatId, setActiveChatId] = useState<number | undefined>(chatId)
  const [otherUser, setOtherUser] = useState<Usuario | null>(null)
  const [messages, setMessages] = useState<Mensaje[]>([])
  const [message, setMessage] = useState("")
  const [sending, setSending] = useState(false)
  const [error, setError] = useState("")
  const [receiveError, setReceiveError] = useState("")
  const [ready, setReady] = useState(false)
  const messageEnd = useRef<HTMLDivElement>(null)
  const sendingRef = useRef(false)
  const latestId = useRef(0)
  const stickToBottom = useRef(true)
  useEffect(() => {
    if (stickToBottom.current) messageEnd.current?.scrollIntoView({ block: "nearest" })
  }, [messages])
  // Cargar usuario interlocutor y chat en backend
  useEffect(() => {
    let isMounted = true
    setReady(false)
    setMessages([])
    latestId.current = 0
    setReceiveError("")
    async function initConversation() {
      // 1. Cargar datos del otro participante
      try {
        const target = await getUserById(otherUserId)
        if (isMounted) setOtherUser(target)
      } catch (reason) {
        if (isMounted)
          setError(
            reason instanceof Error
              ? reason.message
              : "No se pudo cargar el usuario",
          )
        return
      }
      if (!isMounted) return
      // 2. Obtener o crear la conversación en MySQL
      let resolvedChatId = chatId
      if (!resolvedChatId) {
        try {
          const chat = await createChat({
            participantes_ids: [currentUserId, otherUserId],
          })
          resolvedChatId = chat.id
          if (isMounted) setActiveChatId(chat.id)
        } catch (reason) {
          if (isMounted)
            setError(
              reason instanceof Error
                ? reason.message
                : "No se pudo abrir la conversación",
            )
          return
        }
      }
      // 3. Cargar historial de mensajes desde MySQL
      if (resolvedChatId) {
        try {
          const history = await getChatMessages(resolvedChatId)
          if (isMounted) {
            setMessages(history)
            latestId.current = history.reduce((id, item) => Math.max(id, item.id), 0)
            setActiveChatId(resolvedChatId)
            setReady(true)
          }
        } catch (reason) {
          if (isMounted)
            setError(
              reason instanceof Error
                ? reason.message
                : "No se pudo cargar el historial",
            )
        }
      }
    }
    initConversation()
    return () => {
      isMounted = false
    }
  }, [chatId, currentUserId, otherUserId])
  useEffect(() => {
    if (!ready || !activeChatId) return
    let active = true
    let timer: number
    async function receive() {
      try {
        const incoming = await getChatMessages(activeChatId!, latestId.current)
        if (active) {
          if (incoming.length) {
            latestId.current = Math.max(latestId.current, ...incoming.map(item => item.id))
            setMessages(current => {
              const merged = new Map(current.map(item => [item.id, item]))
              for (const item of incoming) merged.set(item.id, item)
              return [...merged.values()].sort((a, b) => a.id - b.id)
            })
          }
          setReceiveError("")
        }
      } catch (reason) {
        if (active) setReceiveError(reason instanceof Error ? reason.message : "No se pudieron recibir mensajes")
      } finally { if (active) timer = window.setTimeout(receive, 1800) }
    }
    timer = window.setTimeout(receive, 1800)
    return () => { active = false; window.clearTimeout(timer) }
  }, [ready, activeChatId])
  const handleSendMessage = async () => {
    const trimmed = message.trim()
    if (!trimmed || sendingRef.current || !activeChatId || !ready) return
    setSending(true)
    sendingRef.current = true
    setError("")
    try {
      // Persistir el mensaje en MySQL mediante POST
      const newMsg = await sendMessage(activeChatId, {
        remitente_id: currentUserId,
        contenido: trimmed,
      })
      stickToBottom.current = true
      setMessages((prev) => prev.some(item => item.id === newMsg.id) ? prev : [...prev, newMsg].sort((a, b) => a.id - b.id))
      setMessage("")
    } catch (reason) {
      setError(
        reason instanceof Error
          ? reason.message
          : "No se pudo enviar. Tu mensaje no se ha perdido; vuelve a intentarlo.",
      )
    } finally {
      setSending(false)
      sendingRef.current = false
    }
  }
  const formatMsgTime = (timeStr?: string) => {
    if (!timeStr) return "Ahora"
    try {
      const d = new Date(timeStr)
      if (isNaN(d.getTime())) return "Ahora"
      return d.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
        hour12: false,
      })
    } catch {
      return "Ahora"
    }
  }
  const otherName = otherUser
    ? `${otherUser.nombre} ${otherUser.apellido}`
    : "Cargando conversación…"
  const otherPhoto = otherUser?.foto || "/avatar.svg"
  return (
    <main className="conversation-page screen-enter">
      <header className="conversation-header">
        <UiButton
          ariaLabel="Volver a chats"
          className="header-back"
          onClick={onBack}
        >
          <Icon name="back" size={22} />
        </UiButton>
        <img src={otherPhoto} alt="" />
        <div>
          <strong>{otherName}</strong>
          <span>
            <i /> Conversación privada
          </span>
        </div>
        <UiButton ariaLabel="Ver perfil" className="header-more" onClick={onOpenProfile}>
          •••
        </UiButton>
      </header>
      <section className="messages" aria-live="polite" onScroll={event => { const element = event.currentTarget; stickToBottom.current = element.scrollHeight - element.scrollTop - element.clientHeight < 80 }}>
        <div className="conversation-context">
          <Icon name="sparkles" size={16} />
          Tu conversación en ConectaUNI
        </div>
        <div className="message-day">HOY</div>
        {/* Mensajes cargados y persistidos desde la base de datos MySQL */}
        {messages.length > 0 ? (
          messages.map((m) => {
            const isMe = m.remitente_id === currentUserId
            return (
              <div
                key={m.id}
                className={`message-bubble ${
                  isMe ? "message-bubble--me" : "message-bubble--them"
                }`}
              >
                {m.contenido}
                <time>{formatMsgTime(m.fecha_hora)}</time>
              </div>
            )
          })
        ) : (
          <p className="empty-state">
            {ready
              ? "Inicia la conversación enviando un mensaje."
              : "Cargando mensajes…"}
          </p>
        )}
        {(error || receiveError) && (
          <p className="form-error" role="alert">
            {error || receiveError}
          </p>
        )}
        <div ref={messageEnd} />
      </section>
      <div className="message-actions">
        <UiButton
          className="location-action"
          onClick={() => setMessage("Nos vemos en la Cafetería FIIS")}
        >
          <Icon name="pin" size={16} />
          Proponer punto
        </UiButton>
        <form
          className="composer"
          onSubmit={(e) => {
            e.preventDefault()
            handleSendMessage()
          }}
        >
          <input
            aria-label="Escribe un mensaje"
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Escribe un mensaje..."
            value={message}
            maxLength={5000}
          />
          <UiButton
            ariaLabel="Enviar mensaje"
            className="send-button"
            type="submit"
            disabled={sending || !ready || !message.trim()}
          >
            <Icon name="send" size={19} />
          </UiButton>
        </form>
      </div>
    </main>
  )
}
