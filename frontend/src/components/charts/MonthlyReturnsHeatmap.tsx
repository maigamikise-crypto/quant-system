import type { MonthlyReturn } from '@/types'
import clsx from 'clsx'

interface MonthlyReturnsHeatmapProps {
  data: MonthlyReturn[]
  height?: number
}

const MONTH_NAMES = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']

export default function MonthlyReturnsHeatmap({
  data,
  height = 280,
}: MonthlyReturnsHeatmapProps) {
  if (!data || data.length === 0) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400" style={{ height }}>
        暂无月度收益数据
      </div>
    )
  }

  // 获取所有年份
  const years = Array.from(new Set(data.map((d) => d.year))).sort()

  // 构建数据矩阵
  const matrix: Map<number, Map<number, number>> = new Map()
  years.forEach((year) => {
    matrix.set(year, new Map())
  })

  data.forEach((item) => {
    const yearMap = matrix.get(item.year)
    if (yearMap) {
      yearMap.set(item.month, item.return_rate)
    }
  })

  // 计算每行年均值
  const yearAverages: Map<number, number> = new Map()
  years.forEach((year) => {
    const yearMap = matrix.get(year)
    if (yearMap) {
      let sum = 0
      let count = 0
      yearMap.forEach((value) => {
        if (value !== 0) {
          sum += value
          count++
        }
      })
      yearAverages.set(year, count > 0 ? sum / count : 0)
    }
  })

  // 计算每月均值
  const monthAverages: number[] = []
  for (let month = 1; month <= 12; month++) {
    let sum = 0
    let count = 0
    years.forEach((year) => {
      const yearMap = matrix.get(year)
      if (yearMap) {
        const value = yearMap.get(month)
        if (value !== undefined && value !== 0) {
          sum += value
          count++
        }
      }
    })
    monthAverages.push(count > 0 ? sum / count : 0)
  }

  // 获取最大绝对值用于颜色计算
  const allValues = data.map((d) => d.return_rate)
  const maxAbs = Math.max(...allValues.map(Math.abs), 5) // 至少5%作为基准

  // 获取单元格背景色
  const getCellColor = (value: number): string => {
    if (value === 0) return 'bg-gray-50'

    const intensity = Math.min(Math.abs(value) / maxAbs, 1)
    const alpha = Math.max(0.1, intensity * 0.9)

    if (value > 0) {
      // 上涨红色（A股习惯）
      return `rgba(239, 68, 68, ${alpha})`
    } else {
      // 下跌绿色（A股习惯）
      return `rgba(34, 197, 94, ${alpha})`
    }
  }

  const getTextColor = (value: number): string => {
    if (value === 0) return 'text-gray-400'
    const intensity = Math.min(Math.abs(value) / maxAbs, 1)
    return intensity > 0.5 ? 'text-white' : value > 0 ? 'text-red-700' : 'text-green-700'
  }

  return (
    <div className="w-full">
      <div className="text-sm font-medium text-gray-700 mb-3">月度收益热力图</div>
      <div className="overflow-x-auto">
        <table className="w-full text-xs">
          <thead>
            <tr>
              <th className="px-2 py-1.5 text-left text-gray-500 font-medium">年份</th>
              {MONTH_NAMES.map((name) => (
                <th key={name} className="px-1 py-1.5 text-center text-gray-500 font-medium min-w-[50px]">
                  {name}
                </th>
              ))}
              <th className="px-2 py-1.5 text-center text-gray-500 font-medium">年均</th>
            </tr>
          </thead>
          <tbody>
            {years.map((year) => {
              const yearMap = matrix.get(year)
              const yearAvg = yearAverages.get(year) || 0

              return (
                <tr key={year}>
                  <td className="px-2 py-1.5 font-medium text-gray-700">{year}</td>
                  {Array.from({ length: 12 }, (_, i) => i + 1).map((month) => {
                    const value = yearMap?.get(month) ?? 0
                    return (
                      <td
                        key={month}
                        className="px-1 py-1.5 text-center"
                        style={{ backgroundColor: getCellColor(value) }}
                      >
                        <span className={clsx('font-medium', getTextColor(value))}>
                          {value !== 0 ? `${value >= 0 ? '+' : ''}${value.toFixed(1)}%` : '-'}
                        </span>
                      </td>
                    )
                  })}
                  <td
                    className="px-2 py-1.5 text-center font-medium"
                    style={{ backgroundColor: getCellColor(yearAvg) }}
                  >
                    <span className={getTextColor(yearAvg)}>
                      {yearAvg >= 0 ? '+' : ''}
                      {yearAvg.toFixed(1)}%
                    </span>
                  </td>
                </tr>
              )
            })}
            {/* 月均行 */}
            <tr className="border-t border-gray-200">
              <td className="px-2 py-1.5 font-medium text-gray-700">月均</td>
              {monthAverages.map((avg, index) => (
                <td
                  key={index}
                  className="px-1 py-1.5 text-center font-medium"
                  style={{ backgroundColor: getCellColor(avg) }}
                >
                  <span className={getTextColor(avg)}>
                    {avg >= 0 ? '+' : ''}
                    {avg.toFixed(1)}%
                  </span>
                </td>
              ))}
              <td className="px-2 py-1.5 text-center text-gray-400">-</td>
            </tr>
          </tbody>
        </table>
      </div>

      {/* 图例 */}
      <div className="flex items-center justify-center gap-4 mt-3 text-xs text-gray-500">
        <div className="flex items-center gap-1">
          <div className="w-4 h-4 bg-red-500/80 rounded"></div>
          <span>上涨</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-4 h-4 bg-gray-50 border border-gray-200 rounded"></div>
          <span>无数据</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-4 h-4 bg-green-500/80 rounded"></div>
          <span>下跌</span>
        </div>
      </div>
    </div>
  )
}
