import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { stockApi, strategyApi, backtestApi } from '@/services/api'
import type { StrategyInfo, BacktestResponse, StockBasic } from '@/types'
import clsx from 'clsx'

export default function BacktestCenter() {

  // Form state
  const [tsCode, setTsCode] = useState('')
  const [strategyName, setStrategyName] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [initialCash, setInitialCash] = useState('1000000')
  const [parameters, setParameters] = useState<Record<string, string | number>>({})

  // Search state
  const [searchKeyword, setSearchKeyword] = useState('')
  const [showSearchResults, setShowSearchResults] = useState(false)

  // Selected strategy
  const [selectedStrategy, setSelectedStrategy] = useState<StrategyInfo | null>(null)

  // Fetch strategies
  const { data: strategies } = useQuery({
    queryKey: ['strategies'],
    queryFn: () => strategyApi.getList(),
  })

  // Search stocks
  const { data: searchResults, refetch: searchStocks } = useQuery({
    queryKey: ['stockSearch', searchKeyword],
    queryFn: () => stockApi.search(searchKeyword, 5),
    enabled: false,
  })

  // Run backtest mutation
  const backtestMutation = useMutation({
    mutationFn: () => backtestApi.run({
      ts_code: tsCode,
      strategy_name: strategyName,
      start_date: startDate,
      end_date: endDate,
      initial_cash: initialCash,
      parameters,
    }),
    onSuccess: (data: BacktestResponse) => {
      if (data.success && data.report) {
        // Navigate to report page or show result
        alert('回测完成！总收益: ' + data.report.total_return)
      } else {
        alert('回测失败: ' + data.message)
      }
    },
    onError: (error: Error) => {
      alert('回测出错: ' + error.message)
    },
  })

  // Handle strategy selection
  const handleStrategySelect = (strategy: StrategyInfo) => {
    setStrategyName(strategy.name)
    setSelectedStrategy(strategy)
    // Set default parameters
    const defaultParams: Record<string, string | number> = {}
    strategy.parameters.forEach((p) => {
      defaultParams[p.name] = p.default
    })
    setParameters(defaultParams)
  }

  // Handle parameter change
  const handleParamChange = (name: string, value: string | number) => {
    setParameters((prev) => ({ ...prev, [name]: value }))
  }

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
  const isFormValid = tsCode && strategyName && startDate && endDate

  return (
    <div className="space-y-4 sm:space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-xl sm:text-2xl font-bold text-gray-900">回测中心</h1>
        <p className="text-gray-500 mt-1 text-sm sm:text-base">运行策略回测，分析历史表现</p>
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
            <h3 className="text-base sm:text-lg font-semibold mb-4">选择策略</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3 sm:gap-4">
              {strategies?.strategies.map((strategy) => (
                <button
                  key={strategy.name}
                  onClick={() => handleStrategySelect(strategy)}
                  className={clsx(
                    'p-4 border rounded-lg text-left transition-colors',
                    strategyName === strategy.name
                      ? 'border-primary-500 bg-primary-50'
                      : 'border-gray-200 hover:border-gray-300'
                  )}
                >
                  <h4 className="font-medium">{strategy.display_name}</h4>
                  <p className="text-sm text-gray-500 mt-1">{strategy.description}</p>
                </button>
              ))}
            </div>
          </div>

          {/* Strategy Parameters */}
          {selectedStrategy && selectedStrategy.parameters.length > 0 && (
            <div className="card">
              <h3 className="text-base sm:text-lg font-semibold mb-4">策略参数</h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3 sm:gap-4">
                {selectedStrategy.parameters.map((param) => (
                  <div key={param.name}>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      {param.description}
                    </label>
                    <input
                      type={param.type === 'int' ? 'number' : param.type === 'float' ? 'number' : 'text'}
                      value={parameters[param.name] || param.default}
                      onChange={(e) => handleParamChange(
                        param.name,
                        param.type === 'int' ? parseInt(e.target.value) : param.type === 'float' ? parseFloat(e.target.value) : e.target.value
                      )}
                      min={param.min_value}
                      max={param.max_value}
                      step={param.type === 'float' ? '0.01' : '1'}
                      className="input"
                    />
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Date Range */}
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
            {backtestMutation.isPending ? '回测运行中...' : '开始回测'}
          </button>
        </div>

        {/* Right: History */}
        <div className="space-y-4 sm:space-y-6">
          <BacktestHistory />
        </div>
      </div>
    </div>
  )
}

function BacktestHistory() {
  const { data: history, isLoading } = useQuery({
    queryKey: ['backtestHistory'],
    queryFn: () => backtestApi.getHistory(10),
  })

  return (
    <div className="card">
      <h3 className="text-base sm:text-lg font-semibold mb-4">回测历史</h3>
      {isLoading ? (
        <div className="text-center py-4 text-gray-500 text-sm">加载中...</div>
      ) : history && history.items.length > 0 ? (
        <div className="space-y-3">
          {history.items.map((item) => (
            <div
              key={item.id}
              className="p-3 bg-gray-50 rounded-lg"
            >
              <div className="flex justify-between items-start">
                <div className="min-w-0 flex-1 mr-2">
                  <p className="font-medium text-sm sm:text-base truncate">{item.ts_code}</p>
                  <p className="text-xs sm:text-sm text-gray-500 truncate">{item.strategy_name}</p>
                </div>
                <span className={clsx(
                  'font-medium text-xs sm:text-sm whitespace-nowrap',
                  parseFloat(item.total_return) >= 0 ? 'text-red-600' : 'text-green-600'
                )}>
                  {item.total_return}
                </span>
              </div>
              <p className="text-xs text-gray-400 mt-2">
                {item.start_date} ~ {item.end_date}
              </p>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-4 text-gray-500 text-sm">暂无回测记录</div>
      )}
    </div>
  )
}