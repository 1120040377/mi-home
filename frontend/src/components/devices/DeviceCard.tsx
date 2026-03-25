import {
  Lightbulb,
  Plug,
  Thermometer,
  HelpCircle,
  Trash2,
  Bot,
  PanelTop,
  Camera,
  Wind,
  Router,
} from 'lucide-react'
import type { Device } from '../../api/devices'
import type { LucideIcon } from 'lucide-react'

const typeIcons: Record<string, LucideIcon> = {
  light: Lightbulb,
  switch: Plug,
  sensor: Thermometer,
}

function getDeviceIcon(model: string, deviceType: string): LucideIcon {
  if (model.includes('light') || model.includes('yeelink')) return Lightbulb
  if (model.includes('plug') || model.includes('switch') || model.includes('cuco')) return Plug
  if (model.includes('sensor') || model.includes('weather')) return Thermometer
  if (model.includes('vacuum') || model.includes('roborock')) return Bot
  if (model.includes('curtain')) return PanelTop
  if (model.includes('camera')) return Camera
  if (model.includes('air') || model.includes('purifier')) return Wind
  if (model.includes('gateway') || model.includes('hub')) return Router
  // Fallback to deviceType mapping
  return typeIcons[deviceType] || HelpCircle
}

interface Props {
  device: Device
  onDelete?: (id: string) => void
  onClick?: (id: string) => void
}

export function DeviceCard({ device, onDelete, onClick }: Props) {
  const Icon = getDeviceIcon(device.model || '', device.device_type)

  return (
    <div
      className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-xl p-4 flex flex-col gap-3 cursor-pointer hover:border-[var(--color-primary)] transition-colors"
      onClick={() => onClick?.(device.id)}
    >
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-[var(--color-surface-hover)] flex items-center justify-center">
            <Icon size={20} />
          </div>
          <div>
            <h3 className="font-medium text-sm">{device.name}</h3>
            <p className="text-xs text-[var(--color-text-secondary)]">{device.model || device.ip}</p>
          </div>
        </div>
        <span
          className={`w-2.5 h-2.5 rounded-full mt-1 ${
            device.is_online ? 'bg-[var(--color-success)]' : 'bg-[var(--color-text-secondary)]'
          }`}
          title={device.is_online ? '在线' : '离线'}
        />
      </div>

      <div className="flex items-center justify-between text-xs text-[var(--color-text-secondary)]">
        <span>{device.ip}</span>
        {onDelete && (
          <button
            className="p-1 rounded hover:bg-[var(--color-danger)] hover:text-white transition-colors"
            onClick={(e) => {
              e.stopPropagation()
              onDelete(device.id)
            }}
            title="删除设备"
          >
            <Trash2 size={14} />
          </button>
        )}
      </div>
    </div>
  )
}
