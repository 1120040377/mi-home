import { useState } from 'react'
import { X, Loader2, Cloud } from 'lucide-react'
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

export function CloudLoginDialog({ open, onClose, onLoginSuccess }: Props) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [region, setRegion] = useState('cn')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  if (!open) return null

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const result = await cloudApi.login({ username, password, region })
      if (result.success) {
        onLoginSuccess()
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
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-[var(--color-surface)] rounded-xl border border-[var(--color-border)] w-full max-w-md max-sm:max-w-none max-sm:h-full max-sm:rounded-none max-sm:border-none max-sm:flex max-sm:flex-col">
        <div className="flex items-center justify-between p-4 border-b border-[var(--color-border)]">
          <div className="flex items-center gap-2">
            <Cloud size={18} className="text-[var(--color-primary)]" />
            <h2 className="font-medium">云端登录</h2>
          </div>
          <button onClick={onClose} className="p-1 rounded hover:bg-[var(--color-surface-hover)]">
            <X size={18} />
          </button>
        </div>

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
            密码仅用于本次登录，不会被存储
          </p>
        </form>
      </div>
    </div>
  )
}
