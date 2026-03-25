import { describe, it, expect, beforeEach } from 'vitest'
import { useDeviceStore } from '../../stores/deviceStore'
import type { Device } from '../../api/devices'

const makeDevice = (overrides: Partial<Device> = {}): Device => ({
  id: 'dev1',
  name: '灯',
  ip: '192.168.1.1',
  token: 'x'.repeat(32),
  model: 'test.model',
  device_type: 'light',
  is_online: true,
  last_seen: '2026-03-24T10:00:00Z',
  last_state_json: '{}',
  created_at: '2026-03-24T00:00:00Z',
  updated_at: '2026-03-24T00:00:00Z',
  ...overrides,
})

describe('deviceStore', () => {
  beforeEach(() => {
    useDeviceStore.setState({ devices: new Map() })
  })

  it('setDevices 设置设备列表', () => {
    const d1 = makeDevice({ id: 'a' })
    const d2 = makeDevice({ id: 'b', name: '插座' })

    useDeviceStore.getState().setDevices([d1, d2])

    const { devices } = useDeviceStore.getState()
    expect(devices.size).toBe(2)
    expect(devices.get('a')?.name).toBe('灯')
    expect(devices.get('b')?.name).toBe('插座')
  })

  it('updateDevice 更新指定设备', () => {
    const d = makeDevice({ id: 'u1', name: '旧名' })
    useDeviceStore.getState().setDevices([d])

    useDeviceStore.getState().updateDevice('u1', { name: '新名' })

    expect(useDeviceStore.getState().devices.get('u1')?.name).toBe('新名')
  })

  it('removeDevice 删除设备', () => {
    const d = makeDevice({ id: 'r1' })
    useDeviceStore.getState().setDevices([d])

    useDeviceStore.getState().removeDevice('r1')

    expect(useDeviceStore.getState().devices.size).toBe(0)
    expect(useDeviceStore.getState().devices.get('r1')).toBeUndefined()
  })
})
