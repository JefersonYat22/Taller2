import { useState, useEffect, useRef, type FormEvent } from "react"
import type { Screen } from "../types"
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
import { uploadAvatar, changePassword } from "../api/users"

export function SocialProfileSetup({
  onNavigate,
  userId,
}: {
  onNavigate: (screen: Screen) => void
  userId: number
}) {
  const { user, logout, updateCurrentUser } = useAuth()
  const [selected, setSelected] = useState<string[]>([])
  const [error, setError] = useState("")
  const [availableInterests, setAvailableInterests] = useState<string[]>(defaultInterests)
  const [newInterest, setNewInterest] = useState("")
  const [interestMessage, setInterestMessage] = useState("")
  const [prompt, setPrompt] = useState("Háblame de...")
  const [icebreaker, setIcebreaker] = useState("")
  const [saving, setSaving] = useState(false)
  const [loading, setLoading] = useState(true)

  // Profile data state
  const [nombre, setNombre] = useState(user?.nombre || "")
  const [apellido, setApellido] = useState(user?.apellido || "")
  const [carrera, setCarrera] = useState(user?.carrera || "")
  const [ciclo, setCiclo] = useState(user?.ciclo || "")
  const [avatarUrl, setAvatarUrl] = useState<string>(user?.foto || "")
  const [imageLoadError, setImageLoadError] = useState(false)
  const [uploadingPhoto, setUploadingPhoto] = useState(false)
  const [savingInfo, setSavingInfo] = useState(false)
  const [infoMessage, setInfoMessage] = useState<{ type: "success" | "error"; text: string } | null>(null)

  // Password change state
  const [showPasswordSection, setShowPasswordSection] = useState(false)
  const [currentPassword, setCurrentPassword] = useState("")
  const [newPassword, setNewPassword] = useState("")
  const [confirmPassword, setConfirmPassword] = useState("")
  const [passwordBusy, setPasswordBusy] = useState(false)
  const [passwordMessage, setPasswordMessage] = useState<{ type: "success" | "error"; text: string } | null>(null)

  // Photo viewer modal (Lightbox)
  const [showPhotoModal, setShowPhotoModal] = useState(false)

  const fileInputRef = useRef<HTMLInputElement>(null)

  // Handle uploading photo to Cloudflare R2
  const handlePhotoSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setError("")
    setUploadingPhoto(true)
    try {
      const res = await uploadAvatar(file)
      setAvatarUrl(res.url)
      setImageLoadError(false)
      if (res.user) {
        updateCurrentUser(res.user)
      }
      setInfoMessage({ type: "success", text: "¡Foto de perfil actualizada en Cloudflare R2!" })
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al subir foto a Cloudflare R2")
    } finally {
      setUploadingPhoto(false)
      if (e.target) e.target.value = ""
    }
  }

  // Load user profile & interests from backend
  useEffect(() => {
    let isMounted = true
    async function loadData() {
      try {
        const catalog = await getInterests()
        if (isMounted && catalog.length > 0) {
          const names = Array.from(new Set([...defaultInterests, ...catalog.map((i) => i.nombre)]))
          setAvailableInterests(names)
        }
      } catch (reason) {
        if (isMounted) setError(reason instanceof Error ? reason.message : "No se pudieron cargar los intereses")
      }

      try {
        const userInts = await getUserInterests(userId)
        if (isMounted) {
          setSelected(userInts.map((i) => i.nombre))
        }
      } catch (reason) {
        if (isMounted) setError(reason instanceof Error ? reason.message : "No se pudieron cargar tus intereses")
      }

      try {
        const u = await getUserById(userId)
        if (isMounted && u) {
          if (u.nombre) setNombre(u.nombre)
          if (u.apellido) setApellido(u.apellido)
          if (u.carrera) setCarrera(u.carrera)
          if (u.ciclo) setCiclo(u.ciclo)
          if (u.foto) {
            setAvatarUrl(u.foto)
            setImageLoadError(false)
          }
          if (u.descripcion) setIcebreaker(u.descripcion)
        }
      } catch (reason) {
        if (isMounted) setError(reason instanceof Error ? reason.message : "No se pudo cargar tu perfil")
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
      current.includes(interest) ? current.filter((item) => item !== interest) : [...current, interest],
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
      (item) => item.toLocaleLowerCase("es") === interest.toLocaleLowerCase("es"),
    )
    if (existingInterest) {
      setSelected((current) =>
        current.includes(existingInterest) ? current : [...current, existingInterest],
      )
      setNewInterest("")
      setInterestMessage("Ese interés ya estaba en la lista y lo seleccionamos por ti.")
      return
    }
    try {
      await createInterest(interest)
    } catch (reason) {
      setInterestMessage(reason instanceof Error ? reason.message : "No se pudo crear el interés")
      return
    }
    setAvailableInterests((current) => [...current, interest])
    setSelected((current) => [...current, interest])
    setNewInterest("")
    setInterestMessage(`Agregamos “${interest}” a tus intereses.`)
  }

  // Save personal info
  const handleSavePersonalInfo = async (e: React.FormEvent) => {
    e.preventDefault()
    setInfoMessage(null)
    if (!nombre.trim() || !apellido.trim()) {
      setInfoMessage({ type: "error", text: "Nombres y apellidos son requeridos." })
      return
    }
    setSavingInfo(true)
    try {
      const updated = await updateUser(userId, {
        nombre: nombre.trim(),
        apellido: apellido.trim(),
        carrera: carrera.trim() || null,
        ciclo: ciclo.trim() || null,
      })
      updateCurrentUser(updated)
      setInfoMessage({ type: "success", text: "¡Información personal actualizada con éxito!" })
    } catch (err) {
      setInfoMessage({ type: "error", text: err instanceof Error ? err.message : "Error al actualizar datos." })
    } finally {
      setSavingInfo(false)
    }
  }

  // Handle password change
  const handleChangePasswordSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setPasswordMessage(null)
    if (newPassword.length < 8) {
      setPasswordMessage({ type: "error", text: "La nueva contraseña debe tener al menos 8 caracteres." })
      return
    }
    if (newPassword !== confirmPassword) {
      setPasswordMessage({ type: "error", text: "Las contraseñas no coinciden." })
      return
    }
    setPasswordBusy(true)
    try {
      const res = await changePassword({
        current_password: currentPassword.trim() || undefined,
        new_password: newPassword,
      })
      setPasswordMessage({ type: "success", text: res.message || "¡Contraseña actualizada con éxito!" })
      setCurrentPassword("")
      setNewPassword("")
      setConfirmPassword("")
    } catch (err) {
      setPasswordMessage({ type: "error", text: err instanceof Error ? err.message : "Error al cambiar contraseña." })
    } finally {
      setPasswordBusy(false)
    }
  }

  // Save everything and proceed
  const handleSaveAndExplore = async () => {
    if (saving) return
    setError("")
    setSaving(true)
    try {
      await assignUserInterests(userId, {
        intereses_nombres: selected,
      })
      const updated = await updateUser(userId, {
        nombre: nombre.trim(),
        apellido: apellido.trim(),
        carrera: carrera.trim() || null,
        ciclo: ciclo.trim() || null,
        descripcion: icebreaker.trim(),
        ...(avatarUrl ? { foto: avatarUrl } : {}),
      })
      updateCurrentUser(updated)
      onNavigate("map")
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "No se pudo guardar el perfil")
    } finally {
      setSaving(false)
    }
  }

  const initials = `${(nombre || user?.nombre || "U")[0]?.toUpperCase() || ""}${(apellido || user?.apellido || "")[0]?.toUpperCase() || ""}`

  return (
    <main className="app-page social-setup screen-enter" style={{ paddingBottom: "90px" }}>
      {/* Lightbox Modal: Ver foto en grande */}
      {showPhotoModal && avatarUrl && !imageLoadError && (
        <div
          role="dialog"
          aria-modal="true"
          onClick={() => setShowPhotoModal(false)}
          style={{
            position: "fixed",
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: "rgba(16, 35, 63, 0.88)",
            backdropFilter: "blur(8px)",
            zIndex: 9999,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            padding: "20px",
          }}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            style={{
              position: "relative",
              maxWidth: "92vw",
              maxHeight: "85vh",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
            }}
          >
            <button
              type="button"
              onClick={() => setShowPhotoModal(false)}
              style={{
                position: "absolute",
                top: "-42px",
                right: "0",
                background: "rgba(255, 255, 255, 0.25)",
                border: "none",
                color: "#ffffff",
                fontSize: "20px",
                width: "36px",
                height: "36px",
                borderRadius: "50%",
                cursor: "pointer",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
              title="Cerrar vista"
              aria-label="Cerrar vista de foto"
            >
              ✕
            </button>
            <img
              src={avatarUrl}
              alt="Foto de perfil en grande"
              style={{
                maxWidth: "100%",
                maxHeight: "75vh",
                borderRadius: "16px",
                boxShadow: "0 25px 60px rgba(0,0,0,0.6)",
                objectFit: "contain",
                background: "#10233f",
              }}
            />
            <div style={{ marginTop: "14px", color: "#ffffff", fontSize: "15px", fontWeight: "700" }}>
              {nombre} {apellido}
            </div>
            <div style={{ fontSize: "12px", color: "rgba(255,255,255,0.7)" }}>
              {user?.correo_uni}
            </div>
          </div>
        </div>
      )}

      {/* Header */}
      <header className="wizard-header" style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <UiButton
          ariaLabel="Volver al mapa"
          className="header-back"
          onClick={() => onNavigate("map")}
        >
          <Icon name="back" size={22} />
        </UiButton>
        <span style={{ fontSize: "17px", fontWeight: "800", color: "var(--ink)", letterSpacing: "-0.5px" }}>
          Mi Perfil
        </span>
        <button
          type="button"
          onClick={() => logout()}
          style={{
            background: "none",
            border: "none",
            color: "var(--ink-muted)",
            fontSize: "12px",
            fontWeight: "600",
            cursor: "pointer",
            padding: "6px",
          }}
          title="Cerrar sesión"
        >
          Salir
        </button>
      </header>

      <section className="setup-content" style={{ maxWidth: "480px", margin: "0 auto" }}>
        {error && (
          <p className="form-error" role="alert" style={{ marginBottom: "16px" }}>
            {error}
          </p>
        )}

        {/* 1. TARJETA SOCIAL: FOTO Y CUENTA */}
        <div
          style={{
            background: "var(--paper, #ffffff)",
            borderRadius: "20px",
            padding: "24px 20px",
            boxShadow: "0 6px 24px rgba(16, 35, 63, 0.07)",
            border: "1px solid var(--line, #e5e8ed)",
            marginBottom: "18px",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            textAlign: "center",
          }}
        >
          {/* Avatar circular */}
          <div style={{ position: "relative", marginBottom: "12px" }}>
            <div
              onClick={() => {
                if (avatarUrl && !imageLoadError) {
                  setShowPhotoModal(true)
                } else {
                  fileInputRef.current?.click()
                }
              }}
              style={{
                width: "106px",
                height: "106px",
                borderRadius: "50%",
                border: "3px solid var(--blue, #1646a3)",
                boxShadow: "0 8px 24px rgba(22, 70, 163, 0.2)",
                overflow: "hidden",
                backgroundColor: "var(--blue-soft, #eaf0fb)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                cursor: "pointer",
                position: "relative",
              }}
              title={avatarUrl && !imageLoadError ? "Clic para ver foto en grande" : "Clic para añadir foto"}
            >
              {avatarUrl && !imageLoadError ? (
                <img
                  src={avatarUrl}
                  alt="Foto de perfil"
                  onError={() => setImageLoadError(true)}
                  style={{ width: "100%", height: "100%", objectFit: "cover" }}
                />
              ) : uploadingPhoto ? (
                <span style={{ fontSize: "11px", fontWeight: "bold", color: "var(--blue)" }}>Subiendo…</span>
              ) : (
                <span style={{ fontSize: "34px", fontWeight: "800", color: "var(--blue)" }}>
                  {initials || "UNI"}
                </span>
              )}
            </div>

            {/* Botón flotante para cambiar foto */}
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation()
                fileInputRef.current?.click()
              }}
              disabled={uploadingPhoto}
              style={{
                position: "absolute",
                bottom: "0",
                right: "0",
                width: "34px",
                height: "34px",
                borderRadius: "50%",
                backgroundColor: "var(--blue, #1646a3)",
                border: "2px solid #ffffff",
                color: "#ffffff",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                cursor: "pointer",
                boxShadow: "0 2px 8px rgba(0,0,0,0.2)",
              }}
              title="Cambiar foto de perfil"
              aria-label="Cambiar foto de perfil"
            >
              <Icon name="camera" size={17} />
            </button>
          </div>

          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            style={{ display: "none" }}
            onChange={handlePhotoSelect}
          />

          {/* Opciones según si ya hay foto o no */}
          {avatarUrl && !imageLoadError ? (
            <div style={{ display: "flex", gap: "10px", marginTop: "2px", marginBottom: "12px" }}>
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={uploadingPhoto}
                style={{
                  background: "var(--blue-soft, #eaf0fb)",
                  color: "var(--blue, #1646a3)",
                  border: "none",
                  borderRadius: "99px",
                  padding: "6px 14px",
                  fontSize: "12px",
                  fontWeight: "700",
                  cursor: "pointer",
                  display: "flex",
                  alignItems: "center",
                  gap: "6px",
                }}
              >
                <Icon name="camera" size={14} />
                {uploadingPhoto ? "Subiendo a R2…" : "Cambiar foto"}
              </button>

              <button
                type="button"
                onClick={() => setShowPhotoModal(true)}
                style={{
                  background: "transparent",
                  color: "var(--ink-muted, #657188)",
                  border: "1px solid var(--line, #e5e8ed)",
                  borderRadius: "99px",
                  padding: "6px 14px",
                  fontSize: "12px",
                  fontWeight: "600",
                  cursor: "pointer",
                }}
              >
                🔍 Ver foto
              </button>
            </div>
          ) : (
            <div style={{ margin: "2px 0 12px" }}>
              <div style={{ fontSize: "15px", fontWeight: "800", color: "var(--ink)" }}>Añade una foto de perfil</div>
              <p style={{ fontSize: "11px", color: "var(--ink-muted)", margin: "4px auto 10px", maxWidth: "260px", lineHeight: "1.4" }}>
                Una foto clara ayuda a que tus compañeros te reconozcan en el campus.
              </p>
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={uploadingPhoto}
                style={{
                  background: "var(--blue, #1646a3)",
                  color: "#ffffff",
                  border: "none",
                  borderRadius: "99px",
                  padding: "7px 20px",
                  fontSize: "12px",
                  fontWeight: "700",
                  cursor: "pointer",
                }}
              >
                {uploadingPhoto ? "Subiendo a Cloudflare R2…" : "+ Subir foto de perfil"}
              </button>
            </div>
          )}

          {/* Insignia institucional y usuario */}
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              background: "#e6f8ee",
              color: "#1b7340",
              padding: "5px 14px",
              borderRadius: "99px",
              fontSize: "11px",
              fontWeight: "700",
              marginTop: "2px",
            }}
          >
            <span>✓ Cuenta Verificada</span>
            <span style={{ color: "#2c7a55", opacity: 0.6 }}>•</span>
            <span style={{ fontWeight: "600" }}>{user?.correo_uni}</span>
          </div>
        </div>

        {/* 2. FORMULARIO DE INFORMACIÓN PERSONAL */}
        <form
          onSubmit={handleSavePersonalInfo}
          style={{
            background: "var(--paper, #ffffff)",
            borderRadius: "20px",
            padding: "20px",
            boxShadow: "0 6px 24px rgba(16, 35, 63, 0.07)",
            border: "1px solid var(--line, #e5e8ed)",
            marginBottom: "18px",
          }}
        >
          <div style={{ fontSize: "15px", fontWeight: "800", color: "var(--ink)", marginBottom: "14px" }}>
            Datos Personales
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px", marginBottom: "12px" }}>
            <div>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--ink-muted)", marginBottom: "4px" }}>
                Nombres
              </label>
              <input
                type="text"
                required
                value={nombre}
                onChange={(e) => setNombre(e.target.value)}
                placeholder="Tus nombres"
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: "10px",
                  border: "1px solid var(--line)",
                  fontSize: "13px",
                  background: "var(--cream, #f7f6f1)",
                  color: "var(--ink)",
                }}
              />
            </div>

            <div>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--ink-muted)", marginBottom: "4px" }}>
                Apellidos
              </label>
              <input
                type="text"
                required
                value={apellido}
                onChange={(e) => setApellido(e.target.value)}
                placeholder="Tus apellidos"
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: "10px",
                  border: "1px solid var(--line)",
                  fontSize: "13px",
                  background: "var(--cream, #f7f6f1)",
                  color: "var(--ink)",
                }}
              />
            </div>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1.4fr 1fr", gap: "12px", marginBottom: "14px" }}>
            <div>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--ink-muted)", marginBottom: "4px" }}>
                Carrera Profesional
              </label>
              <select
                value={carrera}
                onChange={(e) => setCarrera(e.target.value)}
                style={{
                  width: "100%",
                  padding: "10px 10px",
                  borderRadius: "10px",
                  border: "1px solid var(--line)",
                  fontSize: "12px",
                  background: "var(--cream, #f7f6f1)",
                  color: "var(--ink)",
                }}
              >
                <option value="">Selecciona tu carrera</option>
                <option value="Ingeniería de Sistemas">Ingeniería de Sistemas</option>
                <option value="Ingeniería Industrial">Ingeniería Industrial</option>
                <option value="Ingeniería de Software">Ingeniería de Software</option>
                <option value="Ciencia de la Computación">Ciencia de la Computación</option>
                <option value="Ingeniería Mecánica">Ingeniería Mecánica</option>
                <option value="Ingeniería Civil">Ingeniería Civil</option>
                <option value="Otra Carrera UNI">Otra Carrera UNI</option>
              </select>
            </div>

            <div>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--ink-muted)", marginBottom: "4px" }}>
                Ciclo
              </label>
              <select
                value={ciclo}
                onChange={(e) => setCiclo(e.target.value)}
                style={{
                  width: "100%",
                  padding: "10px 10px",
                  borderRadius: "10px",
                  border: "1px solid var(--line)",
                  fontSize: "12px",
                  background: "var(--cream, #f7f6f1)",
                  color: "var(--ink)",
                }}
              >
                <option value="">Selecciona ciclo</option>
                {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((c) => (
                  <option key={c} value={`Ciclo ${c}`}>{`Ciclo ${c}`}</option>
                ))}
                <option value="Egresado">Egresado</option>
              </select>
            </div>
          </div>

          {infoMessage && (
            <div
              style={{
                fontSize: "12px",
                color: infoMessage.type === "success" ? "#1b7340" : "#c5221f",
                backgroundColor: infoMessage.type === "success" ? "#e6f8ee" : "#fce8e6",
                padding: "8px 12px",
                borderRadius: "8px",
                marginBottom: "12px",
              }}
            >
              {infoMessage.text}
            </div>
          )}

          <div style={{ display: "flex", justifyContent: "flex-end" }}>
            <button
              type="submit"
              disabled={savingInfo}
              style={{
                background: "var(--blue, #1646a3)",
                color: "#ffffff",
                border: "none",
                borderRadius: "99px",
                padding: "8px 20px",
                fontSize: "12px",
                fontWeight: "700",
                cursor: "pointer",
              }}
            >
              {savingInfo ? "Guardando…" : "Guardar datos"}
            </button>
          </div>
        </form>

        {/* 3. CAMBIO DE CONTRASEÑA */}
        <div
          style={{
            background: "var(--paper, #ffffff)",
            borderRadius: "20px",
            padding: "16px 20px",
            boxShadow: "0 6px 24px rgba(16, 35, 63, 0.07)",
            border: "1px solid var(--line, #e5e8ed)",
            marginBottom: "24px",
          }}
        >
          <div
            onClick={() => setShowPasswordSection(!showPasswordSection)}
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              cursor: "pointer",
              userSelect: "none",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <span style={{ fontSize: "16px" }}>🔒</span>
              <span style={{ fontSize: "14px", fontWeight: "700", color: "var(--ink)" }}>Cambiar contraseña</span>
            </div>
            <span style={{ fontSize: "12px", color: "var(--ink-muted)", fontWeight: "bold" }}>
              {showPasswordSection ? "Ocultar ▲" : "Modificar ▼"}
            </span>
          </div>

          {showPasswordSection && (
            <form onSubmit={handleChangePasswordSubmit} style={{ marginTop: "16px", paddingTop: "14px", borderTop: "1px solid var(--line)" }}>
              <div style={{ marginBottom: "10px" }}>
                <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--ink-muted)", marginBottom: "4px" }}>
                  Contraseña actual
                </label>
                <input
                  type="password"
                  value={currentPassword}
                  onChange={(e) => setCurrentPassword(e.target.value)}
                  placeholder="Tu contraseña actual"
                  style={{
                    width: "100%",
                    padding: "9px 12px",
                    borderRadius: "10px",
                    border: "1px solid var(--line)",
                    fontSize: "13px",
                    background: "var(--cream, #f7f6f1)",
                  }}
                />
                <span style={{ fontSize: "10px", color: "var(--ink-muted)", display: "block", marginTop: "3px" }}>
                  (Si te registraste con Google y aún no tienes contraseña, déjalo vacío)
                </span>
              </div>

              <div style={{ marginBottom: "10px" }}>
                <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--ink-muted)", marginBottom: "4px" }}>
                  Nueva contraseña (mínimo 8 caracteres)
                </label>
                <input
                  type="password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  placeholder="Nueva contraseña"
                  required
                  minLength={8}
                  style={{
                    width: "100%",
                    padding: "9px 12px",
                    borderRadius: "10px",
                    border: "1px solid var(--line)",
                    fontSize: "13px",
                    background: "var(--cream, #f7f6f1)",
                  }}
                />
              </div>

              <div style={{ marginBottom: "14px" }}>
                <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--ink-muted)", marginBottom: "4px" }}>
                  Confirmar nueva contraseña
                </label>
                <input
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="Repite la nueva contraseña"
                  required
                  minLength={8}
                  style={{
                    width: "100%",
                    padding: "9px 12px",
                    borderRadius: "10px",
                    border: "1px solid var(--line)",
                    fontSize: "13px",
                    background: "var(--cream, #f7f6f1)",
                  }}
                />
              </div>

              {passwordMessage && (
                <div
                  style={{
                    fontSize: "12px",
                    color: passwordMessage.type === "success" ? "#1b7340" : "#c5221f",
                    backgroundColor: passwordMessage.type === "success" ? "#e6f8ee" : "#fce8e6",
                    padding: "8px 12px",
                    borderRadius: "8px",
                    marginBottom: "12px",
                  }}
                >
                  {passwordMessage.text}
                </div>
              )}

              <div style={{ display: "flex", justifyContent: "flex-end" }}>
                <button
                  type="submit"
                  disabled={passwordBusy}
                  style={{
                    background: "var(--ink, #10233f)",
                    color: "#ffffff",
                    border: "none",
                    borderRadius: "99px",
                    padding: "8px 18px",
                    fontSize: "12px",
                    fontWeight: "700",
                    cursor: "pointer",
                  }}
                >
                  {passwordBusy ? "Actualizando…" : "Actualizar contraseña"}
                </button>
              </div>
            </form>
          )}
        </div>

        {/* SEPARADOR: TUS INTERESES Y CONEXIONES SOCIALES */}
        <div style={{ display: "flex", alignItems: "center", gap: "10px", margin: "30px 0 16px" }}>
          <div style={{ flex: 1, height: "1px", background: "var(--line, #e5e8ed)" }} />
          <span style={{ fontSize: "11px", fontWeight: "800", color: "var(--ink-muted)", letterSpacing: "1px", textTransform: "uppercase" }}>
            Tus Intereses & Conexiones
          </span>
          <div style={{ flex: 1, height: "1px", background: "var(--line, #e5e8ed)" }} />
        </div>

        {/* 4. ¿QUÉ TE MUEVE? (SECCIÓN ORIGINAL PRESERVADA) */}
        <div className="eyebrow">TU PERFIL SOCIAL</div>
        <div className="display-title">¿Qué te mueve?</div>
        <p className="lead">
          Elige al menos tres intereses. Los usaremos para mostrarte compañeros con quien ya tienes algo en común en el campus.
        </p>

        <div className="interest-grid">
          {availableInterests.map((interest) => (
            <UiButton
              className={`interest-chip ${selected.includes(interest) ? "interest-chip--selected" : ""}`}
              key={interest}
              disabled={loading}
              onClick={() => toggleInterest(interest)}
            >
              {selected.includes(interest) && <Icon name="check" size={15} />}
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
            <UiButton ariaLabel="Agregar interés" className="custom-interest__add" type="submit">
              Agregar
            </UiButton>
          </div>
          <div className="custom-interest__hint" aria-live="polite">
            {interestMessage || "Presiona Enter o Agregar para crear una etiqueta."}
          </div>
        </form>

        <div className="selection-note" style={{ marginBottom: "24px" }}>
          {selected.length} {selected.length === 1 ? "interés seleccionado" : "intereses seleccionados"}
        </div>

        {/* 5. ROMPE EL HIELO / FRASE (SECCIÓN ORIGINAL PRESERVADA) */}
        <div style={{ display: "flex", alignItems: "center", gap: "10px", margin: "24px 0 16px" }}>
          <div style={{ flex: 1, height: "1px", background: "var(--line, #e5e8ed)" }} />
          <span style={{ fontSize: "11px", fontWeight: "800", color: "var(--ink-muted)", letterSpacing: "1px", textTransform: "uppercase" }}>
            Sobre ti & Mensaje
          </span>
          <div style={{ flex: 1, height: "1px", background: "var(--line, #e5e8ed)" }} />
        </div>

        <div className="eyebrow">ROMPE EL HIELO</div>
        <div className="display-title">Cuéntanos algo más</div>
        <p className="lead">
          Una buena frase hace que iniciar una conversación se sienta mucho más natural.
        </p>

        <div className="prompt-list">
          {["Háblame de...", "Busco a alguien para...", "Lo mejor que he comido aquí es..."].map((item) => (
            <UiButton
              className={`prompt-option ${prompt === item ? "prompt-option--selected" : ""}`}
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
          placeholder="Escribe algo sobre ti..."
        />
        <div className="input-tip">
          Sé tú mismo. Las mejores conexiones empiezan con algo auténtico.
        </div>

        {/* Previsualización social de cómo te verán otros en el campus */}
        <div className="setup-preview" style={{ margin: "20px 0" }}>
          <div className="setup-preview__avatar" style={{ overflow: "hidden" }}>
            {avatarUrl && !imageLoadError ? (
              <img
                src={avatarUrl}
                alt="Foto de perfil"
                style={{ width: "100%", height: "100%", objectFit: "cover" }}
              />
            ) : (
              initials || "UNI"
            )}
          </div>
          <div>
            <span>ASÍ TE VERÁN EN EL CAMPUS</span>
            <strong>{prompt}</strong>
            <p>{icebreaker || "¡Hola! Estoy en campus FIIS listo para estudiar o compartir un café."}</p>
          </div>
        </div>

        {/* Botón final para guardar todo */}
        <UiButton
          className="primary-button setup-next"
          onClick={handleSaveAndExplore}
          disabled={saving}
          style={{ width: "100%", marginTop: "16px", marginBottom: "16px" }}
        >
          {saving ? "Guardando todo…" : "Guardar perfil y explorar el mapa"}
          <Icon name="sparkles" size={19} />
        </UiButton>

        {/* Cerrar sesión al fondo del perfil */}
        <div style={{ textAlign: "center", marginTop: "12px" }}>
          <button
            type="button"
            onClick={() => logout()}
            style={{
              background: "transparent",
              border: "none",
              color: "#c5221f",
              fontSize: "13px",
              fontWeight: "600",
              cursor: "pointer",
              padding: "8px",
            }}
          >
            Cerrar sesión en este dispositivo
          </button>
        </div>
      </section>

      <BottomNav active="profile" onNavigate={onNavigate} />
    </main>
  )
}
