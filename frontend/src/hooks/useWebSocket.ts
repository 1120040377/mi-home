import { useEffect } from 'react'
import { deviceWs } from '../api/ws'
import { useDeviceStore } from '../stores/deviceStore'

/**
 * Global WebSocket hook - connects on mount, disconnects on unmount.
 * Handles state_update / online / offline events from the backend.
 */
export function useWebSocket() {
  const updateDevice = useDeviceStore((s) => s.updateDevice)

  useEffect(() => {
    deviceWs.connect()

    const unsubscribe = deviceWs.onMessage((msg) => {
      const { type, device_id, data } = msg

      if (!device_id) return

      switch (type) {
        case 'state_update':
          if (data) {
            updateDevice(device_id, {
              last_state_json: JSON.stringify(data),
            })
          }
          break

        case 'online':
          updateDevice(device_id, { is_online: true })
          break

        case 'offline':
          updateDevice(device_id, { is_online: false })
          break
      }
    })

    return () => {
      unsubscribe()
      deviceWs.disconnect()
    }
  }, [updateDevice])
}
