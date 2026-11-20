import { Logo } from "./Logo"
import { UiButton } from "./UiButton"
import { Icon } from "./Icon"

export function AppHeader() {
  return (
    <header className="app-header">
      <Logo compact />
      <UiButton ariaLabel="Notificaciones" className="icon-button">
        <Icon name="bell" size={21} />
        <span className="notification-dot" />
      </UiButton>
    </header>
  )
}
