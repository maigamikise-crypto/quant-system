import type { BacktestMetrics, TradeRecord } from '@/types'
import clsx from 'clsx'

interface TradeDistributionChartProps {
  metrics: BacktestMetrics | null
  trades: TradeRecord[]
}

/**
 * 交易分布图表组件
 *
 * 展示：
 * 1. 盈亏分布直方图
 * 2. 交易结果饼图
 * 3. 连续盈亏统计
 */
export default function TradeDistributionChart({ metrics, trades }: TradeDistributionChartProps) {
  if (!metrics?.trades || !trades.length) {
    return (
      <div className="card p-4">
        <p className="text-gray-500 text-center">暂无交易数据</p>
      </div>
    )
  }

  const { trades: tradeStats } = metrics

  // 准备盈亏分布数据
  const profitDistribution = calculateProfitDistribution(trades)

  // 计算连续盈亏
  const consecutiveStats = calculateConsecutiveStats(trades)

  // 饼图数据
  const totalTrades = tradeStats.winning_trades + tradeStats.losing_trades
  const winRate = totalTrades > 0 ? (tradeStats.winning_trades / totalTrades) * 100 : 0
  const lossRate = totalTrades > 0 ? (tradeStats.losing_trades / totalTrades) * 100 : 0

  return (
    <div className="card">
      <h3 className="text-base font-semibold mb-4">交易分布分析</h3>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 盈亏分布直方图 */}
        <div>
          <h4 className="text-sm font-medium text-gray-600 mb-2">盈亏分布</h4>
          <div className="space-y-2">
            {profitDistribution.map((item, index) => (
              <div key={index} className="flex items-center gap-2">
                <span className="text-xs text-gray-500 w-20">{item.range}</span>
                <div className="flex-1 h-6 bg-gray-100 rounded overflow-hidden">
                  <div
                    className={clsx(
                      'h-full transition-all',
                      item.isProfit ? 'bg-red-400' : 'bg-green-400'
                    )}
                    style={{
                      width: `${Math.max(item.count > 0 ? (item.count / Math.max(...profitDistribution.map(p => p.count))) * 100 : 0, 5)}%`,
                    }}
                  />
                </div>
                <span className="text-xs font-medium text-gray-700 w-8 text-right">{item.count}</span>
              </div>
            ))}
          </div>
        </div>

        {/* 交易结果饼图（使用 CSS 实现） */}
        <div>
          <h4 className="text-sm font-medium text-gray-600 mb-2">交易结果占比</h4>
          <div className="flex items-center gap-6">
            {/* 饼图 */}
            <div
              className="w-32 h-32 rounded-full"
              style={{
                background: `conic-gradient(
                  #ef4444 0deg ${winRate * 3.6}deg,
                  #22c55e ${winRate * 3.6}deg 360deg
                )`,
              }}
            />
            {/* 图例 */}
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 bg-red-500 rounded"></span>
                <span className="text-sm text-gray-600">
                  盈利: {tradeStats.winning_trades} ({winRate.toFixed(1)}%)
                </span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 bg-green-500 rounded"></span>
                <span className="text-sm text-gray-600">
                  亏损: {tradeStats.losing_trades} ({lossRate.toFixed(1)}%)
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 连续盈亏统计 */}
      {consecutiveStats && (
        <div className="mt-6 pt-4 border-t border-gray-200">
          <h4 className="text-sm font-medium text-gray-600 mb-3">连续盈亏统计</h4>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <StatCard
              title="最大连续盈利"
              value={consecutiveStats.maxConsecutiveWins}
              type="positive"
            />
            <StatCard
              title="最大连续亏损"
              value={consecutiveStats.maxConsecutiveLosses}
              type="negative"
            />
            <StatCard
              title="平均连续盈利"
              value={consecutiveStats.avgConsecutiveWins}
              type="positive"
            />
            <StatCard
              title="平均连续亏损"
              value={consecutiveStats.avgConsecutiveLosses}
              type="negative"
            />
          </div>
        </div>
      )}

      {/* 关键指标 */}
      <div className="mt-6 pt-4 border-t border-gray-200">
        <h4 className="text-sm font-medium text-gray-600 mb-3">交易统计</h4>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center p-3 bg-gray-50 rounded">
            <p className="text-xs text-gray-500">总交易次数</p>
            <p className="text-lg font-bold text-gray-900">{tradeStats.total_trades}</p>
          </div>
          <div className="text-center p-3 bg-red-50 rounded">
            <p className="text-xs text-gray-500">盈利次数</p>
            <p className="text-lg font-bold text-red-600">{tradeStats.winning_trades}</p>
          </div>
          <div className="text-center p-3 bg-green-50 rounded">
            <p className="text-xs text-gray-500">亏损次数</p>
            <p className="text-lg font-bold text-green-600">{tradeStats.losing_trades}</p>
          </div>
          <div className="text-center p-3 bg-blue-50 rounded">
            <p className="text-xs text-gray-500">平均持仓</p>
            <p className="text-lg font-bold text-blue-600">{tradeStats.avg_holding_days.toFixed(1)}天</p>
          </div>
        </div>
      </div>
    </div>
  )
}

interface StatCardProps {
  title: string
  value: number
  type: 'positive' | 'negative'
}

function StatCard({ title, value, type }: StatCardProps) {
  return (
    <div className="text-center p-3 bg-gray-50 rounded">
      <p className="text-xs text-gray-500">{title}</p>
      <p className={clsx(
        'text-lg font-bold',
        type === 'positive' ? 'text-red-600' : 'text-green-600'
      )}>
        {value.toFixed(0)}次
      </p>
    </div>
  )
}

// 计算盈亏分布
interface ProfitDistributionItem {
  range: string
  count: number
  isProfit: boolean
}

function calculateProfitDistribution(trades: TradeRecord[]): ProfitDistributionItem[] {
  // 只统计卖出交易（有利润数据）
  const sellTrades = trades.filter((t) => t.trade_type === 'sell' && t.profit !== null)

  if (!sellTrades.length) {
    return []
  }

  const profits = sellTrades.map((t) => t.profit!)

  // 创建区间
  const bins: ProfitDistributionItem[] = [
    { range: '<-2000', count: 0, isProfit: false },
    { range: '-2000~-1000', count: 0, isProfit: false },
    { range: '-1000~-500', count: 0, isProfit: false },
    { range: '-500~0', count: 0, isProfit: false },
    { range: '0~500', count: 0, isProfit: true },
    { range: '500~1000', count: 0, isProfit: true },
    { range: '1000~2000', count: 0, isProfit: true },
    { range: '>2000', count: 0, isProfit: true },
  ]

  profits.forEach((profit) => {
    if (profit < -2000) bins[0].count++
    else if (profit < -1000) bins[1].count++
    else if (profit < -500) bins[2].count++
    else if (profit < 0) bins[3].count++
    else if (profit < 500) bins[4].count++
    else if (profit < 1000) bins[5].count++
    else if (profit < 2000) bins[6].count++
    else bins[7].count++
  })

  return bins
}

// 计算连续盈亏统计
interface ConsecutiveStats {
  maxConsecutiveWins: number
  maxConsecutiveLosses: number
  avgConsecutiveWins: number
  avgConsecutiveLosses: number
}

function calculateConsecutiveStats(trades: TradeRecord[]): ConsecutiveStats | null {
  // 只统计卖出交易，并按时间排序
  const sellTrades = trades
    .filter((t) => t.trade_type === 'sell' && t.profit !== null)
    .sort((a, b) => new Date(a.timestamp || 0).getTime() - new Date(b.timestamp || 0).getTime())

  if (!sellTrades.length) {
    return null
  }

  let currentWins = 0
  let currentLosses = 0
  let maxWins = 0
  let maxLosses = 0
  const winStreaks: number[] = []
  const lossStreaks: number[] = []

  sellTrades.forEach((trade) => {
    if (trade.profit! > 0) {
      currentWins++
      currentLosses = 0
      if (currentWins > maxWins) maxWins = currentWins
    } else {
      currentLosses++
      currentWins = 0
      if (currentLosses > maxLosses) maxLosses = currentLosses
    }

    // 记录连续的结束
    if (currentWins > 0 && trade.profit! <= 0) {
      winStreaks.push(currentWins)
    }
    if (currentLosses > 0 && trade.profit! > 0) {
      lossStreaks.push(currentLosses)
    }
  })

  // 处理最后一个 streak
  if (currentWins > 0) winStreaks.push(currentWins)
  if (currentLosses > 0) lossStreaks.push(currentLosses)

  return {
    maxConsecutiveWins: maxWins,
    maxConsecutiveLosses: maxLosses,
    avgConsecutiveWins: winStreaks.length ? winStreaks.reduce((a, b) => a + b, 0) / winStreaks.length : 0,
    avgConsecutiveLosses: lossStreaks.length ? lossStreaks.reduce((a, b) => a + b, 0) / lossStreaks.length : 0,
  }
}
