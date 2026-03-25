interface Props {
  value: boolean
  onChange: (v: boolean) => void
  label?: string
  disabled?: boolean
}

export function BooleanToggle({ value, onChange, label, disabled }: Props) {
  return (
    <div className="flex flex-col gap-1.5">
      {label && (
        <span className="text-xs text-[var(--color-text-secondary)]">{label}</span>
      )}
      <div className="flex items-center gap-3">
        <button
          type="button"
          role="switch"
          aria-checked={value}
          disabled={disabled}
          onClick={() => onChange(!value)}
          className="relative inline-flex h-8 w-14 shrink-0 items-center rounded-full disabled:opacity-50 disabled:cursor-not-allowed min-w-[56px] min-h-[44px]"
          style={{
            backgroundColor: value ? 'var(--color-primary)' : 'var(--color-surface-hover)',
            transition: 'background-color 0.3s ease',
          }}
        >
          <span
            className="inline-block h-6 w-6 rounded-full bg-white shadow"
            style={{
              transform: value ? 'translateX(28px)' : 'translateX(4px)',
              transition: 'transform 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            }}
          />
        </button>
        <span
          className="text-sm select-none"
          style={{
            color: value ? 'var(--color-primary)' : 'var(--color-text-secondary)',
            transition: 'color 0.3s ease',
          }}
        >
          {value ? '开' : '关'}
        </span>
      </div>
    </div>
  )
}
