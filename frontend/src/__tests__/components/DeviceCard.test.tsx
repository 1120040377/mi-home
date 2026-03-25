import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { DeviceCard } from '../../components/devices/DeviceCard'
import type { Device } from '../../api/devices'

const onlineDevice: Device = {
  id: 'test1',
  name: '测试灯',
  ip: '192.168.1.100',
  token: 'a'.repeat(32),
  model: 'yeelink.light.test',
  device_type: 'light',
  is_online: true,
  last_seen: '2026-03-24T10:00:00Z',
  last_state_json: '{}',
  created_at: '2026-03-24T00:00:00Z',
  updated_at: '2026-03-24T00:00:00Z',
}

const offlineDevice: Device = {
  id: 'test2',
  name: '测试插座',
  ip: '192.168.1.101',
  token: 'b'.repeat(32),
  model: 'cuco.plug.test',
  device_type: 'switch',
  is_online: false,
  last_seen: null,
  last_state_json: '{}',
  created_at: '2026-03-24T00:00:00Z',
  updated_at: '2026-03-24T00:00:00Z',
}

describe('DeviceCard', () => {
  it('显示设备名称和 IP', () => {
    render(<DeviceCard device={onlineDevice} />)
    expect(screen.getByText('测试灯')).toBeInTheDocument()
    expect(screen.getByText('192.168.1.100')).toBeInTheDocument()
  })

  it('在线设备显示在线状态点', () => {
    render(<DeviceCard device={onlineDevice} />)
    const dot = screen.getByTitle('在线')
    expect(dot).toBeInTheDocument()
  })

  it('离线设备显示离线状态点', () => {
    render(<DeviceCard device={offlineDevice} />)
    const dot = screen.getByTitle('离线')
    expect(dot).toBeInTheDocument()
  })

  it('点击删除按钮触发 onDelete 回调', () => {
    const onDelete = vi.fn()
    render(<DeviceCard device={onlineDevice} onDelete={onDelete} />)
    const deleteBtn = screen.getByTitle('删除设备')
    fireEvent.click(deleteBtn)
    expect(onDelete).toHaveBeenCalledWith('test1')
  })

  it('点击卡片触发 onClick 回调', () => {
    const onClick = vi.fn()
    render(<DeviceCard device={onlineDevice} onClick={onClick} />)
    fireEvent.click(screen.getByText('测试灯'))
    expect(onClick).toHaveBeenCalledWith('test1')
  })
})
