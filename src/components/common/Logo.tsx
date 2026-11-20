export function Logo({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`logo ${compact ? "logo--compact" : ""}`}>
      <div className="logo__mark">
        <span />
        <span />
        <span />
      </div>
      <div className="logo__word">
        Conectate<span>UNI</span>
      </div>
    </div>
  )
}
