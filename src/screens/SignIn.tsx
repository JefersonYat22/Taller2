import { Logo } from "../components/common/Logo"
import { UiButton } from "../components/common/UiButton"
import { useEffect, useRef, useState, type FormEvent } from "react"
import { createUser, login, verifyEmail, resendVerificationCode, googleLogin } from "../api/users"
import { useAuth } from "../auth"

declare global {
  interface Window {
    google?: any
  }
}

const EMAIL_FORMAT_ERROR = "Ingresa un correo electrónico válido."

function isValidEmail(value: string) {
  const parts = value.trim().toLowerCase().split("@")
  return parts.length === 2 && parts[0].length > 0 && parts[1].includes(".")
}

export function SignIn({ onContinue }: { onContinue: () => void }) {
  const { authenticate } = useAuth()
  const [register, setRegister] = useState(false)
  const [verifying, setVerifying] = useState(false)
  const [otpCode, setOtpCode] = useState("")
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState("")
  const [notice, setNotice] = useState("")
  const [email, setEmail] = useState("")
  const mainRef = useRef<HTMLElement>(null)
  const googleButtonRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    mainRef.current?.scrollTo(0, 0)
  }, [register, verifying])

  useEffect(() => {
    if (verifying) return

    const clientId =
      (import.meta as any).env?.VITE_GOOGLE_CLIENT_ID ||
      "454403570236-vor7b9tqrntjpng3difkh0tf7iousrlr.apps.googleusercontent.com"

    const renderGoogleBtn = () => {
      if (!window.google?.accounts?.id || !googleButtonRef.current) return
      try {
        window.google.accounts.id.initialize({
          client_id: clientId,
          callback: async (res: { credential?: string }) => {
            if (!res.credential) return
            setBusy(true)
            setError("")
            try {
              const result = await googleLogin(res.credential)
              authenticate(result.access_token, result.user)
              onContinue()
            } catch (reason) {
              setError(
                reason instanceof Error
                  ? reason.message
                  : "No se pudo iniciar sesión con Google",
              )
            } finally {
              setBusy(false)
            }
          },
        })
        googleButtonRef.current.innerHTML = ""
        window.google.accounts.id.renderButton(googleButtonRef.current, {
          theme: "outline",
          size: "large",
          width: 320,
          text: register ? "signup_with" : "signin_with",
          shape: "pill",
        })
      } catch (e) {
        console.error("Error inicializando Google Sign-In:", e)
      }
    }

    if (window.google?.accounts?.id) {
      renderGoogleBtn()
    } else {
      const interval = setInterval(() => {
        if (window.google?.accounts?.id) {
          clearInterval(interval)
          renderGoogleBtn()
        }
      }, 200)
      return () => clearInterval(interval)
    }
  }, [verifying, register])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy) return
    const data = new FormData(event.currentTarget)
    const correo_uni = String(data.get("email") || email).trim().toLowerCase()
    const password = String(data.get("password") || "")
    setError("")
    setNotice("")

    if (verifying) {
      if (!otpCode || otpCode.trim().length !== 6) {
        setError("Ingresa el código numérico de 6 dígitos.")
        return
      }
      setBusy(true)
      try {
        await verifyEmail({ correo_uni, codigo: otpCode.trim() })
        setVerifying(false)
        setRegister(false)
        setNotice("¡Correo verificado con éxito! Ya puedes iniciar sesión con tu contraseña.")
      } catch (reason) {
        setError(reason instanceof Error ? reason.message : "Código inválido o expirado.")
      } finally {
        setBusy(false)
      }
      return
    }

    if (register && !isValidEmail(correo_uni)) {
      setError(EMAIL_FORMAT_ERROR)
      return
    }
    if (register && password !== data.get("confirm")) {
      setError("Las contraseñas no coinciden.")
      return
    }

    setBusy(true)
    try {
      if (register) {
        await createUser({
          nombre: String(data.get("nombre")).trim(),
          apellido: String(data.get("apellido")).trim(),
          correo_uni,
          password,
        })
        setVerifying(true)
        setNotice(`Te enviamos un código de 6 dígitos a ${correo_uni}. Ingrésalo a continuación para activar tu cuenta.`)
      } else {
        const result = await login({ correo_uni, password })
        authenticate(result.access_token, result.user)
        onContinue()
      }
    } catch (reason) {
      const msg = reason instanceof Error ? reason.message : "No se pudo completar la solicitud."
      setError(msg)
      // Si el error indica que falta verificar el correo, cambiamos automáticamente a la pantalla de verificación
      if (msg.toLowerCase().includes("verificar tu correo")) {
        setVerifying(true)
      }
    } finally {
      setBusy(false)
    }
  }

  async function handleResendCode() {
    if (!email || busy) return
    setBusy(true)
    setError("")
    setNotice("")
    try {
      await resendVerificationCode(email.trim().toLowerCase())
      setNotice(`Se reenvió un nuevo código de verificación a ${email}.`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "No se pudo reenviar el código.")
    } finally {
      setBusy(false)
    }
  }

  return (
    <main ref={mainRef} className="signin screen-enter">
      <div className="signin__glow signin__glow--one" />
      <div className="signin__glow signin__glow--two" />
      <div className="signin__content">
        <div className="signin__identity">
          <Logo />
          <p>Tu vida universitaria, más simple.</p>
        </div>
        <div className="signin__action">
          <h1 className="auth-title">
            {verifying ? "Verificar correo" : register ? "Crear cuenta" : "Iniciar sesión"}
          </h1>

          <form
            className="auth-form"
            onSubmit={submit}
            key={verifying ? "verify" : register ? "register" : "login"}
          >
            <fieldset disabled={busy}>
              {verifying ? (
                <>
                  <p className="auth-help" style={{ marginTop: 0, marginBottom: "1rem" }}>
                    Revisa la bandeja de entrada o spam de <strong>{email}</strong> e ingresa el código enviado:
                  </p>
                  <label>
                    Código de verificación (6 dígitos)
                    <input
                      name="otp"
                      type="text"
                      inputMode="numeric"
                      pattern="[0-9]{6}"
                      required
                      maxLength={6}
                      value={otpCode}
                      onChange={(e) => setOtpCode(e.target.value.replace(/\D/g, ""))}
                      placeholder="Ej: 582914"
                      style={{ textAlign: "center", fontSize: "1.3rem", letterSpacing: "4px", fontWeight: "bold" }}
                      autoFocus
                    />
                  </label>
                  <div style={{ textAlign: "right", marginTop: "-0.25rem", marginBottom: "0.5rem" }}>
                    <button
                      type="button"
                      onClick={handleResendCode}
                      disabled={busy}
                      style={{ background: "none", border: "none", color: "var(--lime)", cursor: "pointer", fontSize: "0.85rem", textDecoration: "underline" }}
                    >
                      ¿No te llegó? Reenviar código
                    </button>
                  </div>
                </>
              ) : (
                <>
                  {register && (
                    <>
                      <label>
                        Nombre
                        <input
                          name="nombre"
                          autoComplete="given-name"
                          required
                          maxLength={100}
                        />
                      </label>
                      <label>
                        Apellidos
                        <input
                          name="apellido"
                          autoComplete="family-name"
                          required
                          maxLength={100}
                        />
                      </label>
                    </>
                  )}
                  <label>
                    Correo electrónico
                    <input
                      name="email"
                      type="email"
                      autoComplete="username"
                      required
                      maxLength={150}
                      value={email}
                      onChange={(e) => {
                        const value = e.target.value
                        setEmail(value)
                        if (isValidEmail(value)) {
                          setError((current) => current === EMAIL_FORMAT_ERROR ? "" : current)
                        }
                      }}
                      placeholder="tu.correo@uni.pe o tu@gmail.com"
                    />
                  </label>
                  <label>
                    Contraseña
                    <input
                      name="password"
                      type="password"
                      autoComplete={register ? "new-password" : "current-password"}
                      required
                      minLength={register ? 8 : 1}
                      maxLength={128}
                    />
                  </label>
                  {register && (
                    <label>
                      Confirmar contraseña
                      <input
                        name="confirm"
                        type="password"
                        autoComplete="new-password"
                        required
                        minLength={8}
                        maxLength={128}
                      />
                    </label>
                  )}
                  {register && (
                    <p className="auth-help">Usa al menos 8 caracteres.</p>
                  )}
                </>
              )}

              {error && (
                <p className="auth-error" role="alert">
                  {error}
                </p>
              )}
              {notice && (
                <p className="auth-notice" role="status">
                  {notice}
                </p>
              )}

              <UiButton
                className="primary-button"
                type="submit"
                disabled={busy}
              >
                {busy
                  ? "Procesando…"
                  : verifying
                  ? "Confirmar código"
                  : register
                  ? "Registrarme"
                  : "Ingresar"}
              </UiButton>
            </fieldset>
          </form>

          {!verifying && (
            <div
              style={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                margin: "1.25rem 0 0.5rem",
                width: "100%",
              }}
            >
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  width: "100%",
                  gap: "0.75rem",
                  marginBottom: "1rem",
                }}
              >
                <div
                  style={{
                    flex: 1,
                    height: "1px",
                    background: "rgba(255, 255, 255, 0.15)",
                  }}
                />
                <span
                  style={{
                    fontSize: "0.78rem",
                    color: "rgba(255, 255, 255, 0.6)",
                    textTransform: "uppercase",
                    letterSpacing: "1px",
                  }}
                >
                  o continúa con
                </span>
                <div
                  style={{
                    flex: 1,
                    height: "1px",
                    background: "rgba(255, 255, 255, 0.15)",
                  }}
                />
              </div>
              <div
                ref={googleButtonRef}
                style={{
                  minHeight: "44px",
                  display: "flex",
                  justifyContent: "center",
                  width: "100%",
                }}
              />
            </div>
          )}

          <UiButton
            className="auth-switch"
            disabled={busy}
            onClick={() => {
              if (verifying) {
                setVerifying(false)
                setRegister(false)
              } else {
                setRegister(!register)
              }
              setError("")
              setNotice("")
            }}
          >
            {verifying
              ? "Volver a iniciar sesión"
              : register
              ? "Ya tengo cuenta. Iniciar sesión"
              : "Crear una cuenta"}
          </UiButton>
          <p className="signin__note">
            Ingresa con tu correo institucional o personal
          </p>
        </div>
      </div>
      <div className="signin__footer">Conecta, comparte y vive la UNI</div>
    </main>
  )
}
