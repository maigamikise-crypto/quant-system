import type { StrategyComparisonItem } from '@/types'
import clsx from 'clsx'

interface StrategyComparisonTableProps {
  data: StrategyComparisonItem[]
}

export default function StrategyComparisonTable({
  data,
}: StrategyComparisonTableProps) {
  if (!data || data.length === 0) {
    return null
  }

  // Find best values for highlighting
  const bestReturn = Math.max(...data.map(s => s.total_return))
  const bestSharpe = Math.max(...data.map(s => s.sharpe_ratio))
  const lowestDrawdown = Math.min(...data.map(s => s.max_drawdown))
  const bestWinRate = Math.max(...data.map(s => s.win_rate))

  const formatPercent = (value: number) => {
    const sign = value >= 0 ? '+' : ''
    return `${sign}${(value * 100).toFixed(2)}%`
  }

  const formatNumber = (value: number, decimals: number = 2) => {
    return value.toFixed(decimals)
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b bg-gray-50">
            <th className="px-3 py-2 text-left font-medium text-gray-700">策略</th>
            <th className="px-3 py-2 text-right font-medium text-gray-700">总收益率</th>
            <th className="px-3 py-2 text-right font-medium text-gray-700">年化收益</th>
            <th className="px-3 py-2 text-right font-medium text-gray-700">最大回撤</th>
            <th className="px-3 py-2 text-right font-medium text-gray-700">夏普比率</th>
            <th className="px-3 py-2 text-right font-medium text-gray-700">胜率</th>
            <th className="px-3 py-2 text-right font-medium text-gray-700">交易次数</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item) => (
            <tr key={item.strategy} className="border-b hover:bg-gray-50">
              <td className="px-3 py-2 font-medium">{item.strategy}</td>
              <td
                className={clsx(
                  'px-3 py-2 text-right',
                  item.total_return === bestReturn ? 'text-green-600 font-medium' : '',
                  item.total_return >= 0 ? 'text-red-600' : 'text-green-600'
                )}
              >
                {formatPercent(item.total_return)}
              </td>
              <td className="px-3 py-2 text-right">
                {formatPercent(item.annual_return)}
              </td>
              <td
                className={clsx(
                  'px-3 py-2 text-right',
                  item.max_drawdown === lowestDrawdown ? 'text-green-600 font-medium' : ''
                )}
              >
                {formatPercent(item.max_drawdown)}
              </td>
              <td
                className={clsx(
                  'px-3 py-2 text-right',
                  item.sharpe_ratio === bestSharpe ? 'text-green-600 font-medium' : ''
                )}
              >
                {formatNumber(item.sharpe_ratio)}
              </td>
              <td
                className={clsx(
                  'px-3 py-2 text-right',
                  item.win_rate === bestWinRate ? 'text-green-600 font-medium' : ''
                )}
              >
                {formatPercent(item.win_rate)}
              </td>
              <td className="px-3 py-2 text-right">
                {item.total_trades}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
