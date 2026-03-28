import { useState, useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import { strategyApi } from '@/services/api'
import type { StrategyStats, LeaderboardSortField } from '@/types'
import clsx from 'clsx'

const sortFieldLabels: Record<LeaderboardSortField, string> = {
  total_return: '总收益',
  avg_return: '平均收益',
  sharpe_ratio: '夏普比率',
  max_drawdown: '最大回撤',
  win_rate: '胜率',
  best_return: '最佳收益',
}

// 奖牌图标组件
const MedalIcon = ({ rank }: { rank: number }) => {
  if (rank === 1) {
    return <span className="text-2xl">🥇</span>
  }
  if (rank === 2) {
    return <span className="text-2xl">🥈</span>
  }
  if (rank === 3) {
    return <span className="text-2xl">🥉</span>
  }
  return (
    <span className="w-8 h-8 flex items-center justify-center text-gray-500 font-medium">
      {rank}
    </span>
  )
}

// 收益显示组件（A股习惯：红色涨，绿色跌）
const ReturnDisplay = ({ value, suffix = '%' }: { value: number; suffix?: string }) => {
  const isPositive = value >= 0
  return (
    <span
      className={clsx(
        'font-medium',
        isPositive ? 'text-red-500' : 'text-green-500'
      )}
    >
      {isPositive ? '+' : ''}
      {value.toFixed(2)}{suffix}
    </span>
  )
}

// 排行榜卡片组件
const LeaderboardCard = ({
  stats,
  isSelected,
  onSelect,
}: {
  stats: StrategyStats
  isSelected: boolean
  onSelect: () => void
}) => {
  return (
    <div
      className={clsx(
        'card cursor-pointer transition-all duration-200 hover:shadow-md',
        isSelected && 'ring-2 ring-blue-500 bg-blue-50/50'
      )}
      onClick={onSelect}
    >
      <div className="flex items-center gap-4">
        {/* 排名 */}
        <div className="flex-shrink-0">
          <MedalIcon rank={stats.rank || 0} />
        </div>

        {/* 策略信息 */}
        <div className="flex-1 min-w-0">
          <h3 className="text-lg font-semibold text-gray-900 truncate">
            {stats.display_name || stats.strategy_name}
          </h3>
          <p className="text-sm text-gray-500">{stats.total_backtests} 次回测</p>
        </div>

        {/* 主要指标 */}
        <div className="text-right">
          <div className="text-lg font-bold">
            <ReturnDisplay value={stats.avg_return} />
          </div>
          <p className="text-xs text-gray-500">平均收益</p>
        </div>
      </div>

      {/* 详细指标 */}
      <div className="grid grid-cols-4 gap-2 mt-4 pt-4 border-t border-gray-100">
        <div className="text-center">
          <p className="text-xs text-gray-500 mb-1">最佳</p>
          <ReturnDisplay value={stats.best_return} />
        </div>
        <div className="text-center">
          <p className="text-xs text-gray-500 mb-1">最差</p>
          <ReturnDisplay value={stats.worst_return} />
        </div>
        <div className="text-center">
          <p className="text-xs text-gray-500 mb-1">夏普</p>
          <span className={clsx(
            'font-medium',
            stats.avg_sharpe_ratio > 0 ? 'text-red-500' : 'text-gray-500'
          )}>
            {stats.avg_sharpe_ratio.toFixed(2)}
          </span>
        </div>
        <div className="text-center">
          <p className="text-xs text-gray-500 mb-1">胜率</p>
          <span className="font-medium text-blue-600">
            {stats.avg_win_rate.toFixed(1)}%
          </span>
        </div>
      </div>
    </div>
  )
}

// 策略对比组件
const StrategyComparison = ({
  strategies,
  onClear,
}: {
  strategies: StrategyStats[]
  onClear: () => void
}) => {
  if (strategies.length < 2) {
    return null
  }

  const maxSharpe = Math.max(...strategies.map(s => s.avg_sharpe_ratio))
  const maxWinRate = Math.max(...strategies.map(s => s.avg_win_rate))

  return (
    <div className="card mb-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">策略对比</h3>
        <button
          onClick={onClear}
          className="text-sm text-gray-500 hover:text-gray-700"
        >
          清除选择
        </button>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-200">
              <th className="text-left py-2 px-3">指标</th>
              {strategies.map(s => (
                <th key={s.strategy_name} className="text-center py-2 px-3">
                  {s.display_name || s.strategy_name}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr className="border-b border-gray-100">
              <td className="py-2 px-3 text-gray-600">排名</td>
              {strategies.map(s => (
                <td key={s.strategy_name} className="text-center py-2 px-3">
                  <span className={clsx(
                    'font-medium',
                    s.rank && s.rank <= 3 ? 'text-yellow-600' : 'text-gray-700'
                  )}>
                    #{s.rank}
                  </span>
                </td>
              ))}
            </tr>
            <tr className="border-b border-gray-100">
              <td className="py-2 px-3 text-gray-600">平均收益</td>
              {strategies.map(s => (
                <td key={s.strategy_name} className="text-center py-2 px-3">
                  <ReturnDisplay value={s.avg_return} />
                </td>
              ))}
            </tr>
            <tr className="border-b border-gray-100">
              <td className="py-2 px-3 text-gray-600">最佳收益</td>
              {strategies.map(s => (
                <td key={s.strategy_name} className="text-center py-2 px-3">
                  <ReturnDisplay value={s.best_return} />
                </td>
              ))}
            </tr>
            <tr className="border-b border-gray-100">
              <td className="py-2 px-3 text-gray-600">最差收益</td>
              {strategies.map(s => (
                <td key={s.strategy_name} className="text-center py-2 px-3">
                  <ReturnDisplay value={s.worst_return} />
                </td>
              ))}
            </tr>
            <tr className="border-b border-gray-100">
              <td className="py-2 px-3 text-gray-600">夏普比率</td>
              {strategies.map(s => (
                <td key={s.strategy_name} className="text-center py-2 px-3">
                  <div className="flex items-center justify-center gap-2">
                    <span>{s.avg_sharpe_ratio.toFixed(2)}</span>
                    <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-blue-500 rounded-full"
                        style={{
                          width: `${Math.min((s.avg_sharpe_ratio / (maxSharpe || 1)) * 100, 100)}%`,
                        }}
                      />
                    </div>
                  </div>
                </td>
              ))}
            </tr>
            <tr className="border-b border-gray-100">
              <td className="py-2 px-3 text-gray-600">最大回撤</td>
              {strategies.map(s => (
                <td key={s.strategy_name} className="text-center py-2 px-3">
                  <ReturnDisplay value={s.avg_max_drawdown} />
                </td>
              ))}
            </tr>
            <tr className="border-b border-gray-100">
              <td className="py-2 px-3 text-gray-600">胜率</td>
              {strategies.map(s => (
                <td key={s.strategy_name} className="text-center py-2 px-3">
                  <div className="flex items-center justify-center gap-2">
                    <span className="text-blue-600">{s.avg_win_rate.toFixed(1)}%</span>
                    <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-green-500 rounded-full"
                        style={{
                          width: `${(s.avg_win_rate / (maxWinRate || 100)) * 100}%`,
                        }}
                      />
                    </div>
                  </div>
                </td>
              ))}
            </tr>
            <tr>
              <td className="py-2 px-3 text-gray-600">回测次数</td>
              {strategies.map(s => (
                <td key={s.strategy_name} className="text-center py-2 px-3">
                  {s.total_backtests} 次
                </td>
              ))}
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default function StrategyLeaderboard() {
  const [sortBy, setSortBy] = useState<LeaderboardSortField>('avg_return')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc')
  const [selectedStrategies, setSelectedStrategies] = useState<Set<string>>(new Set())

  const { data, isLoading, error } = useQuery({
    queryKey: ['strategyLeaderboard', sortBy, sortOrder],
    queryFn: () => strategyApi.getLeaderboard(sortBy, sortOrder, 20),
  })

  const rankings = data?.rankings || []

  const selectedStats = useMemo(() => {
    return rankings.filter(s => selectedStrategies.has(s.strategy_name))
  }, [rankings, selectedStrategies])

  const toggleSelection = (strategyName: string) => {
    setSelectedStrategies(prev => {
      const next = new Set(prev)
      if (next.has(strategyName)) {
        next.delete(strategyName)
      } else if (next.size < 3) {
        next.add(strategyName)
      }
      return next
    })
  }

  const clearSelection = () => {
    setSelectedStrategies(new Set())
  }

  if (isLoading) {
    return (
      <div className="p-4 sm:p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-8 bg-gray-200 rounded w-1/3"></div>
          <div className="h-12 bg-gray-200 rounded"></div>
          <div className="h-32 bg-gray-200 rounded"></div>
          <div className="h-32 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-4 sm:p-6">
        <div className="card bg-red-50">
          <p className="text-red-600">加载失败，请稍后重试</p>
        </div>
      </div>
    )
  }

  return (
    <div className="p-4 sm:p-6">
      {/* 页面标题 */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">策略回测排行榜</h1>
        <p className="text-gray-600">基于历史回测数据的策略表现排名</p>
      </div>

      {/* 策略对比区域 */}
      {selectedStats.length >= 2 && (
        <StrategyComparison
          strategies={selectedStats}
          onClear={clearSelection}
        />
      )}

      {/* 排序控制 */}
      <div className="card mb-6">
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600">排序字段：</label>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as LeaderboardSortField)}
              className="form-select text-sm"
            >
              {Object.entries(sortFieldLabels).map(([key, label]) => (
                <option key={key} value={key}>{label}</option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600">排序方向：</label>
            <select
              value={sortOrder}
              onChange={(e) => setSortOrder(e.target.value as 'asc' | 'desc')}
              className="form-select text-sm"
            >
              <option value="desc">降序</option>
              <option value="asc">升序</option>
            </select>
          </div>

          {selectedStrategies.size > 0 && (
            <div className="ml-auto text-sm text-gray-500">
              已选择 {selectedStrategies.size}/3 个策略进行对比
            </div>
          )}
        </div>
      </div>

      {/* 排行榜列表 */}
      <div className="space-y-4">
        {rankings.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-gray-500 mb-2">暂无回测数据</p>
            <p className="text-sm text-gray-400">
              请先运行一些回测，排行榜将自动显示策略排名
            </p>
          </div>
        ) : (
          rankings.map((stats) => (
            <LeaderboardCard
              key={stats.strategy_name}
              stats={stats}
              isSelected={selectedStrategies.has(stats.strategy_name)}
              onSelect={() => toggleSelection(stats.strategy_name)}
            />
          ))
        )}
      </div>

      {/* 说明文字 */}
      <div className="mt-6 text-xs text-gray-500">
        <p>* 点击策略卡片可选中，最多选择3个策略进行对比</p>
        <p>* 收益颜色遵循A股习惯：红色表示盈利，绿色表示亏损</p>
        <p>* 排名基于所有历史回测数据统计计算</p>
      </div>
    </div>
  )
}
