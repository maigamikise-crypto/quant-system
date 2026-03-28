import { NavLink } from 'react-router-dom'
import { LayoutDashboard, List, LineChart, Settings, X, ClipboardCheck, Wallet, BarChart3, PieChart } from 'lucide-react'
import { cn } from '@/utils'

const navigation = [
  { name: '首页', href: '/', icon: LayoutDashboard },
  { name: '股票列表', href: '/stocks', icon: List },
  { name: '回测中心', href: '/backtest', icon: LineChart },
  { name: '组合回测', href: '/backtest/portfolio', icon: PieChart },
  { name: '策略管理', href: '/strategies', icon: Settings },
  { name: '因子研究', href: '/factors', icon: BarChart3 },
  { name: '模拟交易', href: '/trading', icon: Wallet },
  { name: '任务中心', href: '/tasks', icon: ClipboardCheck },
  { name: '数据管理', href: '/data', icon: Settings },
]

interface SidebarProps {
  mobileOpen: boolean
  onCloseMobile: () => void
}

export default function Sidebar({ mobileOpen, onCloseMobile }: SidebarProps) {
  return (
    <>
      {/* Mobile overlay */}
      {mobileOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={onCloseMobile}
        />
      )}

      {/* Sidebar */}
      <aside
        className={cn(
          'fixed lg:static top-0 left-0 z-50 lg:z-0 h-full w-64 bg-slate-900 border-r border-slate-800 flex flex-col transition-transform duration-300 ease-in-out',
          mobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        )}
      >
        <div className="flex items-center justify-between h-16 border-b border-slate-800 bg-slate-900/50 px-4">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-indigo-500 rounded-lg flex items-center justify-center">
              <LineChart className="w-5 h-5 text-white" />
            </div>
            <h1 className="text-lg font-bold text-white tracking-wide">量化系统</h1>
          </div>
          <button
            onClick={onCloseMobile}
            className="lg:hidden p-2 text-slate-400 hover:text-white"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 p-4">
          <ul className="space-y-1">
            {navigation.map((item) => (
              <li key={item.name}>
                <NavLink
                  to={item.href}
                  onClick={onCloseMobile}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center px-3 py-2.5 text-sm font-medium rounded-lg transition-all duration-200 group',
                      isActive
                        ? 'bg-indigo-500/10 text-indigo-400'
                        : 'text-slate-400 hover:bg-slate-800/50 hover:text-slate-100'
                    )
                  }
                >
                  {({ isActive }) => (
                    <>
                      <item.icon
                        className={cn(
                          'w-5 h-5 mr-3 transition-colors',
                          isActive ? 'text-indigo-400' : 'text-slate-500 group-hover:text-slate-300'
                        )}
                      />
                      {item.name}
                    </>
                  )}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>

        <div className="p-4 border-t border-slate-800">
          <div className="text-xs text-slate-500 px-3">
            Version 1.0.0
          </div>
        </div>
      </aside>
    </>
  )
}
