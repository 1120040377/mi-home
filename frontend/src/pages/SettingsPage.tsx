import { useState, useEffect } from 'react'
import { RefreshCw, CheckCircle, XCircle, Info } from 'lucide-react'
import { apiFetch } from '../api/client'
import { useDeviceStore } from '../stores/deviceStore'

interface HealthInfo {
  status: string
  version?: string
}

export function SettingsPage() {
  const devices = useDeviceStore((s) => s.devices)
  const [health, setHealth] = useState<HealthInfo | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchHealth = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await apiFetch<HealthInfo>('/health')
      setHealth(data)
    } catch (e) {
      setError(String(e))
      setHealth(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchHealth()
  }, [])

  const isConnected = health !== null && !error

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-xl font-bold">设置</h1>

      {/* Backend connection status */}
      <div className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-xl p-4">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-medium">后端状态</h2>
          <button
            onClick={fetchHealth}
            disabled={loading}
            className="p-2 rounded-lg border border-[var(--color-border)] hover:bg-[var(--color-surface-hover)] transition-colors disabled:opacity-50"
            title="刷新"
          >
            <RefreshCw size={14} className={loading ? 'animate-spin' : ''} />
          </button>
        </div>

        <div className="flex flex-col gap-3">
          {/* Connection status */}
          <div className="flex items-center gap-3">
            {isConnected ? (
              <CheckCircle size={18} className="text-[var(--color-success)] flex-shrink-0" />
            ) : (
              <XCircle size={18} className="text-[var(--color-danger)] flex-shrink-0" />
            )}
            <div>
              <p className="text-sm font-medium">
                {isConnected ? '已连接' : '连接失败'}
              </p>
              {error && (
                <p className="text-xs text-[var(--color-danger)] mt-0.5">{error}</p>
              )}
            </div>
          </div>

          {/* Version */}
          {health?.version && (
            <div className="flex items-center justify-between text-sm">
              <span className="text-[var(--color-text-secondary)]">后端版本</span>
              <span className="font-mono text-xs bg-[var(--color-bg)] px-2 py-1 rounded">
                {health.version}
              </span>
            </div>
          )}

          {/* Device count */}
          <div className="flex items-center justify-between text-sm">
            <span className="text-[var(--color-text-secondary)]">已注册设备</span>
            <span className="font-medium">{devices.size} 台</span>
          </div>
        </div>
      </div>

      {/* About section */}
      <div className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-xl p-4">
        <div className="flex items-center gap-2 mb-3">
          <Info size={16} className="text-[var(--color-primary)]" />
          <h2 className="text-sm font-medium">关于</h2>
        </div>
        <div className="text-sm text-[var(--color-text-secondary)] flex flex-col gap-2">
          <p>
            Mi-Home 是一个开源的米家设备局域网控制面板。通过 miio / MIoT 协议直接与局域网内的米家智能设备通信，无需依赖小米云端服务。
          </p>
          <p>
            支持设备发现、状态查询、属性控制和动作调用。适用于希望在本地网络中自主管理智能家居设备的用户。
          </p>
        </div>
      </div>
    </div>
  )
}
