import type { BacktestMetrics } from '@/types'
import clsx from 'clsx'

interface MonthlyReturnsTableProps {
  metrics: BacktestMetrics | null
}

/**
 * 月度收益表格组件
 *
 * 展示年度 x 月份的收益矩阵
 * 类似 Yahoo Finance 的月度收益展示
 */
export default function MonthlyReturnsTable({ metrics }: MonthlyReturnsTableProps) {
  if (!metrics?.monthly?.monthly_returns) {
    return (
      <div className="card p-4">
        <p className="text-gray-500 text-center">暂无月度数据</p>
      </div>
    )
  }

  const { monthly_returns, best_month, worst_month, positive_months, negative_months } = metrics.monthly

  // 解析月度收益数据
  const monthlyData: Record<number, Record<number, number>> = {}
  const years: number[] = []

  Object.entries(monthly_returns).forEach(([key, value]) => {
    const [year, month] = key.split('-').map(Number)
    if (!monthlyData[year]) {
      monthlyData[year] = {}
      years.push(year)
    }
    monthlyData[year][month] = value
  })

  years.sort()

  // 月份表头
  const months = [
    { key: 1, name: '1月' },
    { key: 2, name: '2月' },
    { key: 3, name: '3月' },
    { key: 4, name: '4月' },
    { key: 5, name: '5月' },
    { key: 6, name: '6月' },
    { key: 7, name: '7月' },
    { key: 8, name: '8月' },
    { key: 9, name: '9月' },
    { key: 10, name: '10月' },
    { key: 11, name: '11月' },
    { key: 12, name: '12月' },
  ]

  const getCellColor = (value: number | undefined): string => {
    if (value === undefined) return 'bg-gray-50 text-gray-400'
    if (value > 10) return 'bg-red-600 text-white'
    if (value > 5) return 'bg-red-400 text-white'
    if (value > 0) return 'bg-red-100 text-red-800'
    if (value > -5) return 'bg-green-100 text-green-800'
    if (value > -10) return 'bg-green-400 text-white'
    return 'bg-green-600 text-white'
  }

  const getCellTooltip = (year: number, month: number, value: number | undefined): string => {
    if (value === undefined) return `${year}年${month}月: 无数据`
    return `${year}年${month}月: ${value > 0 ? '+' : ''}${value.toFixed(2)}%`
  }

  // 计算年度收益
  const getYearlyReturn = (year: number): number => {
    const yearData = monthlyData[year]
    if (!yearData) return 0

    // 使用复利计算年度收益
    let totalReturn = 1
    Object.values(yearData).forEach((monthlyReturn) => {
      totalReturn *= (1 + monthlyReturn / 100)
    })
    return (totalReturn - 1) * 100
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-base font-semibold">月度收益 (%)</h3>
        <div className="flex items-center gap-4 text-xs">
          <div className="flex items-center gap-1">
            <span className="w-3 h-3 bg-red-600 rounded"></span>
            <span>大涨 &gt;10%</span>
          </div>
          <div className="flex items-center gap-1">
            <span className="w-3 h-3 bg-red-400 rounded"></span>
            <span>上涨 5-10%</span>
          </div>
          <div className="flex items-center gap-1">
            <span className="w-3 h-3 bg-green-400 rounded"></span>
            <span>下跌 5-10%</span>
          </div>
          <div className="flex items-center gap-1">
            <span className="w-3 h-3 bg-green-600 rounded"></span>
            <span>大跌 &gt;10%</span>
          </div>
        </div>
      </div>

      {/* 统计摘要 */}
      <div className="grid grid-cols-4 gap-4 mb-4 p-3 bg-gray-50 rounded-lg">
        <div className="text-center">
          <p className="text-xs text-gray-500">最佳月度</p>
          <p className={clsx('text-lg font-bold', best_month >= 0 ? 'text-red-600' : 'text-green-600')}>
            {best_month > 0 ? '+' : ''}{best_month.toFixed(2)}%
          </p>
        </div>
        <div className="text-center">
          <p className="text-xs text-gray-500">最差月度</p>
          <p className={clsx('text-lg font-bold', worst_month >= 0 ? 'text-red-600' : 'text-green-600')}>
            {worst_month > 0 ? '+' : ''}{worst_month.toFixed(2)}%
          </p>
        </div>
        <div className="text-center">
          <p className="text-xs text-gray-500">盈利月数</p>
          <p className="text-lg font-bold text-red-600">{positive_months}</p>
        </div>
        <div className="text-center">
          <p className="text-xs text-gray-500">亏损月数</p>
          <p className="text-lg font-bold text-green-600">{negative_months}</p>
        </div>
      </div>

      {/* 月度收益表格 */}
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-200">
              <th className="text-left py-2 px-2 font-medium text-gray-600 sticky left-0 bg-white">年份</th>
              {months.map((m) => (
                <th key={m.key} className="text-center py-2 px-1 font-medium text-gray-600 min-w-[3rem]">
                  {m.name}
                </th>
              ))}
              <th className="text-center py-2 px-2 font-medium text-gray-600 bg-gray-50">年度</th>
            </tr>
          </thead>
          <tbody>
            {years.map((year) => (
              <tr key={year} className="border-b border-gray-100 hover:bg-gray-50">
                <td className="py-2 px-2 font-medium text-gray-700 sticky left-0 bg-white">{year}</td>
                {months.map((m) => {
                  const value = monthlyData[year]?.[m.key]
                  return (
                    <td
                      key={m.key}
                      className={clsx(
                        'py-2 px-1 text-center font-medium transition-colors',
                        getCellColor(value)
                      )}
                      title={getCellTooltip(year, m.key, value)}
                    >
                      {value !== undefined ? `${value > 0 ? '+' : ''}${value.toFixed(1)}` : '-'}
                    </td>
                  )
                })}
                <td className={clsx(
                  'py-2 px-2 text-center font-bold bg-gray-50',
                  getYearlyReturn(year) >= 0 ? 'text-red-600' : 'text-green-600'
                )}>
                  {getYearlyReturn(year) > 0 ? '+' : ''}{getYearlyReturn(year).toFixed(1)}%
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
