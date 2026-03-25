interface Props {
  value: number
  onChange: (v: number) => void
  options: { value: number; description: string }[]
  label?: string
  disabled?: boolean
}

export function EnumSelect({ value, onChange, options, label, disabled }: Props) {
  return (
    <div className="flex flex-col gap-1.5">
      {label && (
        <span className="text-xs text-[var(--color-text-secondary)]">{label}</span>
      )}
      <select
        value={value}
        disabled={disabled}
        onChange={(e) => onChange(Number(e.target.value))}
        className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2.5 text-sm outline-none focus:border-[var(--color-primary)] disabled:opacity-50 disabled:cursor-not-allowed min-h-[44px]"
      >
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.description}
          </option>
        ))}
      </select>
    </div>
  )
}
