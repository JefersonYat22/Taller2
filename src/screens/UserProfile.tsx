import { useState, useEffect } from "react"
import { Icon } from "../components/common/Icon"
import { UiButton } from "../components/common/UiButton"
import {
  getUserById,
  getUserInterests,
  type Usuario,
  type Interes,
} from "../api"

export function UserProfile({
  onBack,
  onConnect,
  userId,
  currentUserId,
}: {
  onBack: () => void
  onConnect: () => void
  userId: number
  currentUserId: number
}) {
  const [user, setUser] = useState<Usuario | null>(null)
  const [interests, setInterests] = useState<string[]>([])
  const [commonInterests, setCommonInterests] = useState<string[]>([])
  const [error, setError] = useState("")
  useEffect(() => {
    let isMounted = true
    async function loadUserProfile() {
      try {
        const userData = await getUserById(userId)
        if (isMounted) setUser(userData)
        // Cargar intereses del perfil
        const userInts = await getUserInterests(userId)
        const profileInterestNames = userInts.map((i) => i.nombre)
        if (isMounted) setInterests(profileInterestNames)
        // Comparar con intereses del usuario actual para mostrar en común
        try {
          const myInts = await getUserInterests(currentUserId)
          const myNames = new Set(myInts.map((i) => i.nombre.toLowerCase()))
          const shared = profileInterestNames.filter((name) =>
            myNames.has(name.toLowerCase()),
          )
          if (isMounted) {
            setCommonInterests(shared)
          }
        } catch {
          if (isMounted) setCommonInterests([])
        }
      } catch (reason) {
        if (isMounted)
          setError(
            reason instanceof Error
              ? reason.message
              : "No se pudo cargar el perfil",
          )
      }
    }
    loadUserProfile()
    return () => {
      isMounted = false
    }
  }, [userId, currentUserId])
  // Foto y datos con fallback elegante
  const userPhoto = user?.foto || "/avatar.svg"
  const displayName = user
    ? `${user.nombre} ${user.apellido}`
    : "Cargando perfil…"
  const displayMeta = user
    ? [user.carrera, user.ciclo ? `Ciclo ${user.ciclo}` : null]
        .filter(Boolean)
        .join(" · ")
    : ""
  const displayAbout =
    user?.descripcion || "Este estudiante aún no ha añadido una descripción."
  return (
    <main className="user-profile-page screen-enter">
      <div className="profile-toolbar">
        <UiButton
          ariaLabel="Volver al mapa"
          className="floating-back"
          onClick={onBack}
        >
          <Icon name="back" size={22} />
        </UiButton>
      </div>
      <div className="profile-hero">
        <img src={userPhoto} alt={`${displayName} en el campus`} />
        <div className="profile-hero__shade" />
        <div className="online-badge">
          <span /> ESTUDIANTE UNI
        </div>
      </div>
      <section className="profile-detail-card">
        {error && (
          <p className="form-error" role="alert">
            {error}
          </p>
        )}
        <div className="profile-name-row">
          <div>
            <div className="profile-name">{displayName}</div>
            <div className="profile-meta">{displayMeta}</div>
          </div>
          <div className="verified-mark">
            <Icon name="check" size={15} />
          </div>
        </div>
        <div className="common-section">
          <div className="eyebrow">
            {commonInterests.length} INTERESES EN COMÚN
          </div>
          <div className="profile-tags">
            {commonInterests.map((interest) => (
              <span key={interest}>{interest}</span>
            ))}
          </div>
        </div>
        <div className="profile-prompt">
          <Icon name="chat" size={20} />
          <div>
            <span>HÁBLAME DE...</span>
            <strong>
              {user?.descripcion || "Conversemos sobre nuestros intereses."}
            </strong>
          </div>
        </div>
        <div className="profile-about">
          <div className="section-title">
            Sobre {user?.nombre || "este estudiante"}
          </div>
          <p>{displayAbout}</p>
        </div>
        <UiButton
          className="primary-button connect-button"
          onClick={onConnect}
          disabled={!user || !!error}
        >
          <Icon name="chat" size={19} />
          Enviar mensaje
        </UiButton>
        <p className="privacy-note">
          Tu ubicación exacta nunca se comparte en el chat.
        </p>
      </section>
    </main>
  )
}
