import type { Screen } from "../types"
import { AppHeader } from "../components/common/AppHeader"
import { BottomNav } from "../components/common/BottomNav"
import { Icon } from "../components/common/Icon"
import { UiButton } from "../components/common/UiButton"

export function PlaceholderScreen({
  onNavigate,
}: {
  onNavigate: (screen: Screen) => void
}) {
  return (
    <main className="app-page screen-enter">
      <AppHeader />
      <section className="placeholder-content">
        <div className="placeholder-icon">
          <Icon name="calendar" size={32} />
        </div>
        <div className="page-title">Mi horario</div>
        <p>Aquí encontrarás tus clases organizadas por día.</p>
        <UiButton className="primary-button" onClick={() => onNavigate("home")}>
          Volver al inicio
        </UiButton>
      </section>
      <BottomNav active="schedule" onNavigate={onNavigate} />
    </main>
  )
}
