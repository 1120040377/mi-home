import { useState, useEffect } from 'react'
import { Loader2, LogOut, Download, CheckSquare, Square, Wifi, WifiOff, AlertTriangle, Filter } from 'lucide-react'
import { cloudApi, type CloudDevice } from '../../api/devices'

interface Props {
  onDone: () => void
}

export function CloudDeviceList({ onDone }: Props) {
  const [devices, setDevices] = useState<CloudDevice[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [selected, setSelected] = useState<Set<string>>(new Set())
  const [importing, setImporting] = useState(false)
  const [importResult, setImportResult] = useState<string | null>(null)
  const [loggingOut, setLoggingOut] = useState(false)

  useEffect(() => {
    fetchDevices()
  }, [])

  const fetchDevices = async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await cloudApi.getDevices()
      if (result.success && result.data) {
        const list = (result.data as { devices: CloudDevice[] }).devices || []
        setDevices(list)
      } else {
        setError(result.error || '获取设备列表失败')
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : '获取设备列表失败')
    } finally {
      setLoading(false)
    }
  }

  // Importable = has IP and has valid token
  const isImportable = (d: CloudDevice) =>
    Boolean(d.ip) && Boolean(d.token) && d.token !== '00000000000000000000000000000000'

  const importableDevices = devices.filter(isImportable)

  const toggleSelect = (did: string) => {
    setSelected((prev) => {
      const next = new Set(prev)
      if (next.has(did)) next.delete(did)
      else next.add(did)
      return next
    })
  }

  const selectAllImportable = () => {
    if (selected.size === importableDevices.length) {
      setSelected(new Set())
    } else {
      setSelected(new Set(importableDevices.map((d) => d.did)))
    }
  }

  const handleImport = async () => {
    if (selected.size === 0) return
    setImporting(true)
    setImportResult(null)
    try {
      const result = await cloudApi.importDevices(Array.from(selected))
      if (result.success) {
        const data = result.data as { imported: number; skipped?: { did: string; reason: string }[] }
        const skipped = data?.skipped?.length || 0
        setImportResult(
          skipped > 0
            ? `成功导入 ${data.imported} 台，跳过 ${skipped} 台（无IP/Token）`
            : `成功导入 ${data.imported} 台设备`
        )
        setSelected(new Set())
      } else {
        setImportResult(result.error || '导入失败')
      }
    } catch (e) {
      setImportResult(e instanceof Error ? e.message : '导入失败')
    } finally {
      setImporting(false)
    }
  }

  const handleLogout = async () => {
    setLoggingOut(true)
    try {
      await cloudApi.logout()
    } catch {
      // ignore
    } finally {
      setLoggingOut(false)
      onDone()
    }
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center py-12 gap-3">
        <Loader2 size={24} className="animate-spin text-[var(--color-primary)]" />
        <p className="text-sm text-[var(--color-text-secondary)]">正在获取云端设备列表...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex flex-col gap-3">
        <div className="bg-[var(--color-danger)]/10 border border-[var(--color-danger)] text-[var(--color-danger)] rounded-lg p-3 text-sm">
          {error}
        </div>
        <div className="flex gap-2">
          <button onClick={fetchDevices} className="text-sm text-[var(--color-primary)] hover:underline">
            重试
          </button>
          <button
            onClick={handleLogout}
            disabled={loggingOut}
            className="text-sm text-[var(--color-text-secondary)] hover:underline disabled:opacity-50"
          >
            关闭
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-3">
      {/* Header */}
      <div className="flex items-center justify-between">
        <p className="text-sm text-[var(--color-text-secondary)]">
          云端设备 ({devices.length}) · 可导入 {importableDevices.length}
        </p>
        <div className="flex gap-3">
          {importableDevices.length > 0 && (
            <button
              onClick={selectAllImportable}
              className="flex items-center gap-1 text-sm text-[var(--color-primary)] hover:underline"
            >
              <Filter size={14} />
              {selected.size === importableDevices.length ? '取消全选' : '全选可导入'}
            </button>
          )}
        </div>
      </div>

      {/* Device list */}
      {devices.length === 0 ? (
        <p className="text-[var(--color-text-secondary)] text-center py-8 text-sm">
          云端没有找到设备
        </p>
      ) : (
        <div className="flex flex-col gap-2 max-h-[60vh] overflow-y-auto">
          {devices.map((d) => {
            const canImport = isImportable(d)
            return (
              <div
                key={d.did}
                onClick={() => canImport && toggleSelect(d.did)}
                className={`bg-[var(--color-surface)] border border-[var(--color-border)] rounded-lg p-3 flex items-center gap-3 transition-colors ${
                  canImport
                    ? 'cursor-pointer hover:bg-[var(--color-surface-hover)]'
                    : 'opacity-60 cursor-not-allowed'
                }`}
              >
                <div className="flex-shrink-0">
                  {canImport ? (
                    selected.has(d.did) ? (
                      <CheckSquare size={18} className="text-[var(--color-primary)]" />
                    ) : (
                      <Square size={18} className="text-[var(--color-text-secondary)]" />
                    )
                  ) : (
                    <Square size={18} className="text-[var(--color-text-secondary)] opacity-30" />
                  )}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <p className="font-medium text-sm truncate">{d.name}</p>
                    {/* Status badges */}
                    {!d.ip && (
                      <span className="flex-shrink-0 text-[10px] bg-[var(--color-warning)]/20 text-[var(--color-warning)] px-1.5 py-0.5 rounded">
                        无IP
                      </span>
                    )}
                    {d.ip && d.token && d.token !== '00000000000000000000000000000000' && (
                      <span className="flex-shrink-0 text-[10px] bg-[var(--color-success)]/20 text-[var(--color-success)] px-1.5 py-0.5 rounded">
                        可控
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-[var(--color-text-secondary)] font-mono truncate">
                    {d.model}
                  </p>
                  <div className="flex items-center gap-3 mt-1">
                    {d.ip ? (
                      <span className="text-xs text-[var(--color-text-secondary)]">{d.ip}</span>
                    ) : (
                      <span className="flex items-center gap-1 text-xs text-[var(--color-warning)]">
                        <AlertTriangle size={10} />
                        蓝牙/网关子设备
                      </span>
                    )}
                    <span className="flex items-center gap-1 text-xs">
                      {d.is_online ? (
                        <>
                          <Wifi size={12} className="text-[var(--color-success)]" />
                          <span className="text-[var(--color-success)]">在线</span>
                        </>
                      ) : (
                        <>
                          <WifiOff size={12} className="text-[var(--color-text-secondary)]" />
                          <span className="text-[var(--color-text-secondary)]">离线</span>
                        </>
                      )}
                    </span>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* Import result */}
      {importResult && (
        <div className="bg-[var(--color-primary)]/10 border border-[var(--color-primary)] text-[var(--color-primary)] rounded-lg p-3 text-sm">
          {importResult}
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center gap-2 mt-1">
        <button
          onClick={handleImport}
          disabled={selected.size === 0 || importing}
          className="flex-1 flex items-center justify-center gap-2 bg-[var(--color-primary)] hover:bg-[var(--color-primary-hover)] text-white rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-50 transition-colors"
        >
          {importing ? (
            <Loader2 size={16} className="animate-spin" />
          ) : (
            <Download size={16} />
          )}
          {importing ? '导入中...' : `导入选中设备 (${selected.size})`}
        </button>
        <button
          onClick={onDone}
          className="flex items-center gap-2 border border-[var(--color-border)] hover:bg-[var(--color-surface-hover)] text-[var(--color-text-secondary)] rounded-lg px-3 py-2 text-sm transition-colors"
        >
          <LogOut size={16} />
          <span className="hidden sm:inline">关闭</span>
        </button>
      </div>
    </div>
  )
}
