import { useState } from 'react'
import { Plus, RefreshCw } from 'lucide-react'
import { useDevices, useAddDevice, useDeleteDevice } from '../hooks/useDevices'
import { DeviceCard } from '../components/devices/DeviceCard'
import { AddDeviceDialog } from '../components/devices/AddDeviceDialog'
import { DeviceDetail } from '../components/devices/DeviceDetail'

export function DashboardPage() {
  const { data: devices, isLoading, refetch } = useDevices()
  const addDevice = useAddDevice()
  const deleteDevice = useDeleteDevice()
  const [showAdd, setShowAdd] = useState(false)
  const [selectedDeviceId, setSelectedDeviceId] = useState<string | null>(null)

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-bold">设备列表</h1>
        <div className="flex gap-2">
          <button
            onClick={() => refetch()}
            className="p-2 rounded-lg border border-[var(--color-border)] hover:bg-[var(--color-surface-hover)] transition-colors"
            title="刷新"
          >
            <RefreshCw size={16} />
          </button>
          <button
            onClick={() => setShowAdd(true)}
            className="flex items-center gap-2 bg-[var(--color-primary)] hover:bg-[var(--color-primary-hover)] text-white rounded-lg px-3 py-2 text-sm font-medium transition-colors"
          >
            <Plus size={16} />
            添加设备
          </button>
        </div>
      </div>

      {isLoading ? (
        <p className="text-[var(--color-text-secondary)] text-center py-12">加载中...</p>
      ) : !devices?.length ? (
        <div className="text-center py-16">
          <p className="text-[var(--color-text-secondary)] mb-4">暂无设备</p>
          <button
            onClick={() => setShowAdd(true)}
            className="text-[var(--color-primary)] hover:underline text-sm"
          >
            添加第一个设备
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {devices.map((device) => (
            <DeviceCard
              key={device.id}
              device={device}
              onClick={(id) => setSelectedDeviceId(id)}
              onDelete={(id) => {
                if (confirm('确定删除该设备？')) {
                  deleteDevice.mutate(id)
                }
              }}
            />
          ))}
        </div>
      )}

      <AddDeviceDialog
        open={showAdd}
        onClose={() => setShowAdd(false)}
        loading={addDevice.isPending}
        onSubmit={(data) => {
          addDevice.mutate(data, {
            onSuccess: () => setShowAdd(false),
          })
        }}
      />

      {selectedDeviceId && (
        <DeviceDetail
          deviceId={selectedDeviceId}
          onClose={() => setSelectedDeviceId(null)}
        />
      )}
    </div>
  )
}
