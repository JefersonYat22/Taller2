import type { ReactNode, ButtonHTMLAttributes } from "react"

export function UiButton({
  children,
  className = "",
  onClick,
  ariaLabel,
  type = "button",
  ...props
}: {
  children: ReactNode
  className?: string
  onClick?: () => void
  ariaLabel?: string
} & ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      {...props}
      type={type}
      className={`ui-button ${className}`}
      onClick={onClick}
      aria-label={ariaLabel}
    >
      {children}
    </button>
  )
}
