import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { systemApi, backtestApi, dataApi } from '@/services/api'
import { Server, Database, Activity, LineChart, List, Settings, TrendingUp } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/common/Card'
import { Badge } from '@/components/common/Badge'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/common/Table"
import { cn } from '@/utils'

export default function Dashboard() {
  const { data: status } = useQuery({
    queryKey: ['systemStatus'],
    queryFn: systemApi.getStatus,
  })

  const { data: stats } = useQuery({
    queryKey: ['databaseStats'],
    queryFn: systemApi.getDatabaseStats,
  })

  const { data: dataStats } = useQuery({
    queryKey: ['dataStats'],
    queryFn: dataApi.getStats,
  })

  const { data: recentBacktests } = useQuery({
    queryKey: ['backtestHistory'],
    queryFn: () => backtestApi.getHistory(5),
  })

  return (
    <div className="space-y-6 sm:space-y-8 pb-6 sm:pb-8">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-slate-900">系统概览</h1>
        <p className="text-slate-500 mt-2 text-sm sm:text-base">量化交易系统运行状态和数据概览</p>
      </div>

      {/* Status Cards */}
      <div className="grid grid-cols-1 gap-4 sm:gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <StatusCard
          title="系统状态"
          value={status?.status === 'running' ? '运行中' : '异常'}
          icon={<Server className="w-5 h-5" />}
          variant={status?.status === 'running' ? 'success' : 'danger'}
        />
        <StatusCard
          title="股票数量"
          value={stats?.stocks.total.toLocaleString() || '-'}
          icon={<Database className="w-5 h-5" />}
          variant="info"
        />
        <StatusCard
          title="K线数据"
          value={stats?.klines.total.toLocaleString() || '-'}
          icon={<Activity className="w-5 h-5" />}
          variant="warning"
        />
        <StatusCard
          title="数据覆盖率"
          value={dataStats?.coverage?.coverage_rate
            ? `${(dataStats.coverage.coverage_rate * 100).toFixed(1)}%`
            : '-'}
          icon={<TrendingUp className="w-5 h-5" />}
          variant="success"
        />
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
        <Link
          to="/stocks"
          className="group relative rounded-xl border border-slate-200 bg-white p-6 shadow-sm hover:shadow-glow transition-all duration-300"
        >
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-indigo-50 group-hover:bg-indigo-100 transition-colors">
              <List className="h-6 w-6 text-indigo-600" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-slate-900">股票列表</h3>
              <p className="text-sm text-slate-500">查看所有股票数据</p>
            </div>
          </div>
        </Link>

        <Link
          to="/backtest"
          className="group relative rounded-xl border border-slate-200 bg-white p-6 shadow-sm hover:shadow-glow transition-all duration-300"
        >
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-emerald-50 group-hover:bg-emerald-100 transition-colors">
              <LineChart className="h-6 w-6 text-emerald-600" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-slate-900">策略回测</h3>
              <p className="text-sm text-slate-500">运行策略回测分析</p>
            </div>
          </div>
        </Link>

        <Link
          to="/strategies"
          className="group relative rounded-xl border border-slate-200 bg-white p-6 shadow-sm hover:shadow-glow transition-all duration-300"
        >
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-violet-50 group-hover:bg-violet-100 transition-colors">
              <Settings className="h-6 w-6 text-violet-600" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-slate-900">策略管理</h3>
              <p className="text-sm text-slate-500">查看和管理策略</p>
            </div>
          </div>
        </Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 sm:gap-6">
        {/* Recent Backtests */}
        <Card className="lg:col-span-2">
          <CardHeader className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <CardTitle>最近回测</CardTitle>
              <p className="text-sm text-slate-500 mt-1">最新执行的回测历史记录</p>
            </div>
            <Link to="/backtest" className="text-sm font-medium text-indigo-600 hover:text-indigo-700">
              查看全部
            </Link>
          </CardHeader>
          <CardContent>
            {recentBacktests && recentBacktests.items.length > 0 ? (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>股票代码</TableHead>
                      <TableHead>策略</TableHead>
                      <TableHead>时间范围</TableHead>
                      <TableHead className="text-right">总收益</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {recentBacktests.items.map((item) => (
                      <TableRow key={item.id}>
                        <TableCell className="font-medium">{item.ts_code}</TableCell>
                        <TableCell>
                          <Badge variant="secondary" className="font-normal">{item.strategy_name}</Badge>
                        </TableCell>
                        <TableCell className="text-slate-500 font-mono text-xs">
                          {item.start_date} <br /> {item.end_date}
                        </TableCell>
                        <TableCell className="text-right">
                          <span className={cn(
                            'font-medium',
                            parseFloat(item.total_return) >= 0 ? 'text-red-600' : 'text-emerald-600'
                          )}>
                            {parseFloat(item.total_return) > 0 ? '+' : ''}{item.total_return}%
                          </span>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            ) : (
              <div className="text-center py-8 text-slate-500 text-sm">
                暂无回测记录
              </div>
            )}
          </CardContent>
        </Card>

        {/* Data Info */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>数据覆盖</CardTitle>
            </CardHeader>
            <CardContent>
              {dataStats ? (
                <div className="space-y-4">
                  <div className="flex justify-between items-center py-1 border-b border-slate-100 last:border-0">
                    <span className="text-sm text-slate-500">有数据股票</span>
                    <span className="text-sm font-medium text-slate-900">{dataStats.coverage.covered_stocks.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between items-center py-1 border-b border-slate-100 last:border-0">
                    <span className="text-sm text-slate-500">覆盖率</span>
                    <span className="text-sm font-medium text-slate-900">{(dataStats.coverage.coverage_rate * 100).toFixed(1)}%</span>
                  </div>
                  <div className="flex justify-between items-center py-1 border-b border-slate-100 last:border-0">
                    <span className="text-sm text-slate-500">平均K线/股</span>
                    <span className="text-sm font-medium text-slate-900">{dataStats.klines.avg_per_stock.toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between items-center py-1 border-b border-slate-100 last:border-0">
                    <span className="text-sm text-slate-500">数据起始</span>
                    <span className="text-sm font-medium text-slate-900 font-mono">{dataStats.coverage.date_range?.start || '-'}</span>
                  </div>
                  <div className="flex justify-between items-center py-1 border-b border-slate-100 last:border-0">
                    <span className="text-sm text-slate-500">数据截止</span>
                    <span className="text-sm font-medium text-slate-900 font-mono">{dataStats.coverage.date_range?.end || '-'}</span>
                  </div>
                </div>
              ) : (
                <div className="animate-pulse flex flex-col gap-4">
                  {[1, 2, 3, 4, 5].map(i => <div key={i} className="h-4 bg-slate-100 rounded w-full"></div>)}
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>系统信息</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex justify-between items-center py-1 border-b border-slate-100 last:border-0">
                  <span className="text-sm text-slate-500">系统状态</span>
                  <Badge variant={status?.status === 'running' ? 'success' : 'destructive'}>
                    {status?.status === 'running' ? '正常运行' : '发生异常'}
                  </Badge>
                </div>
                <div className="flex justify-between items-center py-1 border-b border-slate-100 last:border-0">
                  <span className="text-sm text-slate-500">最后更新</span>
                  <span className="text-sm font-medium text-slate-900">{dataStats?.last_update ? new Date(dataStats.last_update).toLocaleString() : '-'}</span>
                </div>
                <div className="flex justify-between items-center py-1 border-b border-slate-100 last:border-0">
                  <span className="text-sm text-slate-500">服务器时间</span>
                  <span className="text-xs font-medium text-slate-900 font-mono bg-slate-100 px-2 py-1 rounded">
                    {status?.server_time.split('.')[0] || '-'}
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}

function StatusCard({
  title,
  value,
  icon,
  variant,
}: {
  title: string
  value: string
  icon: React.ReactNode
  variant: 'success' | 'danger' | 'info' | 'warning' | 'primary'
}) {
  const variantStyles = {
    success: 'bg-emerald-50 text-emerald-600',
    danger: 'bg-red-50 text-red-600',
    info: 'bg-indigo-50 text-indigo-600',
    warning: 'bg-amber-50 text-amber-600',
    primary: 'bg-blue-50 text-blue-600',
  }

  return (
    <Card className="hover:shadow-soft transition-shadow">
      <CardContent className="p-6">
        <div className="flex items-center justify-between space-y-0 pb-2">
          <p className="text-sm font-medium text-slate-500 tracking-tight">
            {title}
          </p>
          <div className={cn('w-10 h-10 rounded-full flex items-center justify-center', variantStyles[variant])}>
            {icon}
          </div>
        </div>
        <div className="mt-2">
          <p className="text-2xl font-bold text-slate-900">{value}</p>
        </div>
      </CardContent>
    </Card>
  )
}