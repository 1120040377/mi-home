import { create } from 'zustand'
import type { Device } from '../api/devices'

interface DeviceState {
  devices: Map<string, Device>
  setDevices: (list: Device[]) => void
  updateDevice: (id: string, partial: Partial<Device>) => void
  removeDevice: (id: string) => void
}

export const useDeviceStore = create<DeviceState>((set) => ({
  devices: new Map(),

  setDevices: (list) =>
    set({
      devices: new Map(list.map((d) => [d.id, d])),
    }),

  updateDevice: (id, partial) =>
    set((state) => {
      const devices = new Map(state.devices)
      const existing = devices.get(id)
      if (existing) {
        devices.set(id, { ...existing, ...partial })
      }
      return { devices }
    }),

  removeDevice: (id) =>
    set((state) => {
      const devices = new Map(state.devices)
      devices.delete(id)
      return { devices }
    }),
}))
