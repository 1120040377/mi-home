import { render, screen, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import { AddDeviceDialog } from '../../components/devices/AddDeviceDialog'

const defaultProps = {
  open: true,
  onClose: vi.fn(),
  onSubmit: vi.fn(),
  loading: false,
}

describe('AddDeviceDialog', () => {
  it('open=false 时不渲染任何内容', () => {
    const { container } = render(
      <AddDeviceDialog {...defaultProps} open={false} />,
    )
    expect(container.innerHTML).toBe('')
  })

  it('open=true 时显示表单', () => {
    render(<AddDeviceDialog {...defaultProps} />)
    expect(screen.getByRole('heading', { name: '添加设备' })).toBeInTheDocument()
    expect(screen.getByPlaceholderText('192.168.1.100')).toBeInTheDocument()
    expect(screen.getByPlaceholderText('32位十六进制 token')).toBeInTheDocument()
  })

  it('提交时调用 onSubmit（IP 和 token）', async () => {
    const onSubmit = vi.fn()
    render(<AddDeviceDialog {...defaultProps} onSubmit={onSubmit} />)

    const user = userEvent.setup()
    await user.type(screen.getByPlaceholderText('192.168.1.100'), '10.0.0.1')
    await user.type(
      screen.getByPlaceholderText('32位十六进制 token'),
      'abcd1234abcd1234abcd1234abcd1234',
    )

    fireEvent.submit(screen.getByText('添加设备', { selector: 'button' }))

    expect(onSubmit).toHaveBeenCalledWith({
      ip: '10.0.0.1',
      token: 'abcd1234abcd1234abcd1234abcd1234',
      name: '',
      model: '',
    })
  })

  it('loading 状态下按钮禁用', () => {
    render(<AddDeviceDialog {...defaultProps} loading={true} />)
    const btn = screen.getByText('添加中...')
    expect(btn).toBeDisabled()
  })
})
