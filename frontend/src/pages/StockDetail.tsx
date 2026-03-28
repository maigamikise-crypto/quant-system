import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { stockApi } from '@/services/api'
import KLineChart from '@/components/charts/KLineChart'
import IndicatorSelector from '@/components/charts/IndicatorSelector'

export default function StockDetail() {
  const { code } = useParams<{ code: string }>()
  const [dateRange, setDateRange] = useState<'1m' | '3m' | '6m' | '1y' | 'all'>('3m')
  const [selectedIndicators, setSelectedIndicators] = useState<string[]>(['MA5', 'MA10', 'MA20'])

  // Calculate date range
  const getDateRange = () => {
    const end = new Date()
    const start = new Date()
    switch (dateRange) {
      case '1m':
        start.setMonth(start.getMonth() - 1)
        break
      case '3m':
        start.setMonth(start.getMonth() - 3)
        break
      case '6m':
        start.setMonth(start.getMonth() - 6)
        break
      case '1y':
        start.setFullYear(start.getFullYear() - 1)
        break
      case 'all':
        return { start: undefined, end: undefined }
    }
    return {
      start: start.toISOString().split('T')[0],
      end: end.toISOString().split('T')[0],
    }
  }

  const dates = getDateRange()

  const { data: stock, isLoading: stockLoading } = useQuery({
    queryKey: ['stock', code],
    queryFn: () => stockApi.getDetail(code!),
    enabled: !!code,
  })

  const { data: klineData, isLoading: klineLoading } = useQuery({
    queryKey: ['kline-indicators', code, dates.start, dates.end, selectedIndicators.join(',')],
    queryFn: () => stockApi.getKlineWithIndicators(code!, dates.start, dates.end, selectedIndicators),
    enabled: !!code,
  })

  const isLoading = stockLoading || klineLoading

  // Calculate latest price changes
  const latestKline = klineData?.items[klineData.items.length - 1]

  return (
    <div className="space-y-4 sm:space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3">
        <div>
          {stock && (
            <>
              <h1 className="text-2xl font-bold text-gray-900">{stock.name}</h1>
              <p className="text-gray-500 mt-1">{stock.ts_code} | {stock.industry} | {stock.area}</p>
            </>
          )}
        </div>
        <div className="flex items-center space-x-2">
          {(['1m', '3m', '6m', '1y', 'all'] as const).map((range) => (
            <button
              key={range}
              onClick={() => setDateRange(range)}
              className={`px-3 py-1 text-sm rounded ${
                dateRange === range
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              {range === '1m' ? '1月' : range === '3m' ? '3月' : range === '6m' ? '6月' : range === '1y' ? '1年' : '全部'}
            </button>
          ))}
        </div>
      </div>

      {/* Price Info */}
      {latestKline && (
        <div className="card">
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3 sm:gap-4">
            <div>
              <p className="text-sm text-gray-500">最新价</p>
              <p className={`text-xl font-bold ${Number(latestKline.pct_chg || 0) >= 0 ? 'text-red-600' : 'text-green-600'}`}>
                {latestKline.close?.toFixed(2)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">涨跌幅</p>
              <p className={`text-xl font-bold ${Number(latestKline.pct_chg || 0) >= 0 ? 'text-red-600' : 'text-green-600'}`}>
                {Number(latestKline.pct_chg || 0).toFixed(2)}%
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">开盘价</p>
              <p className="text-lg font-medium">{latestKline.open?.toFixed(2)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">最高价</p>
              <p className="text-lg font-medium text-red-600">{latestKline.high?.toFixed(2)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">最低价</p>
              <p className="text-lg font-medium text-green-600">{latestKline.low?.toFixed(2)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">成交量</p>
              <p className="text-lg font-medium">{((latestKline.volume || 0) / 10000).toFixed(0)}万手</p>
            </div>
          </div>
        </div>
      )}

      {/* K-Line Chart with Indicator Selector */}
      <div className="card">
        <div className="flex flex-col lg:flex-row gap-4">
          {/* Chart */}
          <div className="flex-1">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">K线图</h2>
            </div>

            {isLoading ? (
              <div className="text-center py-12">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
                <p className="mt-2 text-gray-500">加载中...</p>
              </div>
            ) : klineData && klineData.items.length > 0 ? (
              <KLineChart
                data={klineData.items as any}
                height={450}
                selectedIndicators={selectedIndicators}
              />
            ) : (
              <div className="text-center py-12 text-gray-500">暂无数据</div>
            )}
          </div>

          {/* Indicator Selector - Desktop */}
          <div className="hidden lg:block w-48 shrink-0">
            <IndicatorSelector
              selected={selectedIndicators}
              onChange={setSelectedIndicators}
            />
          </div>
        </div>

        {/* Indicator Selector - Mobile */}
        <div className="lg:hidden mt-4">
          <IndicatorSelector
            selected={selectedIndicators}
            onChange={setSelectedIndicators}
          />
        </div>
      </div>

      {/* Stock Info */}
      {stock && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">公司信息</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-sm text-gray-500">股票代码</p>
              <p className="font-medium">{stock.ts_code}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">市场</p>
              <p className="font-medium">{stock.market}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">行业</p>
              <p className="font-medium">{stock.industry || '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">地域</p>
              <p className="font-medium">{stock.area || '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">上市日期</p>
              <p className="font-medium">{stock.list_date || '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">沪深港通</p>
              <p className="font-medium">{stock.is_hs === 'S' ? '沪股通' : stock.is_hs === 'H' ? '深股通' : '-'}</p>
            </div>
          </div>
        </div>
      )}

      {/* Data Table */}
      {klineData && klineData.items.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">历史数据</h3>
          <div className="overflow-x-auto">
            <table className="data-table">
              <thead>
                <tr>
                  <th>日期</th>
                  <th>开盘</th>
                  <th>最高</th>
                  <th>最低</th>
                  <th>收盘</th>
                  <th>涨跌幅</th>
                  <th>成交量</th>
                </tr>
              </thead>
              <tbody>
                {klineData.items.slice(-20).reverse().map((item: any) => (
                  <tr key={item.trade_date}>
                    <td>{item.trade_date}</td>
                    <td>{item.open?.toFixed(2)}</td>
                    <td className="text-red-600">{item.high?.toFixed(2)}</td>
                    <td className="text-green-600">{item.low?.toFixed(2)}</td>
                    <td>{item.close?.toFixed(2)}</td>
                    <td className={Number(item.pct_chg || 0) >= 0 ? 'text-red-600' : 'text-green-600'}>
                      {Number(item.pct_chg || 0).toFixed(2)}%
                    </td>
                    <td>{((item.volume || 0) / 10000).toFixed(0)}万</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}