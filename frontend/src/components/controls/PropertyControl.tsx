import { Lock } from 'lucide-react'
import type { MiotProperty } from '../../api/devices'
import { BooleanToggle } from './BooleanToggle'
import { RangeSlider } from './RangeSlider'
import { EnumSelect } from './EnumSelect'

interface Props {
  property: MiotProperty
  value: unknown
  onChange: (value: unknown) => void
  disabled?: boolean
}

export function PropertyControl({ property, value, onChange, disabled }: Props) {
  const isReadOnly = !property.access.includes('write')
  const label = property.description

  const unitSuffix = property.unit && property.unit !== 'none' ? (
    <span className="text-xs text-[var(--color-text-secondary)] ml-1">{property.unit}</span>
  ) : null

  // Read-only property: display as text with distinct styling
  if (isReadOnly) {
    return (
      <div className="flex flex-col gap-1.5 bg-[var(--color-surface-hover)]/50 rounded-lg p-3">
        <div className="flex items-center gap-1.5">
          <Lock size={12} className="text-[var(--color-text-secondary)] shrink-0" />
          <span className="text-xs text-[var(--color-text-secondary)]">{label}</span>
        </div>
        <span className="text-sm">
          {value === undefined || value === null ? '--' : String(value)}
          {unitSuffix}
        </span>
      </div>
    )
  }

  // Boolean toggle
  if (property.format === 'bool') {
    return (
      <BooleanToggle
        value={Boolean(value)}
        onChange={onChange}
        label={label}
        disabled={disabled}
      />
    )
  }

  // Enum select (value_list takes priority over range for enum-like properties)
  if (property.value_list && property.value_list.length > 0) {
    return (
      <div className="flex flex-col gap-1.5">
        <EnumSelect
          value={Number(value) || 0}
          onChange={onChange}
          options={property.value_list}
          label={label}
          disabled={disabled}
        />
        {unitSuffix && <div className="text-right">{unitSuffix}</div>}
      </div>
    )
  }

  // Numeric range slider
  if (
    (property.format.includes('uint') ||
      property.format.includes('int') ||
      property.format.includes('float')) &&
    property.value_range
  ) {
    return (
      <RangeSlider
        value={Number(value) || property.value_range.min}
        onChange={onChange}
        min={property.value_range.min}
        max={property.value_range.max}
        step={property.value_range.step}
        label={label}
        unit={property.unit}
        disabled={disabled}
      />
    )
  }

  // Fallback: text display with value
  return (
    <div className="flex flex-col gap-1.5">
      <span className="text-xs text-[var(--color-text-secondary)]">{label}</span>
      <span className="text-sm py-2">
        {value === undefined || value === null ? '--' : String(value)}
        {unitSuffix}
      </span>
    </div>
  )
}
