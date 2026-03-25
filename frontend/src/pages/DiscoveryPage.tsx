import { useState, useEffect, useCallback } from 'react'
import { Search, Loader2, Radio, AlertTriangle, PlusCircle, Cloud, LogOut, LogIn } from 'lucide-react'
import { discoveryApi, cloudApi } from '../api/devices'
import { useAddDevice } from '../hooks/useDevices'
import { AddDeviceDialog } from '../components/devices/AddDeviceDialog'
import { CloudLoginDialog } from '../components/discovery/CloudLoginDialog'
import { CloudDeviceList } from '../components/discovery/CloudDeviceList'

interface DiscoveredDevice {
  ip: string
  device_id: string
  token: string | null
}

export function DiscoveryPage() {
  const [scanning, setScanning] = useState(false)
  const [devices, setDevices] = useState<DiscoveredDevice[]>([])
  const [error, setError] = useState<string | null>(null)
  const addDevice = useAddDevice()
  const [showManualAdd, setShowManualAdd] = useState(false)
  const [showCloudLogin, setShowCloudLogin] = useState(false)
  const [showCloudDevices, setShowCloudDevices] = useState(false)
  const [cloudLoggedIn, setCloudLoggedIn] = useState(false)
  const [loggingOut, setLoggingOut] = useState(false)

  // Check cloud login status on mount and after login/logout
  const checkCloudStatus = useCallback(async () => {
    try {
      const result = await cloudApi.getStatus()
      if (result.success && result.data) {
        setCloudLoggedIn((result.data as { logged_in: boolean }).logged_in)
      }
    } catch {
      // ignore
    }
  }, [])

  useEffect(() => {
    checkCloudStatus()
  }, [checkCloudStatus])

  const handleScan = async () => {
    setScanning(true)
    setError(null)
    try {
      const result = await discoveryApi.scanLan()
      if (result.success && result.data) {
        setDevices((result.data as { devices: DiscoveredDevice[] }).devices || [])
      } else {
        setError(result.error || '扫描失败')
      }
    } catch (e) {
      setError(String(e))
    } finally {
      setScanning(false)
    }
  }

  const handleCloudLoginSuccess = () => {
    setShowCloudLogin(false)
    setCloudLoggedIn(true)
    setShowCloudDevices(true)
  }

  const handleCloudLogout = async () => {
    setLoggingOut(true)
    try {
      await cloudApi.logout()
      setCloudLoggedIn(false)
      setShowCloudDevices(false)
    } catch {
      // ignore
    } finally {
      setLoggingOut(false)
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-bold">设备发现</h1>
        <div className="flex gap-2">
          <button
            onClick={() => setShowManualAdd(true)}
            className="flex items-center gap-2 border border-[var(--color-border)] hover:bg-[var(--color-surface-hover)] text-[var(--color-text)] rounded-lg px-3 py-2 text-sm font-medium transition-colors"
          >
            <PlusCircle size={16} />
            <span className="hidden sm:inline">手动添加</span>
          </button>

          {/* Cloud buttons */}
          {!showCloudDevices && (
            <button
              onClick={() => setShowCloudDevices(true)}
              className="flex items-center gap-2 border border-[var(--color-border)] hover:bg-[var(--color-surface-hover)] text-[var(--color-text)] rounded-lg px-3 py-2 text-sm font-medium transition-colors"
            >
              <Cloud size={16} />
              <span className="hidden sm:inline">云端设备</span>
            </button>
          )}

          {cloudLoggedIn ? (
            <button
              onClick={handleCloudLogout}
              disabled={loggingOut}
              className="flex items-center gap-2 border border-[var(--color-danger)]/30 hover:bg-[var(--color-danger)]/10 text-[var(--color-danger)] rounded-lg px-3 py-2 text-sm font-medium transition-colors disabled:opacity-50"
            >
              <LogOut size={16} />
              <span className="hidden sm:inline">{loggingOut ? '退出中...' : '退出登录'}</span>
            </button>
          ) : (
            <button
              onClick={() => setShowCloudLogin(true)}
              className="flex items-center gap-2 border border-[var(--color-border)] hover:bg-[var(--color-surface-hover)] text-[var(--color-text)] rounded-lg px-3 py-2 text-sm font-medium transition-colors"
            >
              <LogIn size={16} />
              <span className="hidden sm:inline">云端登录</span>
            </button>
          )}

          <button
            onClick={handleScan}
            disabled={scanning}
            className="flex items-center gap-2 bg-[var(--color-primary)] hover:bg-[var(--color-primary-hover)] text-white rounded-lg px-3 py-2 text-sm font-medium disabled:opacity-50 transition-colors"
          >
            {scanning ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
            {scanning ? '扫描中...' : '扫描局域网'}
          </button>
        </div>
      </div>

      {/* Cloud login status indicator */}
      {cloudLoggedIn && (
        <div className="flex items-center gap-2 mb-4 text-xs text-[var(--color-success)]">
          <span className="w-2 h-2 rounded-full bg-[var(--color-success)]" />
          小米云端已登录
        </div>
      )}

      {error && (
        <div className="bg-[var(--color-danger)]/10 border border-[var(--color-danger)] text-[var(--color-danger)] rounded-lg p-3 text-sm mb-4">
          {error}
        </div>
      )}

      {/* Cloud device list section */}
      {showCloudDevices && (
        <div className="mb-6">
          <CloudDeviceList onDone={() => setShowCloudDevices(false)} />
        </div>
      )}

      {/* LAN section header (show when cloud is also visible) */}
      {showCloudDevices && (
        <div className="border-t border-[var(--color-border)] pt-4 mb-4">
          <h2 className="text-sm font-medium text-[var(--color-text-secondary)]">局域网设备</h2>
        </div>
      )}

      {/* Scanning animation indicator */}
      {scanning && (
        <div className="flex flex-col items-center py-16 gap-4">
          <div className="relative flex items-center justify-center">
            <Radio size={32} className="text-[var(--color-primary)]" />
            <span className="absolute w-16 h-16 rounded-full border-2 border-[var(--color-primary)] opacity-60 animate-ping" />
            <span className="absolute w-24 h-24 rounded-full border border-[var(--color-primary)] opacity-30 animate-ping [animation-delay:0.5s]" />
            <span className="absolute w-32 h-32 rounded-full border border-[var(--color-primary)] opacity-15 animate-ping [animation-delay:1s]" />
          </div>
          <p className="text-sm text-[var(--color-text-secondary)]">正在扫描局域网中的米家设备...</p>
        </div>
      )}

      {/* Device list */}
      {!scanning && devices.length > 0 && (
        <div className="flex flex-col gap-2">
          <p className="text-sm text-[var(--color-text-secondary)] mb-2">
            发现 {devices.length} 台设备
          </p>
          {devices.map((d) => (
            <div
              key={d.device_id}
              className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-lg p-4 flex items-center justify-between"
            >
              <div className="min-w-0 flex-1">
                <p className="font-medium text-sm">{d.ip}</p>
                <p className="text-xs text-[var(--color-text-secondary)] truncate">
                  ID: {d.device_id}
                </p>
                {d.token ? (
                  <p className="text-xs text-[var(--color-success)] mt-1">Token 可用</p>
                ) : (
                  <div className="flex items-center gap-1 mt-1">
                    <AlertTriangle size={12} className="text-[var(--color-warning)] flex-shrink-0" />
                    <p className="text-xs text-[var(--color-warning)]">
                      需通过云端获取 Token
                    </p>
                  </div>
                )}
              </div>
              {d.token ? (
                <button
                  onClick={() => addDevice.mutate({ ip: d.ip, token: d.token! })}
                  disabled={addDevice.isPending}
                  className="ml-3 flex-shrink-0 text-sm text-[var(--color-primary)] hover:underline disabled:opacity-50"
                >
                  添加
                </button>
              ) : (
                <button
                  onClick={() => setShowManualAdd(true)}
                  className="ml-3 flex-shrink-0 text-sm text-[var(--color-text-secondary)] hover:text-[var(--color-text)] hover:underline"
                >
                  手动输入
                </button>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Empty state */}
      {!scanning && devices.length === 0 && !showCloudDevices && (
        <p className="text-[var(--color-text-secondary)] text-center py-12">
          点击"扫描局域网"发现附近的米家设备，"云端登录"从小米云端导入，或"手动添加"直接输入 IP 与 Token
        </p>
      )}

      {/* Manual add dialog */}
      <AddDeviceDialog
        open={showManualAdd}
        onClose={() => setShowManualAdd(false)}
        loading={addDevice.isPending}
        onSubmit={(data) => {
          addDevice.mutate(data, {
            onSuccess: () => setShowManualAdd(false),
          })
        }}
      />

      {/* Cloud login dialog */}
      <CloudLoginDialog
        open={showCloudLogin}
        onClose={() => setShowCloudLogin(false)}
        onLoginSuccess={handleCloudLoginSuccess}
      />
    </div>
  )
}
