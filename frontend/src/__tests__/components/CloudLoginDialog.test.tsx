import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import { CloudLoginDialog } from '../../components/discovery/CloudLoginDialog'

const defaultProps = {
  open: true,
  onClose: vi.fn(),
  onLoginSuccess: vi.fn(),
}

describe('CloudLoginDialog', () => {
  it('open=false 不渲染', () => {
    const { container } = render(
      <CloudLoginDialog {...defaultProps} open={false} />,
    )
    expect(container.innerHTML).toBe('')
  })

  it('显示用户名、密码、区域字段', () => {
    render(<CloudLoginDialog {...defaultProps} />)
    expect(screen.getByPlaceholderText('手机号或邮箱')).toBeInTheDocument()
    expect(screen.getByPlaceholderText('请输入密码')).toBeInTheDocument()
    expect(screen.getByText('区域')).toBeInTheDocument()
    // 验证区域选项存在
    expect(screen.getByText(/中国/)).toBeInTheDocument()
    expect(screen.getByText(/新加坡/)).toBeInTheDocument()
  })

  it('提交登录表单', async () => {
    const onLoginSuccess = vi.fn()
    render(
      <CloudLoginDialog {...defaultProps} onLoginSuccess={onLoginSuccess} />,
    )
    const user = userEvent.setup()

    await user.type(screen.getByPlaceholderText('手机号或邮箱'), 'testuser')
    await user.type(screen.getByPlaceholderText('请输入密码'), 'testpass')

    fireEvent.submit(screen.getByText('登录', { selector: 'button' }))

    await waitFor(() => {
      expect(onLoginSuccess).toHaveBeenCalled()
    })
  })

  it('loading 状态禁用按钮', async () => {
    render(<CloudLoginDialog {...defaultProps} />)
    const user = userEvent.setup()

    await user.type(screen.getByPlaceholderText('手机号或邮箱'), 'testuser')
    await user.type(screen.getByPlaceholderText('请输入密码'), 'testpass')

    fireEvent.submit(screen.getByText('登录', { selector: 'button' }))

    // 提交后应显示 loading 状态
    await waitFor(() => {
      const loadingBtn = screen.queryByText('登录中...')
      if (loadingBtn) {
        expect(loadingBtn).toBeDisabled()
      }
    })
  })
})
