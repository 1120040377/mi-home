import { Outlet, NavLink } from 'react-router'
import { LayoutDashboard, Radio, Bug, Settings } from 'lucide-react'

const navItems = [
  { to: '/', icon: LayoutDashboard, label: '设备' },
  { to: '/discovery', icon: Radio, label: '发现' },
  { to: '/debug', icon: Bug, label: '调试' },
  { to: '/settings', icon: Settings, label: '设置' },
]

export function AppShell() {
  return (
    <div className="min-h-screen flex flex-col md:flex-row">
      {/* Sidebar - desktop */}
      <aside className="hidden md:flex w-56 flex-col border-r border-[var(--color-border)] bg-[var(--color-surface)] p-4">
        <h1 className="text-lg font-bold mb-6 px-2">Mi-Home</h1>
        <nav className="flex flex-col gap-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                  isActive
                    ? 'bg-[var(--color-primary)] text-white'
                    : 'text-[var(--color-text-secondary)] hover:bg-[var(--color-surface-hover)]'
                }`
              }
            >
              <item.icon size={18} />
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>

      {/* Main content */}
      <main className="flex-1 p-4 md:p-6 pb-20 md:pb-6 overflow-auto">
        <Outlet />
      </main>

      {/* Bottom nav - mobile */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 flex border-t border-[var(--color-border)] bg-[var(--color-surface)]">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `flex-1 flex flex-col items-center py-2 text-xs transition-colors ${
                isActive
                  ? 'text-[var(--color-primary)]'
                  : 'text-[var(--color-text-secondary)]'
              }`
            }
          >
            <item.icon size={20} />
            <span className="mt-1">{item.label}</span>
          </NavLink>
        ))}
      </nav>
    </div>
  )
}
