import { useState, useRef, useCallback, useEffect } from 'react'

interface Props {
  value: number
  onChange: (v: number) => void
  min: number
  max: number
  step: number
  label?: string
  unit?: string
  disabled?: boolean
}

export function RangeSlider({ value, onChange, min, max, step, label, unit, disabled }: Props) {
  // Local value for real-time display during drag
  const [localValue, setLocalValue] = useState(value)
  const debounceRef = useRef<ReturnType<typeof setTimeout>>(null)

  // Sync external value to local when it changes from outside
  useEffect(() => {
    setLocalValue(value)
  }, [value])

  const handleInput = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const v = Number(e.target.value)
      setLocalValue(v)

      // Debounce the actual onChange callback
      if (debounceRef.current) {
        clearTimeout(debounceRef.current)
      }
      debounceRef.current = setTimeout(() => {
        onChange(v)
      }, 300)
    },
    [onChange],
  )

  // Clean up on unmount
  useEffect(() => {
    return () => {
      if (debounceRef.current) {
        clearTimeout(debounceRef.current)
      }
    }
  }, [])

  const pct = max !== min ? ((localValue - min) / (max - min)) * 100 : 0

  return (
    <div className="flex flex-col gap-1.5">
      {label && (
        <div className="flex items-center justify-between">
          <span className="text-xs text-[var(--color-text-secondary)]">{label}</span>
          <span className="text-sm font-mono tabular-nums">
            {localValue}
            {unit && <span className="text-xs text-[var(--color-text-secondary)] ml-0.5">{unit}</span>}
          </span>
        </div>
      )}
      <div className="flex items-center gap-2">
        <span className="text-xs text-[var(--color-text-secondary)] min-w-[2rem] text-right tabular-nums font-mono">
          {min}
        </span>
        <input
          type="range"
          min={min}
          max={max}
          step={step}
          value={localValue}
          disabled={disabled}
          onChange={handleInput}
          className="flex-1 h-2 rounded-full appearance-none cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed
            [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-6 [&::-webkit-slider-thumb]:h-6
            [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-[var(--color-primary)]
            [&::-webkit-slider-thumb]:shadow [&::-webkit-slider-thumb]:cursor-pointer
            [&::-moz-range-thumb]:w-6 [&::-moz-range-thumb]:h-6 [&::-moz-range-thumb]:rounded-full
            [&::-moz-range-thumb]:bg-[var(--color-primary)] [&::-moz-range-thumb]:border-0
            [&::-moz-range-thumb]:cursor-pointer"
          style={{
            background: disabled
              ? 'var(--color-surface-hover)'
              : `linear-gradient(to right, var(--color-primary) ${pct}%, var(--color-surface-hover) ${pct}%)`,
          }}
        />
        <span className="text-xs text-[var(--color-text-secondary)] min-w-[2rem] tabular-nums font-mono">
          {max}
        </span>
      </div>
    </div>
  )
}
