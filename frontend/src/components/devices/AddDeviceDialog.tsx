import { useState } from 'react'
import { X } from 'lucide-react'

interface Props {
  open: boolean
  onClose: () => void
  onSubmit: (data: { ip: string; token: string; name: string; model: string }) => void
  loading?: boolean
}

export function AddDeviceDialog({ open, onClose, onSubmit, loading }: Props) {
  const [ip, setIp] = useState('')
  const [token, setToken] = useState('')
  const [name, setName] = useState('')
  const [model, setModel] = useState('')

  if (!open) return null

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit({ ip, token, name, model })
  }

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-[var(--color-surface)] rounded-xl border border-[var(--color-border)] w-full max-w-md">
        <div className="flex items-center justify-between p-4 border-b border-[var(--color-border)]">
          <h2 className="font-medium">添加设备</h2>
          <button onClick={onClose} className="p-1 rounded hover:bg-[var(--color-surface-hover)]">
            <X size={18} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-4 flex flex-col gap-3">
          <label className="flex flex-col gap-1">
            <span className="text-sm text-[var(--color-text-secondary)]">IP 地址 *</span>
            <input
              required
              value={ip}
              onChange={(e) => setIp(e.target.value)}
              placeholder="192.168.1.100"
              className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm outline-none focus:border-[var(--color-primary)]"
            />
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-sm text-[var(--color-text-secondary)]">Token *</span>
            <input
              required
              value={token}
              onChange={(e) => setToken(e.target.value)}
              placeholder="32位十六进制 token"
              className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm font-mono outline-none focus:border-[var(--color-primary)]"
            />
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-sm text-[var(--color-text-secondary)]">名称</span>
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="客厅灯"
              className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm outline-none focus:border-[var(--color-primary)]"
            />
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-sm text-[var(--color-text-secondary)]">型号</span>
            <input
              value={model}
              onChange={(e) => setModel(e.target.value)}
              placeholder="yeelink.light.strip2"
              className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm font-mono outline-none focus:border-[var(--color-primary)]"
            />
          </label>

          <button
            type="submit"
            disabled={loading}
            className="mt-2 bg-[var(--color-primary)] hover:bg-[var(--color-primary-hover)] text-white rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-50 transition-colors"
          >
            {loading ? '添加中...' : '添加设备'}
          </button>
        </form>
      </div>
    </div>
  )
}
