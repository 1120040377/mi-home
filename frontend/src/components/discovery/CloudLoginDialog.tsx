import { useState, useEffect, useRef, useCallback } from 'react'
import { X, Loader2, Cloud, QrCode, KeyRound, Smartphone, RefreshCw } from 'lucide-react'
import { cloudApi } from '../../api/devices'

interface Props {
  open: boolean
  onClose: () => void
  onLoginSuccess: () => void
}

const REGIONS = [
  { value: 'cn', label: '中国' },
  { value: 'sg', label: '新加坡' },
  { value: 'us', label: '美国' },
  { value: 'de', label: '德国' },
  { value: 'ru', label: '俄罗斯' },
]

type Tab = 'qr' | 'password'

export function CloudLoginDialog({ open, onClose, onLoginSuccess }: Props) {
  const [tab, setTab] = useState<Tab>('qr')

  if (!open) return null

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-[var(--color-surface)] rounded-xl border border-[var(--color-border)] w-full max-w-md max-sm:max-w-none max-sm:h-full max-sm:rounded-none max-sm:border-none max-sm:flex max-sm:flex-col">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-[var(--color-border)]">
          <div className="flex items-center gap-2">
            <Cloud size={18} className="text-[var(--color-primary)]" />
            <h2 className="font-medium">云端登录</h2>
          </div>
          <button onClick={onClose} className="p-1 rounded hover:bg-[var(--color-surface-hover)]">
            <X size={18} />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-[var(--color-border)]">
          <button
            onClick={() => setTab('qr')}
            className={`flex-1 flex items-center justify-center gap-2 py-3 text-sm font-medium transition-colors ${
              tab === 'qr'
                ? 'text-[var(--color-primary)] border-b-2 border-[var(--color-primary)]'
                : 'text-[var(--color-text-secondary)] hover:text-[var(--color-text)]'
            }`}
          >
            <QrCode size={16} />
            扫码登录
          </button>
          <button
            onClick={() => setTab('password')}
            className={`flex-1 flex items-center justify-center gap-2 py-3 text-sm font-medium transition-colors ${
              tab === 'password'
                ? 'text-[var(--color-primary)] border-b-2 border-[var(--color-primary)]'
                : 'text-[var(--color-text-secondary)] hover:text-[var(--color-text)]'
            }`}
          >
            <KeyRound size={16} />
            密码登录
          </button>
        </div>

        {/* Content */}
        {tab === 'qr' ? (
          <QrLoginPanel onSuccess={onLoginSuccess} />
        ) : (
          <PasswordLoginPanel onSuccess={onLoginSuccess} />
        )}
      </div>
    </div>
  )
}

// ── QR Code Login Panel ─────────────────────────────────

const QR_TIMEOUT_SECONDS = 120

function QrLoginPanel({ onSuccess }: { onSuccess: () => void }) {
  const [status, setStatus] = useState<'loading' | 'ready' | 'polling' | 'expired' | 'success' | 'error'>('loading')
  const [qrUrl, setQrUrl] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [countdown, setCountdown] = useState(QR_TIMEOUT_SECONDS)
  const pollRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const countdownRef = useRef<ReturnType<typeof setInterval> | null>(null)
  const abortRef = useRef(false)
  const qrStartTimeRef = useRef<number>(0)

  const stopTimers = useCallback(() => {
    abortRef.current = true
    if (pollRef.current) clearTimeout(pollRef.current)
    if (countdownRef.current) clearInterval(countdownRef.current)
  }, [])

  const pollForScan = useCallback(async () => {
    if (abortRef.current) return
    setStatus('polling')
    try {
      const result = await cloudApi.qrPoll()
      if (abortRef.current) return

      const data = result.data as { status: string; error?: string } | undefined
      if (data?.status === 'success') {
        stopTimers()
        setStatus('success')
        setTimeout(onSuccess, 500)
        return
      }
      if (data?.status === 'error') {
        stopTimers()
        setError(data.error || '登录失败')
        setStatus('error')
        return
      }
      // Still waiting, poll again
      if (!abortRef.current) {
        pollRef.current = setTimeout(pollForScan, 1000)
      }
    } catch {
      if (!abortRef.current) {
        pollRef.current = setTimeout(pollForScan, 2000)
      }
    }
  }, [onSuccess, stopTimers])

  const startQr = useCallback(async () => {
    stopTimers()
    abortRef.current = false
    setStatus('loading')
    setError(null)
    setCountdown(QR_TIMEOUT_SECONDS)
    try {
      const result = await cloudApi.qrStart()
      if (!result.success || !result.data) {
        setError(result.error || '获取二维码失败')
        setStatus('error')
        return
      }
      const data = result.data as { qr_url: string; login_url: string; timeout: number }
      const timeout = data.timeout || QR_TIMEOUT_SECONDS
      setQrUrl(data.qr_url)
      setCountdown(timeout)
      qrStartTimeRef.current = Date.now()
      setStatus('ready')

      // Start countdown timer
      countdownRef.current = setInterval(() => {
        const elapsed = Math.floor((Date.now() - qrStartTimeRef.current) / 1000)
        const remaining = timeout - elapsed
        if (remaining <= 0) {
          stopTimers()
          abortRef.current = true
          setCountdown(0)
          setStatus('expired')
        } else {
          setCountdown(remaining)
        }
      }, 1000)

      pollForScan()
    } catch (e) {
      setError(e instanceof Error ? e.message : '网络错误')
      setStatus('error')
    }
  }, [pollForScan, stopTimers])

  useEffect(() => {
    startQr()
    return stopTimers
  }, [startQr, stopTimers])

  return (
    <div className="p-6 flex flex-col items-center gap-4">
      {status === 'loading' && (
        <>
          <Loader2 size={32} className="animate-spin text-[var(--color-primary)]" />
          <p className="text-sm text-[var(--color-text-secondary)]">正在生成二维码...</p>
        </>
      )}

      {(status === 'ready' || status === 'polling') && qrUrl && (
        <>
          <div className="relative">
            <div className="bg-white p-3 rounded-xl">
              <img src={qrUrl} alt="QR Code" className="w-48 h-48" />
            </div>
            {/* Countdown badge */}
            <div className={`absolute -top-2 -right-2 px-2 py-0.5 rounded-full text-xs font-medium ${
              countdown <= 30
                ? 'bg-[var(--color-warning)]/20 text-[var(--color-warning)]'
                : 'bg-[var(--color-primary)]/10 text-[var(--color-primary)]'
            }`}>
              {countdown}s
            </div>
          </div>
          <div className="flex items-center gap-2 text-sm text-[var(--color-text-secondary)]">
            <Smartphone size={16} />
            <span>打开<strong>米家 App</strong> → 我的 → 右上角扫码</span>
          </div>
          <div className="flex items-center gap-3">
            {status === 'polling' && (
              <div className="flex items-center gap-2 text-xs text-[var(--color-primary)]">
                <Loader2 size={14} className="animate-spin" />
                等待扫码确认...
              </div>
            )}
            <button
              onClick={startQr}
              className="flex items-center gap-1 text-xs text-[var(--color-text-secondary)] hover:text-[var(--color-primary)] transition-colors"
            >
              <RefreshCw size={12} />
              刷新二维码
            </button>
          </div>
        </>
      )}

      {status === 'expired' && (
        <div className="flex flex-col items-center gap-4 py-4">
          <div className="relative">
            <div className="bg-white p-3 rounded-xl opacity-30">
              {qrUrl && <img src={qrUrl} alt="QR Code" className="w-48 h-48" />}
            </div>
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="bg-black/70 text-white rounded-lg px-4 py-2 text-sm font-medium">
                二维码已过期
              </div>
            </div>
          </div>
          <button
            onClick={startQr}
            className="flex items-center gap-2 bg-[var(--color-primary)] hover:bg-[var(--color-primary-hover)] text-white rounded-lg px-4 py-2 text-sm font-medium transition-colors"
          >
            <RefreshCw size={16} />
            刷新二维码
          </button>
        </div>
      )}

      {status === 'success' && (
        <div className="flex flex-col items-center gap-2 py-4">
          <div className="w-12 h-12 rounded-full bg-[var(--color-success)]/20 flex items-center justify-center">
            <svg className="w-6 h-6 text-[var(--color-success)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <p className="text-sm font-medium text-[var(--color-success)]">登录成功</p>
        </div>
      )}

      {status === 'error' && (
        <div className="flex flex-col items-center gap-3 py-4">
          <div className="bg-[var(--color-danger)]/10 border border-[var(--color-danger)] text-[var(--color-danger)] rounded-lg p-3 text-sm w-full text-center">
            {error}
          </div>
          <button
            onClick={startQr}
            className="flex items-center gap-2 text-sm text-[var(--color-primary)] hover:underline"
          >
            <RefreshCw size={14} />
            重试
          </button>
        </div>
      )}

      <p className="text-xs text-[var(--color-text-secondary)] text-center">
        推荐使用扫码登录，无需输入密码，不触发验证码
      </p>
    </div>
  )
}

// ── Password Login Panel ────────────────────────────────

function PasswordLoginPanel({ onSuccess }: { onSuccess: () => void }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [region, setRegion] = useState('cn')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const result = await cloudApi.login({ username, password, region })
      if (result.success) {
        onSuccess()
      } else {
        setError(result.error || '登录失败')
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : '登录失败，请检查网络连接')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="p-4 flex flex-col gap-3 max-sm:flex-1">
      {error && (
        <div className="bg-[var(--color-danger)]/10 border border-[var(--color-danger)] text-[var(--color-danger)] rounded-lg p-3 text-sm">
          {error}
        </div>
      )}

      <label className="flex flex-col gap-1">
        <span className="text-sm text-[var(--color-text-secondary)]">账号 *</span>
        <input
          required
          type="text"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="手机号或邮箱"
          autoComplete="username"
          disabled={loading}
          className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm outline-none focus:border-[var(--color-primary)] disabled:opacity-50"
        />
      </label>

      <label className="flex flex-col gap-1">
        <span className="text-sm text-[var(--color-text-secondary)]">密码 *</span>
        <input
          required
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="请输入密码"
          autoComplete="current-password"
          disabled={loading}
          className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm outline-none focus:border-[var(--color-primary)] disabled:opacity-50"
        />
      </label>

      <label className="flex flex-col gap-1">
        <span className="text-sm text-[var(--color-text-secondary)]">区域</span>
        <select
          value={region}
          onChange={(e) => setRegion(e.target.value)}
          disabled={loading}
          className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm outline-none focus:border-[var(--color-primary)] disabled:opacity-50"
        >
          {REGIONS.map((r) => (
            <option key={r.value} value={r.value}>
              {r.label} ({r.value})
            </option>
          ))}
        </select>
      </label>

      <button
        type="submit"
        disabled={loading}
        className="mt-2 bg-[var(--color-primary)] hover:bg-[var(--color-primary-hover)] text-white rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-50 transition-colors flex items-center justify-center gap-2"
      >
        {loading && <Loader2 size={16} className="animate-spin" />}
        {loading ? '登录中...' : '登录'}
      </button>

      <p className="text-xs text-[var(--color-text-secondary)] text-center mt-1">
        可能触发验证码，推荐使用扫码登录
      </p>
    </form>
  )
}
