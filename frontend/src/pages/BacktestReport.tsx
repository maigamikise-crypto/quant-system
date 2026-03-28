import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { backtestApi } from '@/services/api'
import ReturnChart from '@/components/charts/ReturnChart'
import DrawdownChart from '@/components/charts/DrawdownChart'
import MonthlyReturnsHeatmap from '@/components/charts/MonthlyReturnsHeatmap'
import TradeStatsPanel from '@/components/charts/TradeStatsPanel'
import RiskMetricsCards from '@/components/backtest/RiskMetricsCards'
import MonthlyReturnsTable from '@/components/backtest/MonthlyReturnsTable'
import TradeDistributionChart from '@/components/backtest/TradeDistributionChart'
import type { DailyValue, TradeRecord } from '@/types'
import clsx from 'clsx'

export default function BacktestReport() {
  const { id } = useParams<{ id: string }>()

  const { data: reportData, isLoading } = useQuery({
    queryKey: ['backtestReport', id],
    queryFn: () => backtestApi.getReport(id!),
    enabled: !!id,
  })

  if (isLoading) {
    return (
      <div className="text-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
        <p className="mt-2 text-gray-500">加载中...</p>
      </div>
    )
  }

  if (!reportData) {
    return (
      <div className="text-center py-12 text-gray-500">
        未找到回测报告
      </div>
    )
  }

  const { report } = reportData

  return (
    <div className="space-y-4 sm:space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-gray-900">回测报告</h1>
          <p className="text-gray-500 mt-1 text-sm">
            {reportData.ts_code} | {reportData.strategy_name}
          </p>
        </div>
        <div className="text-xs sm:text-sm text-gray-500">
          {reportData.start_date} ~ {reportData.end_date}
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 sm:gap-4">
        <MetricCard
          title="总收益"
          value={report.total_return}
          highlight
          positive={parseFloat(report.total_return) >= 0}
        />
        <MetricCard
          title="年化收益"
          value={report.annual_return}
          positive={parseFloat(report.annual_return) >= 0}
        />
        <MetricCard
          title="最大回撤"
          value={report.max_drawdown}
          negative
        />
        <MetricCard
          title="夏普比率"
          value={report.sharpe_ratio}
        />
        <MetricCard
          title="胜率"
          value={report.win_rate}
        />
        <MetricCard
          title="交易次数"
          value={report.total_trades.toString()}
        />
      </div>

      {/* Risk Metrics Cards */}
      <div className="card">
        <h3 className="text-base font-semibold mb-4">风险收益指标</h3>
        <RiskMetricsCards metrics={report.metrics} />
      </div>

      {/* Main Content: Left charts + Right stats */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 sm:gap-6">
        {/* Left: Charts */}
        <div className="lg:col-span-2 space-y-4 sm:space-y-6">
          {/* Return Chart */}
          <div className="card">
            <ReturnChart
              data={report.daily_values.map((v: DailyValue) => ({
                date: v.date,
                value: v.total_value,
              }))}
              baseline={1000000}
              height={280}
            />
          </div>

          {/* Drawdown Chart */}
          <div className="card">
            <DrawdownChart
              data={report.daily_values.map((v: DailyValue) => ({
                date: v.date,
                value: Math.abs(v.return_rate),
              }))}
              height={200}
            />
          </div>

          {/* Monthly Returns Heatmap */}
          <div className="card">
            <MonthlyReturnsHeatmap
              data={report.monthly_returns || []}
              height={280}
            />
          </div>

          {/* Monthly Returns Table */}
          <MonthlyReturnsTable metrics={report.metrics} />

          {/* Trade Distribution Chart */}
          <TradeDistributionChart
            metrics={report.metrics}
            trades={report.trades}
          />
        </div>

        {/* Right: Stats Panel */}
        <div className="space-y-4 sm:space-y-6">
          <div className="card">
            <h3 className="text-base sm:text-lg font-semibold mb-4">统计分析</h3>
            <TradeStatsPanel
              tradeStats={report.trade_stats}
              positionStats={report.position_stats}
            />
          </div>
        </div>
      </div>

      {/* Trade Records */}
      <div className="card">
        <h3 className="text-base sm:text-lg font-semibold mb-4">交易记录</h3>
        {report.trades.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="data-table text-sm">
              <thead>
                <tr>
                  <th>日期</th>
                  <th>类型</th>
                  <th>价格</th>
                  <th>数量</th>
                  <th>金额</th>
                  <th>手续费</th>
                </tr>
              </thead>
              <tbody>
                {report.trades.map((trade: TradeRecord, index: number) => (
                  <tr key={index}>
                    <td>{trade.timestamp || '-'}</td>
                    <td>
                      <span className={clsx(
                        'badge',
                        trade.trade_type === 'buy' ? 'badge-success' : 'badge-danger'
                      )}>
                        {trade.trade_type === 'buy' ? '买入' : '卖出'}
                      </span>
                    </td>
                    <td>{trade.price.toFixed(2)}</td>
                    <td>{trade.shares}</td>
                    <td>{trade.amount.toFixed(2)}</td>
                    <td>{trade.commission.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">无交易记录</div>
        )}
      </div>
    </div>
  )
}

function MetricCard({
  title,
  value,
  highlight,
  positive,
  negative,
}: {
  title: string
  value: string
  highlight?: boolean
  positive?: boolean
  negative?: boolean
}) {
  const getColorClass = () => {
    if (positive) return 'text-red-600'
    if (negative) return 'text-green-600'
    return 'text-gray-900'
  }

  return (
    <div className="card text-center p-3 sm:p-4">
      <p className="text-xs sm:text-sm text-gray-500">{title}</p>
      <p className={clsx(
        highlight ? 'text-xl sm:text-2xl' : 'text-lg sm:text-xl',
        'font-bold',
        getColorClass()
      )}>
        {value}
      </p>
    </div>
  )
}