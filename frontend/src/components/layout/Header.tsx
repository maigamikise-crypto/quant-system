import { useQuery } from '@tanstack/react-query'
import { systemApi } from '@/services/api'
import { Bell, Activity, Menu } from 'lucide-react'

interface HeaderProps {
  onMenuClick: () => void
}

export default function Header({ onMenuClick }: HeaderProps) {
  const { data: status } = useQuery({
    queryKey: ['systemStatus'],
    queryFn: systemApi.getStatus,
    refetchInterval: 60000,
  })

  const { data: dbStats } = useQuery({
    queryKey: ['databaseStats'],
    queryFn: systemApi.getDatabaseStats,
  })

  return (
    <header className="sticky top-0 z-30 h-16 bg-white/80 backdrop-blur-md border-b border-slate-200 flex items-center justify-between px-4 sm:px-6 shadow-sm">
      <div className="flex items-center gap-4">
        {/* Mobile menu button */}
        <button
          onClick={onMenuClick}
          className="lg:hidden p-2 -ml-2 text-slate-600 hover:bg-slate-100 rounded-lg"
        >
          <Menu className="w-6 h-6" />
        </button>

        {/* Desktop Search */}
        <div className="hidden md:block relative group max-w-md">
          <input
            type="text"
            placeholder="搜索股票代码..."
            className="w-64 pl-4 pr-4 py-2 bg-slate-100 border-transparent rounded-full text-sm placeholder:text-slate-500 focus:bg-white focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 transition-all outline-none"
          />
        </div>
      </div>

      <div className="flex items-center gap-4 sm:gap-6">
        {/* System Status - Hidden on mobile */}
        {status && (
          <div className="hidden lg:flex items-center gap-4 text-xs font-medium">
            <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-slate-100 border border-slate-200">
              <Activity className="w-3.5 h-3.5 text-slate-500" />
              <span className="text-slate-600">
                交易日：{dbStats?.trade_calendar?.trade_days?.toLocaleString() || '-'}
              </span>
            </div>
            <div className="flex items-center gap-2">
              <span className="relative flex h-2.5 w-2.5">
                {status.status === 'running' && (
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                )}
                <span
                  className={`relative inline-flex rounded-full h-2.5 w-2.5 ${
                    status.status === 'running' ? 'bg-emerald-500' : 'bg-red-500'
                  }`}></span>
              </span>
              <span className="text-slate-600">
                {status.status === 'running' ? '系统运行中' : '系统离线'}
              </span>
            </div>
          </div>
        )}

        {/* User Actions */}
        <div className="flex items-center gap-2 sm:gap-3 border-l border-slate-200 pl-4 sm:pl-6">
          <button className="relative p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-full transition-colors">
            <Bell className="w-5 h-5" />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-indigo-500 rounded-full border-2 border-white"></span>
          </button>

          <div className="flex items-center gap-2 cursor-pointer p-1 pr-2 rounded-full hover:bg-slate-100 transition-colors">
            <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-500 flex items-center justify-center text-white text-sm font-semibold shadow-sm">
              UX
            </div>
            <span className="text-sm font-medium text-slate-700 hidden sm:block">Admin</span>
          </div>
        </div>
      </div>
    </header>
  )
}
