import { useState } from 'react'
import { Send } from 'lucide-react'
import { useDeviceStore } from '../stores/deviceStore'
import { deviceApi, type CommandResult } from '../api/devices'

export function DebugPage() {
  const devices = useDeviceStore((s) => s.devices)
  const [selectedDevice, setSelectedDevice] = useState('')
  const [method, setMethod] = useState<'get_status' | 'set_property' | 'call_action'>('get_status')
  const [siid, setSiid] = useState('2')
  const [piid, setPiid] = useState('1')
  const [value, setValue] = useState('')
  const [aiid, setAiid] = useState('1')
  const [result, setResult] = useState<CommandResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [logs, setLogs] = useState<{ time: string; req: string; res: string }[]>([])

  const deviceList = Array.from(devices.values())

  const handleSend = async () => {
    if (!selectedDevice) return
    setLoading(true)

    const time = new Date().toLocaleTimeString()
    let req = ''
    let res: CommandResult

    try {
      if (method === 'get_status') {
        req = `GET /api/devices/${selectedDevice}/status`
        res = await deviceApi.getStatus(selectedDevice)
      } else if (method === 'set_property') {
        const parsedValue = value === 'true' ? true : value === 'false' ? false : isNaN(Number(value)) ? value : Number(value)
        req = `POST set_property siid=${siid} piid=${piid} value=${value}`
        res = await deviceApi.setProperty(selectedDevice, {
          siid: Number(siid),
          piid: Number(piid),
          value: parsedValue,
        })
      } else {
        req = `POST call_action siid=${siid} aiid=${aiid}`
        res = await deviceApi.callAction(selectedDevice, {
          siid: Number(siid),
          aiid: Number(aiid),
        })
      }
      setResult(res)
      setLogs((prev) => [{ time, req, res: JSON.stringify(res, null, 2) }, ...prev.slice(0, 49)])
    } catch (e) {
      const errRes = { success: false, error: String(e) }
      setResult(errRes)
      setLogs((prev) => [{ time, req, res: JSON.stringify(errRes) }, ...prev.slice(0, 49)])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-xl font-bold">调试控制台</h1>

      <div className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-xl p-4 flex flex-col gap-3">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <label className="flex flex-col gap-1">
            <span className="text-xs text-[var(--color-text-secondary)]">设备</span>
            <select
              value={selectedDevice}
              onChange={(e) => setSelectedDevice(e.target.value)}
              className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm outline-none"
            >
              <option value="">选择设备</option>
              {deviceList.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name} ({d.ip})
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="text-xs text-[var(--color-text-secondary)]">操作</span>
            <select
              value={method}
              onChange={(e) => setMethod(e.target.value as typeof method)}
              className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm outline-none"
            >
              <option value="get_status">查询状态</option>
              <option value="set_property">设置属性</option>
              <option value="call_action">调用动作</option>
            </select>
          </label>
        </div>

        {method !== 'get_status' && (
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            <label className="flex flex-col gap-1">
              <span className="text-xs text-[var(--color-text-secondary)]">SIID</span>
              <input
                value={siid}
                onChange={(e) => setSiid(e.target.value)}
                className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm font-mono outline-none"
              />
            </label>
            {method === 'set_property' ? (
              <>
                <label className="flex flex-col gap-1">
                  <span className="text-xs text-[var(--color-text-secondary)]">PIID</span>
                  <input
                    value={piid}
                    onChange={(e) => setPiid(e.target.value)}
                    className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm font-mono outline-none"
                  />
                </label>
                <label className="flex flex-col gap-1">
                  <span className="text-xs text-[var(--color-text-secondary)]">Value</span>
                  <input
                    value={value}
                    onChange={(e) => setValue(e.target.value)}
                    placeholder="true / 80 / hello"
                    className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm font-mono outline-none"
                  />
                </label>
              </>
            ) : (
              <label className="flex flex-col gap-1">
                <span className="text-xs text-[var(--color-text-secondary)]">AIID</span>
                <input
                  value={aiid}
                  onChange={(e) => setAiid(e.target.value)}
                  className="bg-[var(--color-bg)] border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm font-mono outline-none"
                />
              </label>
            )}
          </div>
        )}

        <button
          onClick={handleSend}
          disabled={!selectedDevice || loading}
          className="flex items-center justify-center gap-2 bg-[var(--color-primary)] hover:bg-[var(--color-primary-hover)] text-white rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-50 transition-colors"
        >
          <Send size={14} />
          {loading ? '发送中...' : '发送'}
        </button>
      </div>

      {/* Result */}
      {result && (
        <div className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-xl p-4">
          <h3 className="text-sm font-medium mb-2">响应结果</h3>
          <pre className="text-xs font-mono overflow-auto max-h-60 bg-[var(--color-bg)] rounded-lg p-3">
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}

      {/* Logs */}
      {logs.length > 0 && (
        <div className="bg-[var(--color-surface)] border border-[var(--color-border)] rounded-xl p-4">
          <h3 className="text-sm font-medium mb-2">命令日志</h3>
          <div className="flex flex-col gap-2 max-h-80 overflow-auto">
            {logs.map((log, i) => (
              <div key={i} className="text-xs font-mono bg-[var(--color-bg)] rounded-lg p-2">
                <span className="text-[var(--color-text-secondary)]">[{log.time}]</span>{' '}
                <span className="text-[var(--color-primary)]">{log.req}</span>
                <pre className="mt-1 text-[var(--color-text-secondary)] whitespace-pre-wrap">{log.res}</pre>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
