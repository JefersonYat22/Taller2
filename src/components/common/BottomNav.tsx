import type { Screen, IconName } from "../../types"
import { Icon } from "./Icon"
import { UiButton } from "./UiButton"

const navItems: {
  key: Screen
  label: string
  icon: IconName
}[] = [
  { key: "home", label: "Inicio", icon: "home" },
  { key: "map", label: "Mapa", icon: "map" },
  { key: "chats", label: "Chats", icon: "chat" },
  { key: "profile", label: "Perfil", icon: "user" },
]

export function BottomNav({
  active,
  onNavigate,
}: {
  active: Screen
  onNavigate: (screen: Screen) => void
}) {
  return (
    <nav className="bottom-nav">
      {navItems.map((item) => (
        <UiButton
          ariaLabel={item.label}
          className={`nav-item ${
            active === item.key ? "nav-item--active" : ""
          }`}
          key={item.key}
          onClick={() => onNavigate(item.key)}
        >
          <Icon name={item.icon} size={23} />
          <span>{item.label}</span>
        </UiButton>
      ))}
    </nav>
  )
}
