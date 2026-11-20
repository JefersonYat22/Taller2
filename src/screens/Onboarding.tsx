import { useState } from "react"
import { Logo } from "../components/common/Logo"
import { Icon } from "../components/common/Icon"
import { UiButton } from "../components/common/UiButton"
import { useAuth } from "../auth"
import { updateUser } from "../api"

export function Onboarding({ onConfirm }: { onConfirm: () => void }) {
  const { user } = useAuth()
  const [cycle, setCycle] = useState(user?.ciclo || "2026-2")
  const [error, setError] = useState("")
  const [saving, setSaving] = useState(false)
  return (
    <main className="onboarding screen-enter">
      <header className="simple-header">
        <Logo compact />
        <div className="step-label">PASO 1 DE 1</div>
      </header>
      <section className="onboarding__body">
        <div className="welcome-mark">
          <Icon name="sparkles" size={26} />
        </div>
        <div className="eyebrow">BIENVENIDA A CONECTATEUNI</div>
        <div className="display-title">¡Hola, {user?.nombre}!</div>
        <p className="lead">
          Estamos a un paso de personalizar tu experiencia en la UNI.
        </p>

        <label className="field-label" htmlFor="cycle">
          ¿Cuál fue tu ciclo de ingreso?
        </label>
        <div className="select-wrap">
          <select
            id="cycle"
            value={cycle}
            onChange={(event) => setCycle(event.target.value)}
          >
            {[
              "2026-2",
              "2026-1",
              "2025-2",
              "2025-1",
              "2024-2",
              "2024-1",
              "2023-2",
              "2023-1",
              "2022-2",
              "2022-1",
              "2021-2",
              "2021-1",
              "2020-2",
              "2020-1",
              "2019-2",
              "2019-1",
              "2018-2",
            ].map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>
          <Icon name="chevron" size={20} />
        </div>
        <p className="field-help">
          Esto nos ayuda a mostrarte información relevante.
        </p>

        <div className="data-card">
          <div className="data-card__top">
            <div className="avatar">
              {user?.nombre[0]}
              {user?.apellido[0]}
            </div>
            <div>
              <div className="data-card__name">
                {user?.nombre} {user?.apellido}
              </div>
              <div className="verified">CUENTA INSTITUCIONAL</div>
            </div>
          </div>
          <div className="data-row">
            <span>Nombre completo</span>
            <strong>
              {user?.nombre} {user?.apellido}
            </strong>
          </div>
          <div className="data-row">
            <span>Correo institucional</span>
            <strong>{user?.correo_uni}</strong>
          </div>
        </div>
        {error && (
          <p className="form-error" role="alert">
            {error}
          </p>
        )}
        <UiButton
          className="primary-button"
          disabled={saving}
          onClick={async () => {
            if (!user) return
            setSaving(true)
            setError("")
            try {
              await updateUser(user.id, { ciclo: cycle })
              onConfirm()
            } catch (reason) {
              setError(
                reason instanceof Error ? reason.message : "No se pudo guardar",
              )
            } finally {
              setSaving(false)
            }
          }}
        >
          Confirmar que mis datos son correctos
          <Icon name="arrow" size={20} />
        </UiButton>
      </section>
    </main>
  )
}
