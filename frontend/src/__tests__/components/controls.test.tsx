import { render, screen, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import { BooleanToggle } from '../../components/controls/BooleanToggle'
import { RangeSlider } from '../../components/controls/RangeSlider'
import { EnumSelect } from '../../components/controls/EnumSelect'
import { ActionButton } from '../../components/controls/ActionButton'

// ==================== BooleanToggle ====================

describe('BooleanToggle', () => {
  it('显示当前状态', () => {
    render(<BooleanToggle value={true} onChange={() => {}} label="开关" />)
    const toggle = screen.getByRole('switch')
    expect(toggle).toHaveAttribute('aria-checked', 'true')
    expect(screen.getByText('开关')).toBeInTheDocument()
  })

  it('点击切换状态并调用 onChange', () => {
    const onChange = vi.fn()
    render(<BooleanToggle value={false} onChange={onChange} />)
    fireEvent.click(screen.getByRole('switch'))
    expect(onChange).toHaveBeenCalledWith(true)
  })

  it('disabled 状态不可点击', () => {
    const onChange = vi.fn()
    render(<BooleanToggle value={false} onChange={onChange} disabled />)
    const toggle = screen.getByRole('switch')
    expect(toggle).toBeDisabled()
    fireEvent.click(toggle)
    expect(onChange).not.toHaveBeenCalled()
  })
})

// ==================== RangeSlider ====================

describe('RangeSlider', () => {
  it('显示当前值和范围', () => {
    render(
      <RangeSlider
        value={50}
        onChange={() => {}}
        min={1}
        max={100}
        step={1}
        label="亮度"
      />,
    )
    expect(screen.getByText('亮度')).toBeInTheDocument()
    const slider = screen.getByRole('slider')
    expect(slider).toHaveAttribute('min', '1')
    expect(slider).toHaveAttribute('max', '100')
    expect(slider).toHaveValue('50')
    // min and max labels are displayed
    expect(screen.getByText('1')).toBeInTheDocument()
    expect(screen.getByText('100')).toBeInTheDocument()
  })

  it('受控组件正确响应 value 变化', () => {
    const onChange = vi.fn()
    const { rerender } = render(
      <RangeSlider value={50} onChange={onChange} min={1} max={100} step={1} />,
    )
    expect(screen.getByRole('slider')).toHaveValue('50')
    // Rerender with new value to verify the component is controlled
    rerender(
      <RangeSlider value={75} onChange={onChange} min={1} max={100} step={1} />,
    )
    expect(screen.getByRole('slider')).toHaveValue('75')
  })
})

// ==================== EnumSelect ====================

describe('EnumSelect', () => {
  const options = [
    { value: 0, description: '自动' },
    { value: 1, description: '手动' },
    { value: 2, description: '定时' },
  ]

  it('显示所有选项', () => {
    render(
      <EnumSelect value={0} onChange={() => {}} options={options} label="模式" />,
    )
    expect(screen.getByText('模式')).toBeInTheDocument()
    expect(screen.getByText('自动')).toBeInTheDocument()
    expect(screen.getByText('手动')).toBeInTheDocument()
    expect(screen.getByText('定时')).toBeInTheDocument()
  })

  it('选择选项调用 onChange', () => {
    const onChange = vi.fn()
    render(
      <EnumSelect value={0} onChange={onChange} options={options} />,
    )
    fireEvent.change(screen.getByRole('combobox'), { target: { value: '2' } })
    expect(onChange).toHaveBeenCalledWith(2)
  })
})

// ==================== ActionButton ====================

describe('ActionButton', () => {
  it('点击调用 onClick', () => {
    const onClick = vi.fn()
    render(<ActionButton label="执行" onClick={onClick} />)
    fireEvent.click(screen.getByText('执行'))
    expect(onClick).toHaveBeenCalledOnce()
  })

  it('loading 状态显示加载中', () => {
    const onClick = vi.fn()
    render(<ActionButton label="执行" onClick={onClick} loading />)
    const btn = screen.getByRole('button')
    expect(btn).toBeDisabled()
    fireEvent.click(btn)
    expect(onClick).not.toHaveBeenCalled()
  })
})
