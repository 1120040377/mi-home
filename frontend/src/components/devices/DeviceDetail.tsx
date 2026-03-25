import { useState, useEffect, useCallback } from 'react'
import { X, ChevronDown, ChevronRight, Send, Loader2, Wifi, WifiOff } from 'lucide-react'
import { useDeviceStore } from '../../stores/deviceStore'
import { useToastStore } from '../../stores/toastStore'
import { useDeviceSpec, useSetProperty, useCallAction } from '../../hooks/useDevices'
import { useDeviceStatus } from '../../hooks/useDeviceControl'
import { PropertyControl } from '../controls/PropertyControl'
import { ActionButton } from '../controls/ActionButton'
import type { MiotService } from '../../api/devices'

interface Props {
  deviceId: string
  onClose: () => void
}

export function DeviceDetail({ deviceId, onClose }: Props) {
  const device = useDeviceStore((s) => s.devices.get(deviceId))
  const { data: spec, isLoading: specLoading, isError: specError } = useDeviceSpec(device?.model)
  const setProperty = useSetProperty(deviceId)
  const callAction = useCallAction(deviceId)
  const { data: statusData, isLoading: statusLoading } = useDeviceStatus(deviceId)
  const addToast = useToastStore((s) => s.addToast)

  // Local property values state (siid-piid -> value)
  // Merged from remote status + local overrides
  const [localOverrides, setLocalOverrides] = useState<Record<string, unknown>>({})

  // Manual control state
  const [manualOpen, setManualOpen] = useState(false)
  const [manualSiid, setManualSiid] = useState('2')
  const [manualPiid, setManualPiid] = useState('1')
  const [manualValue, setManualValue] = useState('')
  const [manualResult, setManualResult] = useState<string | null>(null)

  // Collapsed services state — siid=1 (device-information) collapsed by default
  const [collapsedServices, setCollapsedServices] = useState<Set<number>>(new Set([1]))

  // When spec loads, ensure siid=1 is collapsed
  useEffect(() => {
    if (spec) {
      setCollapsedServices((prev) => {
        if (prev.has(1)) return prev
        const next = new Set(prev)
        next.add(1)
        return next
      })
    }
  }, [spec])

  if (!device) return null

  const toggleService = (siid: number) => {
    setCollapsedServices((prev) => {
      const next = new Set(prev)
      if (next.has(siid)) next.delete(siid)
      else next.add(siid)
      return next
    })
  }

  const getPropKey = (siid: number, piid: number) => `${siid}-${piid}`

  // Get the effective value for a property: local override > remote status > undefined
  const getPropValue = (siid: number, piid: number): unknown => {
    const key = getPropKey(siid, piid)
    if (key in localOverrides) return localOverrides[key]
    if (key in statusData) return statusData[key]
    return undefined
  }

  const handlePropertyChange = useCallback(
    (siid: number, piid: number, value: unknown) => {
      const key = getPropKey(siid, piid)
      // Optimistically update local state
      setLocalOverrides((prev) => ({ ...prev, [key]: value }))

      setProperty.mutate(
        {
          siid,
          piid,
          value: value as number | string | boolean,
        },
        {
          onSuccess: (result) => {
            if (result.success) {
              addToast(`${key} 设置成功`, 'success')
            } else {
              addToast(`设置失败: ${result.error ?? '未知错误'}`, 'error')
              // Revert local override on failure
              setLocalOverrides((prev) => {
                const next = { ...prev }
                delete next[key]
                return next
              })
            }
          },
          onError: (err) => {
            addToast(`请求失败: ${err.message}`, 'error')
            // Revert local override on error
            setLocalOverrides((prev) => {
              const next = { ...prev }
              delete next[key]
              return next
            })
          },
        },
      )
    },
    [setProperty, addToast],
  )

  const handleAction = (siid: number, aiid: number) => {
    callAction.mutate(
      { siid, aiid },
      {
        onSuccess: (result) => {
          if (result.success) {
            addToast('操作执行成功', 'success')
          } else {
            addToast(`操作失败: ${result.error ?? '未知错误'}`, 'error')
          }
        },
        onError: (err) => {
          addToast(`请求失败: ${err.message}`, 'error')
        },
      },
    )
  }

  const handleManualSend = async () => {
    const parsedValue =
      manualValue === 'true'
        ? true
        : manualValue === 'false'
          ? false
          : isNaN(Number(manualValue))
            ? manualValue
            : Number(manualValue)

    try {
      const res = await setProperty.mutateAsync({
        siid: Number(manualSiid),
        piid: Number(manualPiid),
        value: parsedValue,
      })
      setManualResult(JSON.stringify(res, null, 2))
      if (res.success) {
        addToast('手动命令发送成功', 'success')
      }
    } catch (e) {
      setManualResult(String(e))
      addToast(`手动命令失败: ${e instanceof Error ? e.message : String(e)}`, 'error')
    }
  }

  const renderService = (service: MiotService) => {
    const isCollapsed = collapsedServices.has(service.iid)
    const isDeviceInfo = service.iid === 1

    return (
      <div
        key={service.iid}
        className="border border-[var(--color-border)] rounded-lg overflow-hidden"
      >
        <button
          type="button"
          onClick={() => toggleService(service.iid)}
          className="w-full flex items-center gap-2 p-3 text-sm font-medium hover:bg-[var(--color-surface-hover)] transition-colors text-left min-h-[44px]"
        >
          {isCollapsed ? <ChevronRight size={16} /> : <ChevronDown size={16} />}
          <span className="flex-1 min-w-0 truncate">
            {service.description}
            {service.description_en && service.description !== service.description_en && (
              <span className="text-[var(--color-text-secondary)] font-normal text-xs ml-1.5">
                {service.description_en}
              </span>
            )}
          </span>
          <span className="text-xs text-[var(--color-text-secondary)] font-normal shrink-0">
            SID: {service.iid}
          </span>
        </button>

        {!isCollapsed && (
          <div className="p-3 pt-0 flex flex-col gap-4 border-t border-[var(--color-border)]">
            {/* Properties */}
            {service.properties.length > 0 && (
              <div className="flex flex-col gap-3 pt-3">
                {service.properties.map((prop) => (
                  <PropertyControl
                    key={prop.iid}
                    property={prop}
                    value={getPropValue(service.iid, prop.iid)}
                    onChange={(v) => handlePropertyChange(service.iid, prop.iid, v)}
                    disabled={!device.is_online}
                  />
                ))}
              </div>
            )}

            {/* Actions */}
            {service.actions.length > 0 && (
              <div className="flex flex-wrap gap-2 pt-2">
                {service.actions.map((action) => (
                  <ActionButton
                    key={action.iid}
                    label={action.description}
                    onClick={() => handleAction(service.iid, action.iid)}
                    loading={callAction.isPending}
                    disabled={!device.is_online}
                  />
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="fixed inset-0 bg-black/50 z-50 flex justify-end" onClick={onClose}>
      <div
        className="bg-[var(--color-bg)] w-full max-w-md h-full overflow-y-auto flex flex-col animate-slide-in"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-[var(--color-border)] sticky top-0 bg-[var(--color-bg)] z-10">
          <div className="flex items-center gap-3 min-w-0">
            <div className="flex items-center gap-2">
              {device.is_online ? (
                <Wifi size={16} className="text-[var(--color-success)] shrink-0" />
              ) : (
                <WifiOff size={16} className="text-[var(--color-text-secondary)] shrink-0" />
              )}
              <div className="min-w-0">
                <h2 className="font-medium text-sm truncate">{device.name}</h2>
                <p className="text-xs text-[var(--color-text-secondary)] truncate">
                  {device.model || device.ip}
                </p>
              </div>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg hover:bg-[var(--color-surface-hover)] transition-colors shrink-0 min-w-[44px] min-h-[44px] flex items-center justify-center"
          >
            <X size={18} />
          </button>
        </div>

        {/* Device info */}
        <div className="p-4 border-b border-[var(--color-border)]">
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div>
              <span className="text-[var(--color-text-secondary)]">IP</span>
              <p className="font-mono">{device.ip}</p>
            </div>
            <div>
              <span className="text-[var(--color-text-secondary)]">型号</span>
              <p className="font-mono truncate">{device.model || '--'}</p>
            </div>
            <div>
              <span className="text-[var(--color-text-secondary)]">状态</span>
              <p className={device.is_online ? 'text-[var(--color-success)]' : 'text-[var(--color-text-secondary)]'}>
                {device.is_online ? '在线' : '离线'}
              </p>
            </div>
            <div>
              <span className="text-[var(--color-text-secondary)]">类型</span>
              <p>{device.device_type || '--'}</p>
            </div>
          </div>
        </div>

        {/* Spec-based controls */}
        <div className="flex-1 p-4 flex flex-col gap-3">
          {(specLoading || statusLoading) && (
            <div className="flex items-center justify-center py-8 text-[var(--color-text-secondary)]">
              <Loader2 size={20} className="animate-spin mr-2" />
              {specLoading ? '加载设备规格...' : '获取设备状态...'}
            </div>
          )}

          {specError && (
            <div className="text-center py-6">
              <p className="text-sm text-[var(--color-text-secondary)] mb-2">
                无法获取设备规格（MIoT Spec）
              </p>
              <p className="text-xs text-[var(--color-text-secondary)]">
                请使用下方手动控制区域操作设备
              </p>
            </div>
          )}

          {spec && !specLoading && !statusLoading && spec.services.map(renderService)}
        </div>

        {/* Manual control area */}
        <div className="border-t border-[var(--color-border)]">
          <button
            type="button"
            onClick={() => setManualOpen(!manualOpen)}
            className="w-full flex items-center gap-2 p-4 text-sm font-medium hover:bg-[var(--color-surface-hover)] transition-colors min-h-[44px]"
          >
            {manualOpen ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
            手动控制
          </button>

          {manualOpen && (
            <div className="px-4 pb-4 flex flex-col gap-3">
              <div className="grid grid-cols-3 gap-2">
                <label className="flex flex-col gap-1">
                  <span className="text-xs text-[var(--color-text-secondary)]">SIID</span>
                  <input
                    value={manualSiid}
                    onChange={(e) => setManualSiid(e.target.value)}
                    className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-lg px-3 py-2.5 text-sm font-mono outline-none focus:border-[var(--color-primary)] min-h-[44px]"
                  />
                </label>
                <label className="flex flex-col gap-1">
                  <span className="text-xs text-[var(--color-text-secondary)]">PIID</span>
                  <input
                    value={manualPiid}
                    onChange={(e) => setManualPiid(e.target.value)}
                    className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-lg px-3 py-2.5 text-sm font-mono outline-none focus:border-[var(--color-primary)] min-h-[44px]"
                  />
                </label>
                <label className="flex flex-col gap-1">
                  <span className="text-xs text-[var(--color-text-secondary)]">Value</span>
                  <input
                    value={manualValue}
                    onChange={(e) => setManualValue(e.target.value)}
                    placeholder="true / 80"
                    className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-lg px-3 py-2.5 text-sm font-mono outline-none focus:border-[var(--color-primary)] min-h-[44px]"
                  />
                </label>
              </div>
              <button
                onClick={handleManualSend}
                disabled={!device.is_online || setProperty.isPending}
                className="flex items-center justify-center gap-2 bg-[var(--color-primary)] hover:bg-[var(--color-primary-hover)] text-white rounded-lg px-4 py-2.5 text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed transition-colors min-h-[44px]"
              >
                {setProperty.isPending ? (
                  <Loader2 size={14} className="animate-spin" />
                ) : (
                  <Send size={14} />
                )}
                发送
              </button>

              {manualResult && (
                <pre className="text-xs font-mono overflow-auto max-h-40 bg-[var(--color-surface)] rounded-lg p-3">
                  {manualResult}
                </pre>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
