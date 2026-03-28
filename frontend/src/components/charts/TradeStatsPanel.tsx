import type { TradeStats, PositionStats } from '@/types'
import clsx from 'clsx'

interface TradeStatsPanelProps {
  tradeStats: TradeStats | null
  positionStats: PositionStats | null
}

export default function TradeStatsPanel({
  tradeStats,
  positionStats,
}: TradeStatsPanelProps) {
  if (!tradeStats && !positionStats) {
    return (
      <div className="text-center py-8 text-gray-400">
        暂无统计数据
      </div>
    )
  }

  const safeTradeStats: TradeStats = tradeStats || {
    total_trades: 0,
    winning_trades: 0,
    losing_trades: 0,
    win_rate: '0.00%',
    avg_profit: '0.00',
    avg_loss: '0.00',
    profit_loss_ratio: '0.00',
    total_commission: '0.00',
  }

  const safePositionStats: PositionStats = positionStats || {
    avg_position_days: '0',
    max_position_days: 0,
    position_count: 0,
    turnover_rate: '0.00%',
  }

  return (
    <div className="space-y-4">
      {/* 交易统计 */}
      <div>
        <h4 className="text-sm font-medium text-gray-700 mb-3">交易统计</h4>
        <div className="grid grid-cols-2 gap-3">
          <StatCard
            label="总交易次数"
            value={safeTradeStats.total_trades.toString()}
          />
          <StatCard
            label="胜率"
            value={safeTradeStats.win_rate}
            highlight
            positive={parseFloat(safeTradeStats.win_rate) >= 50}
          />
          <StatCard
            label="盈利次数"
            value={safeTradeStats.winning_trades.toString()}
            valueClass="text-red-600"
          />
          <StatCard
            label="亏损次数"
            value={safeTradeStats.losing_trades.toString()}
            valueClass="text-green-600"
          />
          <StatCard
            label="平均盈利"
            value={`+${safeTradeStats.avg_profit}`}
            valueClass="text-red-600"
          />
          <StatCard
            label="平均亏损"
            value={safeTradeStats.avg_loss}
            valueClass="text-green-600"
          />
          <StatCard
            label="盈亏比"
            value={safeTradeStats.profit_loss_ratio}
            highlight
            positive={parseFloat(safeTradeStats.profit_loss_ratio) >= 1}
          />
          <StatCard
            label="手续费总计"
            value={safeTradeStats.total_commission}
          />
        </div>
      </div>

      {/* 持仓统计 */}
      <div>
        <h4 className="text-sm font-medium text-gray-700 mb-3">持仓分析</h4>
        <div className="grid grid-cols-2 gap-3">
          <StatCard
            label="平均持仓天数"
            value={`${safePositionStats.avg_position_days}天`}
          />
          <StatCard
            label="持仓次数"
            value={safePositionStats.position_count.toString()}
          />
          <StatCard
            label="换手率"
            value={safePositionStats.turnover_rate}
          />
          <StatCard
            label="总持仓天数"
            value={`${safePositionStats.max_position_days}天`}
          />
        </div>
      </div>
    </div>
  )
}

interface StatCardProps {
  label: string
  value: string
  highlight?: boolean
  positive?: boolean
  valueClass?: string
}

function StatCard({
  label,
  value,
  highlight,
  positive,
  valueClass,
}: StatCardProps) {
  return (
    <div className="bg-gray-50 rounded-lg p-3">
      <p className="text-xs text-gray-500 mb-1">{label}</p>
      <p
        className={clsx(
          'text-sm font-semibold',
          valueClass || (highlight ? (positive ? 'text-red-600' : 'text-gray-700') : 'text-gray-700')
        )}
      >
        {value}
      </p>
    </div>
  )
}
