import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { stockApi, backtestApi } from '@/services/api'
import type { StrategyWeightConfig, PortfolioBacktestResponse, StockBasic, BacktestReport } from '@/types'
import clsx from 'clsx'
import StrategyWeightSelector from '@/components/backtest/StrategyWeightSelector'
import StrategyComparisonTable from '@/components/backtest/StrategyComparisonTable'
import ReturnChart from '@/components/charts/ReturnChart'
import DrawdownChart from '@/components/charts/DrawdownChart'
import RiskMetricsCards from '@/components/backtest/RiskMetricsCards'

export default function PortfolioBacktest() {
  // Form state
  const [tsCode, setTsCode] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [initialCash, setInitialCash] = useState('1000000')
  const [strategies, setStrategies] = useState<StrategyWeightConfig[]>([])
  
  // Search state
  const [searchKeyword, setSearchKeyword] = useState('')
  const [showSearchResults, setShowSearchResults] = useState(false)
  
  // Result state
  const [result, setResult] = useState<PortfolioBacktestResponse | null>(null)

  // Search stocks
  const { data: searchResults, refetch: searchStocks } = useQuery({
    queryKey: ['stockSearch', searchKeyword],
    queryFn: () => stockApi.search(searchKeyword, 5),
    enabled: false,
  })

  // Run portfolio backtest mutation
  const backtestMutation = useMutation({
    mutationFn: () => backtestApi.runPortfolio({
      ts_code: tsCode,
      strategies,
      start_date: startDate,
      end_date: endDate,
      initial_cash: initialCash,
    }),
    onSuccess: (data: PortfolioBacktestResponse) => {
      setResult(data)
      if (!data.success) {
        alert('组合回测失败: ' + data.message)
      }
    },
    onError: (error: Error) => {
      alert('组合回测出错: ' + error.message)
    },
  })

  // Handle search
  const handleSearch = () => {
    if (searchKeyword.length >= 1) {
      setShowSearchResults(true)
      searchStocks()
    }
  }

  // Handle stock selection
  const handleStockSelect = (code: string, name: string) => {
    setTsCode(code)
    setSearchKeyword(`${code} ${name}`)
    setShowSearchResults(false)
  }

  // Validate form
  const totalWeight = strategies.reduce((sum, s) => sum + s.weight, 0)
  const isWeightValid = Math.abs(totalWeight - 1) < 0.01
  const isFormValid = tsCode && strategies.length >= 2 && isWeightValid && startDate && endDate

  return (
    <div className="space-y-4 sm:space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-xl sm:text-2xl font-bold text-gray-900">组合回测</h1>
        <p className="text-gray-500 mt-1 text-sm sm:text-base">多策略组合回测，按权重分配资金</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 sm:gap-6">
        {/* Left: Form */}
        <div className="lg:col-span-2 space-y-4 sm:space-y-6">
          {/* Stock Selection */}
          <div className="card">
            <h3 className="text-base sm:text-lg font-semibold mb-4">选择股票</h3>
            <div className="relative">
              <div className="flex flex-col sm:flex-row gap-2">
                <input
                  type="text"
                  value={searchKeyword}
                  onChange={(e) => {
                    setSearchKeyword(e.target.value)
                    setShowSearchResults(e.target.value.length >= 1)
                  }}
                  placeholder="输入股票代码或名称搜索"
                  className="input flex-1 rounded-r-lg"
                />
                <button
                  onClick={handleSearch}
                  className="btn btn-primary rounded-l-lg sm:rounded-l-none sm:rounded-r-lg"
                >
                  搜索
                </button>
              </div>

              {/* Search Results Dropdown */}
              {showSearchResults && searchResults && (
                <div className="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg">
                  {searchResults.items.length > 0 ? (
                    searchResults.items.map((stock: StockBasic) => (
                      <button
                        key={stock.ts_code}
                        onClick={() => handleStockSelect(stock.ts_code, stock.name || '')}
                        className="w-full px-4 py-2 text-left hover:bg-gray-100 flex justify-between"
                      >
                        <span className="font-medium">{stock.ts_code}</span>
                        <span className="text-gray-500">{stock.name}</span>
                      </button>
                    ))
                  ) : (
                    <div className="px-4 py-2 text-gray-500">未找到结果</div>
                  )}
                </div>
              )}
            </div>

            {tsCode && (
              <div className="mt-2 text-sm text-gray-600">
                已选择: <span className="font-medium">{tsCode}</span>
              </div>
            )}
          </div>

          {/* Strategy Selection */}
          <div className="card">
            <h3 className="text-base sm:text-lg font-semibold mb-4">选择策略 (至少选择2个)</h3>
            <StrategyWeightSelector
              selected={strategies}
              onChange={setStrategies}
            />
          </div>

          {/* Date Range and Initial Cash */}
          <div className="card">
            <h3 className="text-base sm:text-lg font-semibold mb-4">回测设置</h3>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 sm:gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">开始日期</label>
                <input
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="input w-full"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">结束日期</label>
                <input
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="input w-full"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">初始资金</label>
                <input
                  type="number"
                  value={initialCash}
                  onChange={(e) => setInitialCash(e.target.value)}
                  className="input w-full"
                />
              </div>
            </div>
          </div>

          {/* Run Button */}
          <button
            onClick={() => backtestMutation.mutate()}
            disabled={!isFormValid || backtestMutation.isPending}
            className={clsx(
              'w-full py-3 rounded-lg font-medium text-white text-base',
              isFormValid && !backtestMutation.isPending
                ? 'bg-primary-600 hover:bg-primary-700'
                : 'bg-gray-400 cursor-not-allowed'
            )}
          >
            {backtestMutation.isPending ? '组合回测运行中...' : '开始组合回测'}
          </button>
        </div>

        {/* Right: Tips */}
        <div className="space-y-4 sm:space-y-6">
          <div className="card">
            <h3 className="text-base sm:text-lg font-semibold mb-4">使用说明</h3>
            <ul className="space-y-2 text-sm text-gray-600">
              <li className="flex items-start gap-2">
                <span className="text-primary-600">1.</span>
                <span>选择要回测的股票</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-primary-600">2.</span>
                <span>选择至少2个策略并配置权重</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-primary-600">3.</span>
                <span>确保所有策略权重之和为100%</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-primary-600">4.</span>
                <span>设置回测日期范围和初始资金</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-primary-600">5.</span>
                <span>点击开始组合回测</span>
              </li>
            </ul>
          </div>

          {/* Weight Summary */}
          {strategies.length > 0 && (
            <div className="card">
              <h3 className="text-base sm:text-lg font-semibold mb-4">权重分布</h3>
              <div className="space-y-2">
                {strategies.map((s) => (
                  <div key={s.strategy_name} className="flex items-center justify-between text-sm">
                    <span className="text-gray-600">{s.strategy_name}</span>
                    <span className={clsx(
                      'font-medium',
                      s.weight > 0.5 ? 'text-primary-600' : ''
                    )}>
                      {(s.weight * 100).toFixed(1)}%
                    </span>
                  </div>
                ))}
                <div className="pt-2 border-t flex items-center justify-between font-medium">
                  <span>总计</span>
                  <span className={isWeightValid ? 'text-green-600' : 'text-red-600'}>
                    {(totalWeight * 100).toFixed(1)}%
                  </span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Results Section */}
      {result && result.success && result.report && (
        <div className="space-y-4 sm:space-y-6">
          {/* Strategy Comparison */}
          {result.strategy_comparison && result.strategy_comparison.length > 0 && (
            <div className="card">
              <h3 className="text-base sm:text-lg font-semibold mb-4">策略对比</h3>
              <StrategyComparisonTable data={result.strategy_comparison} />
            </div>
          )}

          {/* Portfolio Report */}
          <div className="card">
            <h3 className="text-base sm:text-lg font-semibold mb-4">组合回测报告</h3>
            <BacktestResultDisplay report={result.report} />
          </div>
        </div>
      )}
    </div>
  )
}

// Helper component to display backtest results
function BacktestResultDisplay({ report }: { report: BacktestReport }) {
  const dailyValues = report.daily_values.map(d => ({
    date: d.date,
    value: d.total_value,
    return_rate: d.return_rate,
  }))

  const drawdownData = calculateDrawdown(report.daily_values)

  return (
    <div className="space-y-6">
      {/* Key Metrics */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3">
        <div className="bg-gray-50 rounded-lg p-3">
          <p className="text-xs text-gray-500">总收益率</p>
          <p className={clsx(
            'text-lg font-semibold',
            parseFloat(report.total_return) >= 0 ? 'text-red-600' : 'text-green-600'
          )}>
            {report.total_return}
          </p>
        </div>
        <div className="bg-gray-50 rounded-lg p-3">
          <p className="text-xs text-gray-500">年化收益</p>
          <p className={clsx(
            'text-lg font-semibold',
            parseFloat(report.annual_return) >= 0 ? 'text-red-600' : 'text-green-600'
          )}>
            {report.annual_return}
          </p>
        </div>
        <div className="bg-gray-50 rounded-lg p-3">
          <p className="text-xs text-gray-500">最大回撤</p>
          <p className="text-lg font-semibold text-green-600">{report.max_drawdown}</p>
        </div>
        <div className="bg-gray-50 rounded-lg p-3">
          <p className="text-xs text-gray-500">夏普比率</p>
          <p className="text-lg font-semibold">{report.sharpe_ratio}</p>
        </div>
        <div className="bg-gray-50 rounded-lg p-3">
          <p className="text-xs text-gray-500">胜率</p>
          <p className="text-lg font-semibold">{report.win_rate}</p>
        </div>
      </div>

      {/* Risk Metrics */}
      {report.metrics && (
        <RiskMetricsCards metrics={report.metrics} />
      )}

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card">
          <h4 className="text-sm font-medium text-gray-700 mb-3">收益曲线</h4>
          <ReturnChart data={dailyValues} />
        </div>
        <div className="card">
          <h4 className="text-sm font-medium text-gray-700 mb-3">回撤曲线</h4>
          <DrawdownChart data={drawdownData} />
        </div>
      </div>
    </div>
  )
}

// Helper function to calculate drawdown
function calculateDrawdown(dailyValues: Array<{ date: string; total_value: number }>) {
  const result = []
  let peak = 0

  for (const d of dailyValues) {
    if (d.total_value > peak) {
      peak = d.total_value
    }
    const drawdown = peak > 0 ? (peak - d.total_value) / peak : 0
    result.push({
      date: d.date,
      value: drawdown * 100,
    })
  }

  return result
}
