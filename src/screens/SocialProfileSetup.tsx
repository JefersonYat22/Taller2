import { useState, useEffect, useRef, type FormEvent } from "react"
import type { Screen } from "../types"
import { Logo } from "../components/common/Logo"
import { Icon } from "../components/common/Icon"
import { UiButton } from "../components/common/UiButton"
import { BottomNav } from "../components/common/BottomNav"
import { defaultInterests } from "../data/mockData"
import { useAuth } from "../auth"
import {
  getInterests,
  getUserInterests,
  assignUserInterests,
  createInterest,
  updateUser,
  getUserById,
} from "../api"
import { uploadAvatar } from "../api/users"

export function SocialProfileSetup({
  onNavigate,
  userId,
}: {
  onNavigate: (screen: Screen) => void
  userId: number
}) {
  const [step, setStep] = useState(1)
  const { user } = useAuth()
  const [selected, setSelected] = useState<string[]>([])
  const [error, setError] = useState("")
  const [availableInterests, setAvailableInterests] =
    useState<string[]>(defaultInterests)
  const [newInterest, setNewInterest] = useState("")
  const [interestMessage, setInterestMessage] = useState("")
  const [prompt, setPrompt] = useState("Háblame de...")
  const [icebreaker, setIcebreaker] = useState("")
  const [saving, setSaving] = useState(false)
  const [loading, setLoading] = useState(true)
  const [avatarUrl, setAvatarUrl] = useState<string>(user?.foto || "")
  const [uploadingPhoto, setUploadingPhoto] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handlePhotoSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setError("")
    setUploadingPhoto(true)
    try {
      const res = await uploadAvatar(file)
      setAvatarUrl(res.url)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al subir foto a Cloudflare R2")
    } finally {
      setUploadingPhoto(false)
    }
  }
  // Cargar datos de intereses y del usuario desde el backend
  useEffect(() => {
    let isMounted = true
    async function loadData() {
      try {
        // Cargar catálogo de intereses desde el backend
        const catalog = await getInterests()
        if (isMounted && catalog.length > 0) {
          const names = Array.from(
            new Set([...defaultInterests, ...catalog.map((i) => i.nombre)]),
          )
          setAvailableInterests(names)
        }
      } catch (reason) {
        if (isMounted)
          setError(
            reason instanceof Error
              ? reason.message
              : "No se pudieron cargar los intereses",
          )
      }
      try {
        // Cargar los intereses previamente seleccionados por el usuario
        const userInts = await getUserInterests(userId)
        if (isMounted) {
          setSelected(userInts.map((i) => i.nombre))
        }
      } catch (reason) {
        if (isMounted)
          setError(
            reason instanceof Error
              ? reason.message
              : "No se pudieron cargar tus intereses",
          )
      }
      try {
        // Cargar datos del usuario para descripción previa
        const user = await getUserById(userId)
        if (isMounted && user.descripcion) {
          setIcebreaker(user.descripcion)
        }
      } catch (reason) {
        if (isMounted)
          setError(
            reason instanceof Error
              ? reason.message
              : "No se pudo cargar tu perfil",
          )
      }
    }
    loadData().finally(() => {
      if (isMounted) setLoading(false)
    })
    return () => {
      isMounted = false
    }
  }, [userId])
  const toggleInterest = (interest: string) => {
    setSelected((current) =>
      current.includes(interest)
        ? current.filter((item) => item !== interest)
        : [...current, interest],
    )
  }
  const addInterest = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const interest = newInterest.trim().replace(/\s+/g, " ")
    if (!interest) {
      setInterestMessage("Escribe un interés para agregarlo.")
      return
    }
    const existingInterest = availableInterests.find(
      (item) =>
        item.toLocaleLowerCase("es") === interest.toLocaleLowerCase("es"),
    )
    if (existingInterest) {
      setSelected((current) =>
        current.includes(existingInterest)
          ? current
          : [...current, existingInterest],
      )
      setNewInterest("")
      setInterestMessage(
        "Ese interés ya estaba en la lista y lo seleccionamos por ti.",
      )
      return
    }
    try {
      // Registrar el nuevo interés en el backend
      await createInterest(interest)
    } catch (reason) {
      setInterestMessage(
        reason instanceof Error
          ? reason.message
          : "No se pudo crear el interés",
      )
      return
    }
    setAvailableInterests((current) => [...current, interest])
    setSelected((current) => [...current, interest])
    setNewInterest("")
    setInterestMessage(`Agregamos “${interest}” a tus intereses.`)
  }
  const handleSaveAndExplore = async () => {
    if (saving) return
    setError("")
    setSaving(true)
    try {
      // Guardar intereses del usuario en el backend
      await assignUserInterests(userId, {
        intereses_nombres: selected,
      })
      // Actualizar descripción / frase rompehielos del usuario y foto
      await updateUser(userId, {
        descripcion: icebreaker.trim(),
        ...(avatarUrl ? { foto: avatarUrl } : {}),
      })
      onNavigate("map")
    } catch (reason) {
      setError(
        reason instanceof Error
          ? reason.message
          : "No se pudo guardar el perfil",
      )
    } finally {
      setSaving(false)
    }
  }
  return (
    <main className="app-page social-setup screen-enter">
      <header className="wizard-header">
        <UiButton
          ariaLabel="Volver"
          className="header-back"
          onClick={() => (step === 1 ? onNavigate("home") : setStep(1))}
        >
          <Icon name="back" size={22} />
        </UiButton>
        <Logo compact />
        <span className="wizard-step">{step}/2</span>
      </header>
      <div className="progress-track">
        <span className={step === 2 ? "progress-track--done" : ""} />
      </div>
      <section className="setup-content">
        {error && (
          <p className="form-error" role="alert">
            {error}
          </p>
        )}
        {step === 1 ? (
          <>
            <div className="eyebrow">TU PERFIL SOCIAL</div>
            <div className="display-title">¿Qué te mueve?</div>
            <p className="lead">
              Elige al menos tres intereses. Los usaremos para mostrarte
              personas con quien ya tienes algo en común.
            </p>
            <div className="interest-grid">
              {availableInterests.map((interest) => (
                <UiButton
                  className={`interest-chip ${
                    selected.includes(interest) ? "interest-chip--selected" : ""
                  }`}
                  key={interest}
                  disabled={loading}
                  onClick={() => toggleInterest(interest)}
                >
                  {selected.includes(interest) && (
                    <Icon name="check" size={15} />
                  )}
                  {interest}
                </UiButton>
              ))}
            </div>
            <form className="custom-interest" onSubmit={addInterest}>
              <label className="field-label" htmlFor="custom-interest">
                Agrega otro interés
              </label>
              <div className="custom-interest__control">
                <input
                  id="custom-interest"
                  maxLength={30}
                  onChange={(event) => {
                    setNewInterest(event.target.value)
                    setInterestMessage("")
                  }}
                  placeholder="Ej. Fotografía"
                  type="text"
                  value={newInterest}
                />
                <UiButton
                  ariaLabel="Agregar interés"
                  className="custom-interest__add"
                  type="submit"
                >
                  Agregar
                </UiButton>
              </div>
              <div className="custom-interest__hint" aria-live="polite">
                {interestMessage ||
                  "Presiona Enter o Agregar para crear una etiqueta."}
              </div>
            </form>
            <div className="selection-note">
              {selected.length}{" "}
              {selected.length === 1
                ? "interés seleccionado"
                : "intereses seleccionados"}
            </div>
            <div className="photo-section">
              <div>
                <div className="section-title">Añade una foto</div>
                <p>Una foto clara ayuda a que te reconozcan en campus.</p>
              </div>
              <UiButton
                className="photo-add"
                ariaLabel="Añadir foto"
                onClick={() => fileInputRef.current?.click()}
                disabled={uploadingPhoto}
                style={{ overflow: "hidden", position: "relative" }}
              >
                {avatarUrl ? (
                  <img
                    src={avatarUrl}
                    alt="Foto de perfil"
                    style={{ width: "100%", height: "100%", objectFit: "cover" }}
                  />
                ) : uploadingPhoto ? (
                  <span style={{ fontSize: "11px", fontWeight: "bold" }}>Subiendo…</span>
                ) : (
                  <>
                    <Icon name="camera" size={23} />
                    <span>+</span>
                  </>
                )}
              </UiButton>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                style={{ display: "none" }}
                onChange={handlePhotoSelect}
              />
            </div>
            <UiButton
              className="primary-button setup-next"
              disabled={loading || selected.length < 3}
              onClick={() => setStep(2)}
            >
              Continuar
              <Icon name="arrow" size={19} />
            </UiButton>
          </>
        ) : (
          <>
            <div className="eyebrow">ROMPE EL HIELO</div>
            <div className="display-title">Cuéntanos algo más</div>
            <p className="lead">
              Una buena frase hace que iniciar una conversación se sienta mucho
              más natural.
            </p>
            <div className="prompt-list">
              {[
                "Háblame de...",
                "Busco a alguien para...",
                "Lo mejor que he comido aquí es...",
              ].map((item) => (
                <UiButton
                  className={`prompt-option ${
                    prompt === item ? "prompt-option--selected" : ""
                  }`}
                  key={item}
                  onClick={() => setPrompt(item)}
                >
                  <span>{item}</span>
                  <i>{prompt === item ? "✓" : ""}</i>
                </UiButton>
              ))}
            </div>
            <label className="field-label" htmlFor="icebreaker">
              Tu respuesta
            </label>
            <textarea
              className="icebreaker-input"
              value={icebreaker}
              onChange={(e) => setIcebreaker(e.target.value)}
              id="icebreaker"
              maxLength={100}
            />
            <div className="input-tip">
              Sé tú misma. Las mejores conexiones empiezan con algo auténtico.
            </div>
            <div className="setup-preview">
              <div className="setup-preview__avatar" style={{ overflow: "hidden" }}>
                {avatarUrl ? (
                  <img
                    src={avatarUrl}
                    alt="Foto de perfil"
                    style={{ width: "100%", height: "100%", objectFit: "cover" }}
                  />
                ) : (
                  <>
                    {user?.nombre[0]}
                    {user?.apellido[0]}
                  </>
                )}
              </div>
              <div>
                <span>ASÍ LO VERÁN</span>
                <strong>{prompt}</strong>
                <p>{icebreaker}</p>
              </div>
            </div>
            <UiButton
              className="primary-button setup-next"
              onClick={handleSaveAndExplore}
              disabled={saving}
            >
              {saving ? "Guardando..." : "Guardar y explorar el mapa"}
              <Icon name="sparkles" size={19} />
            </UiButton>
          </>
        )}
      </section>
      <BottomNav active="profile" onNavigate={onNavigate} />
    </main>
  )
}
