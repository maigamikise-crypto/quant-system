import type { BacktestMetrics } from '@/types'
import clsx from 'clsx'

interface RiskMetricsCardsProps {
  metrics: BacktestMetrics | null
}

/**
 * 风险指标卡片组件
 *
 * 展示关键风险收益指标，使用颜色编码：
 * - 绿色：优秀
 * - 黄色：良好
 * - 红色：危险/较差
 */
export default function RiskMetricsCards({ metrics }: RiskMetricsCardsProps) {
  if (!metrics) {
    return (
      <div className="card p-4">
        <p className="text-gray-500 text-center">暂无指标数据</p>
      </div>
    )
  }

  const { risk_adjusted, risk, returns, trades } = metrics

  return (
    <div className="space-y-4">
      {/* 风险调整收益指标 */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricCard
          title="夏普比率"
          value={risk_adjusted.sharpe_ratio}
          format="number"
          thresholds={{ excellent: 2, good: 1, poor: 0 }}
          description="风险调整收益指标，>2优秀"
        />
        <MetricCard
          title="索提诺比率"
          value={risk_adjusted.sortino_ratio}
          format="number"
          thresholds={{ excellent: 2, good: 1, poor: 0 }}
          description="下行风险调整收益，>2优秀"
        />
        <MetricCard
          title="卡尔玛比率"
          value={risk_adjusted.calmar_ratio}
          format="number"
          thresholds={{ excellent: 2, good: 1, poor: 0 }}
          description="收益与最大回撤比"
        />
        <MetricCard
          title="年化波动率"
          value={returns.annualized_return}
          format="percent"
          thresholds={{ excellent: 0, good: 15, poor: 30 }}
          description="收益波动程度，<15%稳定"
          reverse
        />
      </div>

      {/* 风险指标 */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricCard
          title="最大回撤"
          value={risk.max_drawdown}
          format="percent"
          thresholds={{ excellent: -10, good: -20, poor: -30 }}
          description="最大亏损幅度，<-20%需警惕"
          reverse
        />
        <MetricCard
          title="回撤持续天数"
          value={risk.max_drawdown_duration}
          format="days"
          thresholds={{ excellent: 30, good: 60, poor: 90 }}
          description="最大回撤持续时间"
          reverse
        />
        <MetricCard
          title="VaR (95%)"
          value={risk.var_95}
          format="percent"
          thresholds={{ excellent: -2, good: -5, poor: -10 }}
          description="日风险价值，95%置信度"
          reverse
        />
        <MetricCard
          title="CVaR (95%)"
          value={risk.cvar_95}
          format="percent"
          thresholds={{ excellent: -3, good: -7, poor: -15 }}
          description="条件风险价值，极端损失均值"
          reverse
        />
      </div>

      {/* 交易统计 */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricCard
          title="胜率"
          value={trades.win_rate}
          format="percent"
          thresholds={{ excellent: 60, good: 50, poor: 40 }}
          description="盈利交易占比"
        />
        <MetricCard
          title="盈亏比"
          value={trades.profit_factor}
          format="ratio"
          thresholds={{ excellent: 2, good: 1.5, poor: 1 }}
          description="总盈利/总亏损，>1.5良好"
        />
        <MetricCard
          title="平均盈利"
          value={trades.avg_profit}
          format="currency"
          thresholds={{ excellent: 1000, good: 500, poor: 0 }}
          description="平均每次盈利金额"
        />
        <MetricCard
          title="平均亏损"
          value={trades.avg_loss}
          format="currency"
          thresholds={{ excellent: 0, good: -500, poor: -1000 }}
          description="平均每次亏损金额"
          reverse
        />
      </div>
    </div>
  )
}

interface MetricCardProps {
  title: string
  value: number
  format: 'number' | 'percent' | 'currency' | 'days' | 'ratio'
  thresholds: { excellent: number; good: number; poor: number }
  description: string
  reverse?: boolean // 反转阈值逻辑（如回撤，越小越好）
}

function MetricCard({ title, value, format, thresholds, description, reverse = false }: MetricCardProps) {
  const getStatus = (): 'excellent' | 'good' | 'poor' => {
    if (reverse) {
      // 反向逻辑：值越小越好（如回撤）
      if (value <= thresholds.excellent) return 'excellent'
      if (value <= thresholds.good) return 'good'
      return 'poor'
    } else {
      // 正向逻辑：值越大越好（如夏普比率）
      if (value >= thresholds.excellent) return 'excellent'
      if (value >= thresholds.good) return 'good'
      return 'poor'
    }
  }

  const getStatusColor = (status: string): string => {
    switch (status) {
      case 'excellent':
        return 'border-green-500 bg-green-50'
      case 'good':
        return 'border-yellow-500 bg-yellow-50'
      case 'poor':
        return 'border-red-500 bg-red-50'
      default:
        return 'border-gray-200 bg-white'
    }
  }

  const getTextColor = (status: string): string => {
    switch (status) {
      case 'excellent':
        return 'text-green-700'
      case 'good':
        return 'text-yellow-700'
      case 'poor':
        return 'text-red-700'
      default:
        return 'text-gray-900'
    }
  }

  const formatValue = (): string => {
    if (value === null || value === undefined || isNaN(value)) {
      return '-'
    }

    switch (format) {
      case 'percent':
        return `${value.toFixed(2)}%`
      case 'currency':
        return `¥${value.toFixed(2)}`
      case 'days':
        return `${Math.round(value)}天`
      case 'ratio':
        return value.toFixed(2)
      case 'number':
      default:
        return value.toFixed(2)
    }
  }

  const status = getStatus()

  return (
    <div
      className={clsx(
        'card p-3 border-l-4 transition-all hover:shadow-md',
        getStatusColor(status)
      )}
      title={description}
    >
      <p className="text-xs text-gray-500 mb-1">{title}</p>
      <p className={clsx('text-lg font-bold', getTextColor(status))}>
        {formatValue()}
      </p>
    </div>
  )
}
