import { useEffect, useState } from "react"
import { AuthProvider, useAuth } from "./auth"
import type { Screen } from "./types"
import { SignIn } from "./screens/SignIn"
import { Onboarding } from "./screens/Onboarding"
import { Home } from "./screens/Home"
import { MapScreen } from "./screens/MapScreen"
import { SocialProfileSetup } from "./screens/SocialProfileSetup"
import { UserProfile } from "./screens/UserProfile"
import { ChatsScreen } from "./screens/ChatsScreen"
import { Conversation } from "./screens/Conversation"
import { ScheduleScreen } from "./screens/ScheduleScreen"

export default function App() {
  return (
    <AuthProvider>
      <AuthenticatedApp />
    </AuthProvider>
  )
}

const screens: Screen[] = [
  "signin",
  "onboarding",
  "home",
  "map",
  "schedule",
  "profile",
  "userProfile",
  "chats",
  "conversation",
]
function readRoute() {
  const [name, userId, chatId] = window.location.hash.slice(1).split("/")
  const number = (value?: string) => value && /^[1-9]\d*$/.test(value) && Number.isSafeInteger(Number(value)) ? Number(value) : undefined
  return { screen: screens.includes(name as Screen) ? name as Screen : "home" as Screen, userId: number(userId), chatId: number(chatId) }
}

function AuthenticatedApp() {
  const { user, loading, error, logout, retry } = useAuth()
  const [screen, updateScreen] = useState<Screen>(() => readRoute().screen)
  const [selectedUserId, setSelectedUserId] = useState<number | undefined>(() => readRoute().userId)
  const [activeChatId, setActiveChatId] = useState<number | undefined>(() => readRoute().chatId)
  const [profileReturn, setProfileReturn] = useState<Screen>("map")
  const [closing, setClosing] = useState(false)
  const [logoutError, setLogoutError] = useState("")
  const setScreen = (next: Screen, context?: { userId: number; chatId?: number }) => {
    const target = context?.userId ?? selectedUserId
    const chat = context ? context.chatId : activeChatId
    window.location.hash = (next === "userProfile" || next === "conversation") && target
      ? `${next}/${target}${next === "conversation" && chat ? `/${chat}` : ""}` : next
    updateScreen(next)
  }
  useEffect(() => {
    const sync = () => {
      const route = readRoute()
      updateScreen(route.screen)
      if (route.userId) { setSelectedUserId(route.userId); setActiveChatId(route.chatId) }
    }
    window.addEventListener("hashchange", sync)
    return () => window.removeEventListener("hashchange", sync)
  }, [])
  useEffect(() => {
    if (loading || error) return
    const next = user ? (screen === "signin" ? "home" : screen) : "signin"
    if (next !== screen) {
      window.history.replaceState(null, "", `#${next}`)
      updateScreen(next)
    }
    if (!user) {
      setSelectedUserId(undefined)
      setActiveChatId(undefined)
    }
  }, [user, screen, loading, error])
  if (loading)
    return (
      <main className="session-status" role="status">
        Verificando sesión…
      </main>
    )
  if (error)
    return (
      <main className="session-status">
        <p role="alert">{error}</p>
        <button onClick={retry}>Reintentar conexión</button>
      </main>
    )
  if (!user)
    return (
      <>
        <SignIn onContinue={() => setScreen("home")} />
        {logoutError && (
          <div className="logout-notice" role="status">
            {logoutError}
          </div>
        )}
      </>
    )
  const currentUserId = user.id
  return (
    <div className="private-shell" key={user.id}>
      <div className="session-bar">
        <span>{user.nombre}</span>
        <button
          disabled={closing}
          onClick={async () => {
            setClosing(true)
            setLogoutError("")
            try {
              await logout()
            } catch {
              setLogoutError(
                "Sesión local cerrada. No se pudo confirmar el cierre en el servidor.",
              )
            } finally {
              setClosing(false)
            }
          }}
        >
          {closing ? "Cerrando…" : "Cerrar sesión"}
        </button>
      </div>
      {renderPrivateScreen()}
    </div>
  )

  function renderPrivateScreen() {
    if (screen === "signin") {
      return <Home onNavigate={setScreen} userId={currentUserId} />
    }
    if (screen === "onboarding") {
      return <Onboarding onConfirm={() => setScreen("home")} />
    }
    if (screen === "home") {
      return <Home onNavigate={setScreen} userId={currentUserId} />
    }
    if (screen === "map") {
      return (
        <MapScreen
          userId={currentUserId}
          onNavigate={setScreen}
          onOpenProfile={(targetId) => {
            if (targetId) setSelectedUserId(targetId)
            setProfileReturn("map")
            setScreen("userProfile", { userId: targetId })
          }}
          onOpenChat={(targetId) => {
            setSelectedUserId(targetId)
            setActiveChatId(undefined)
            setScreen("conversation", { userId: targetId })
          }}
        />
      )
    }
    if (screen === "schedule") {
      return <ScheduleScreen onNavigate={setScreen} />
    }
    if (screen === "profile") {
      return (
        <SocialProfileSetup onNavigate={setScreen} userId={currentUserId} />
      )
    }
    if (screen === "userProfile" && selectedUserId) {
      return (
        <UserProfile
          userId={selectedUserId}
          currentUserId={currentUserId}
          onBack={() => setScreen(profileReturn)}
          onConnect={() => {
            setActiveChatId(undefined)
            setScreen("conversation", { userId: selectedUserId })
          }}
        />
      )
    }
    if (screen === "chats") {
      return (
        <ChatsScreen
          userId={currentUserId}
          onNavigate={setScreen}
          onOpenChat={(chatId, otherId) => {
            setActiveChatId(chatId)
            if (otherId) setSelectedUserId(otherId)
            if (otherId) setScreen("conversation", { userId: otherId, chatId })
          }}
        />
      )
    }
    if (screen !== "conversation" || !selectedUserId)
      return <Home onNavigate={setScreen} userId={currentUserId} />
    return (
      <Conversation
        key={`${currentUserId}:${selectedUserId}`}
        onBack={() => setScreen("chats")}
        chatId={activeChatId}
        currentUserId={currentUserId}
        otherUserId={selectedUserId}
        onOpenProfile={() => { setProfileReturn("conversation"); setScreen("userProfile") }}
      />
    )
  }
}
