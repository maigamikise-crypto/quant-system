import { useState, useEffect, useCallback } from 'react'
import { factorApi } from '@/services/api'
import type {
  Factor,
  ICAnalysisResponse,
  QuantileReturns,
  CorrelationResponse,
  FactorBacktestResponse,
} from '@/types'
import { ICChart } from '@/components/factors/ICChart'
import { QuantileReturnsChart } from '@/components/factors/QuantileReturnsChart'
import { CorrelationHeatmap } from '@/components/factors/CorrelationHeatmap'
import { FactorStatsCard } from '@/components/factors/FactorStatsCard'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/common/Card'
import { Button } from '@/components/common/Button'
import {
  BarChart3,
  TrendingUp,
  Activity,
  PieChart,
  Loader2,
  AlertCircle,
} from 'lucide-react'
import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

// Utility
function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

// 获取默认日期范围（最近一年）
const getDefaultDateRange = () => {
  const end = new Date()
  const start = new Date()
  start.setFullYear(start.getFullYear() - 1)
  return {
    start: start.toISOString().split('T')[0],
    end: end.toISOString().split('T')[0],
  }
}

// Tab Button Component
const TabButton = ({
  active,
  onClick,
  icon: Icon,
  label,
}: {
  active: boolean
  onClick: () => void
  icon: React.ElementType
  label: string
}) => (
  <button
    onClick={onClick}
    className={cn(
      'flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all',
      active
        ? 'bg-indigo-600 text-white shadow-md'
        : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
    )}
  >
    <Icon className="w-4 h-4" />
    {label}
  </button>
)

// Factor List Item
const FactorListItem = ({
  factor,
  selected,
  onClick,
}: {
  factor: Factor
  selected: boolean
  onClick: () => void
}) => (
  <button
    onClick={onClick}
    className={cn(
      'w-full text-left p-3 rounded-lg transition-all border',
      selected
        ? 'bg-indigo-50 border-indigo-200 ring-1 ring-indigo-200'
        : 'bg-white border-slate-200 hover:border-indigo-200 hover:bg-slate-50'
    )}
  >
    <div className="flex items-center justify-between">
      <div>
        <div className="font-medium text-slate-900">{factor.name}</div>
        <div className="text-xs text-slate-500 mt-0.5">{factor.description}</div>
      </div>
      <span
        className={cn(
          'px-2 py-0.5 text-xs rounded-full',
          factor.category === 'technical'
            ? 'bg-blue-100 text-blue-700'
            : 'bg-green-100 text-green-700'
        )}
      >
        {factor.category === 'technical' ? '技术' : '基本面'}
      </span>
    </div>
  </button>
)

const FactorResearch = () => {
  // State
  const [factors, setFactors] = useState<Factor[]>([])
  const [selectedFactor, setSelectedFactor] = useState<Factor | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Analysis state
  const [icResult, setIcResult] = useState<ICAnalysisResponse | null>(null)
  const [quantileReturns, setQuantileReturns] = useState<QuantileReturns | null>(null)
  const [backtestResult, setBacktestResult] = useState<FactorBacktestResponse | null>(null)
  const [correlationResult, setCorrelationResult] = useState<CorrelationResponse | null>(null)

  // Date range
  const defaultDates = getDefaultDateRange()
  const [startDate, setStartDate] = useState(defaultDates.start)
  const [endDate, setEndDate] = useState(defaultDates.end)

  // Active tab
  const [activeTab, setActiveTab] = useState<'ic' | 'backtest' | 'correlation'>('ic')

  // Load factors on mount
  useEffect(() => {
    loadFactors()
  }, [])

  // Load correlation when factors are loaded
  useEffect(() => {
    if (factors.length >= 2) {
      loadCorrelation()
    }
  }, [factors, startDate, endDate])

  const loadFactors = async () => {
    try {
      const response = await factorApi.getFactorList()
      setFactors(response.factors)
      if (response.factors.length > 0) {
        setSelectedFactor(response.factors[0])
      }
    } catch (err) {
      setError('加载因子列表失败')
    }
  }

  const loadCorrelation = async () => {
    try {
      const factorIds = factors.slice(0, 5).map((f) => f.id)
      const params: Record<string, Record<string, any>> = {}
      factorIds.forEach((id) => {
        params[id] = {}
      })

      const response = await factorApi.getCorrelation(factorIds, params, startDate, endDate)
      setCorrelationResult(response)
    } catch (err) {
      console.error('加载相关性分析失败:', err)
    }
  }

  const runAnalysis = useCallback(async () => {
    if (!selectedFactor) return

    setLoading(true)
    setError(null)

    try {
      // Run IC analysis
      const icResponse = await factorApi.icAnalysis(
        selectedFactor.id,
        {},
        startDate,
        endDate
      )
      setIcResult(icResponse)

      // Load quantile returns
      const quantileResponse = await factorApi.getQuantileReturns(
        selectedFactor.id,
        startDate,
        endDate
      )
      setQuantileReturns(quantileResponse)

      // Run backtest
      const backtestResponse = await factorApi.runBacktest(
        selectedFactor.id,
        {},
        startDate,
        endDate
      )
      setBacktestResult(backtestResponse)
    } catch (err) {
      setError('分析失败: ' + (err as Error).message)
    } finally {
      setLoading(false)
    }
  }, [selectedFactor, startDate, endDate])

  // Run analysis when factor or dates change
  useEffect(() => {
    if (selectedFactor) {
      runAnalysis()
    }
  }, [selectedFactor, runAnalysis])

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900">因子研究</h1>
        <p className="text-slate-500 mt-1">IC/IR 分析、分位数回测、相关性研究</p>
      </div>

      {error && (
        <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-center gap-2 text-red-700">
          <AlertCircle className="w-5 h-5" />
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Left Sidebar */}
        <div className="space-y-4">
          {/* Factor List */}
          <Card>
            <CardHeader>
              <CardTitle>因子列表</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {factors.map((factor) => (
                  <FactorListItem
                    key={factor.id}
                    factor={factor}
                    selected={selectedFactor?.id === factor.id}
                    onClick={() => setSelectedFactor(factor)}
                  />
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Date Range */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">分析区间</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div>
                  <label className="text-sm text-slate-500">开始日期</label>
                  <input
                    type="date"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                    className="w-full mt-1 px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                </div>
                <div>
                  <label className="text-sm text-slate-500">结束日期</label>
                  <input
                    type="date"
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                    className="w-full mt-1 px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                </div>
                <Button
                  onClick={runAnalysis}
                  disabled={loading || !selectedFactor}
                  className="w-full"
                >
                  {loading ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      分析中...
                    </>
                  ) : (
                    <>
                      <Activity className="w-4 h-4 mr-2" />
                      重新分析
                    </>
                  )}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Main Content */}
        <div className="lg:col-span-3 space-y-4">
          {selectedFactor ? (
            <>
              {/* Factor Info */}
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h2 className="text-xl font-bold text-slate-900">{selectedFactor.name}</h2>
                      <p className="text-slate-500 mt-1">{selectedFactor.description}</p>
                    </div>
                    <span
                      className={cn(
                        'px-3 py-1 text-sm rounded-full',
                        selectedFactor.category === 'technical'
                          ? 'bg-blue-100 text-blue-700'
                          : 'bg-green-100 text-green-700'
                      )}
                    >
                      {selectedFactor.category === 'technical' ? '技术因子' : '基本面因子'}
                    </span>
                  </div>
                </CardContent>
              </Card>

              {/* Tabs */}
              <div className="flex gap-2">
                <TabButton
                  active={activeTab === 'ic'}
                  onClick={() => setActiveTab('ic')}
                  icon={TrendingUp}
                  label="IC/IR 分析"
                />
                <TabButton
                  active={activeTab === 'backtest'}
                  onClick={() => setActiveTab('backtest')}
                  icon={PieChart}
                  label="分位数回测"
                />
                <TabButton
                  active={activeTab === 'correlation'}
                  onClick={() => setActiveTab('correlation')}
                  icon={BarChart3}
                  label="相关性分析"
                />
              </div>

              {/* IC Analysis Tab */}
              {activeTab === 'ic' && (
                <div className="space-y-4">
                  {/* IC Stats */}
                  {icResult && <FactorStatsCard stats={icResult.stats} />}

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {/* IC Chart */}
                    <Card className="md:col-span-2">
                      <CardHeader>
                        <CardTitle>IC 时间序列</CardTitle>
                      </CardHeader>
                      <CardContent>
                        {icResult ? (
                          <ICChart data={icResult.ic_series} />
                        ) : (
                          <div className="h-[300px] flex items-center justify-center">
                            <Loader2 className="w-8 h-8 animate-spin text-slate-400" />
                          </div>
                        )}
                      </CardContent>
                    </Card>

                    {/* Quantile Returns */}
                    <Card>
                      <CardHeader>
                        <CardTitle>分位数累计收益</CardTitle>
                      </CardHeader>
                      <CardContent>
                        {quantileReturns ? (
                          <QuantileReturnsChart data={quantileReturns.quantile_cumulative} />
                        ) : (
                          <div className="h-[300px] flex items-center justify-center">
                            <Loader2 className="w-8 h-8 animate-spin text-slate-400" />
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  </div>
                </div>
              )}

              {/* Backtest Tab */}
              {activeTab === 'backtest' && (
                <div className="space-y-4">
                  {backtestResult ? (
                    <>
                      {/* Quantile Stats */}
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        {Object.entries(backtestResult.quantiles).map(([name, stats]) => (
                          <Card key={name}>
                            <CardHeader>
                              <CardTitle>{name} 组</CardTitle>
                            </CardHeader>
                            <CardContent className="space-y-2">
                              <div className="flex justify-between">
                                <span className="text-slate-500">总收益</span>
                                <span
                                  className={cn(
                                    stats.total_return >= 0 ? 'text-green-600' : 'text-red-600'
                                  )}
                                >
                                  {(stats.total_return * 100).toFixed(2)}%
                                </span>
                              </div>
                              <div className="flex justify-between">
                                <span className="text-slate-500">年化收益</span>
                                <span>{(stats.annual_return * 100).toFixed(2)}%</span>
                              </div>
                              <div className="flex justify-between">
                                <span className="text-slate-500">夏普比率</span>
                                <span>{stats.sharpe_ratio.toFixed(2)}</span>
                              </div>
                              <div className="flex justify-between">
                                <span className="text-slate-500">最大回撤</span>
                                <span className="text-red-600">
                                  {(stats.max_drawdown * 100).toFixed(2)}%
                                </span>
                              </div>
                            </CardContent>
                          </Card>
                        ))}

                        {/* Long-Short Stats */}
                        {backtestResult.long_short && (
                          <Card className="bg-indigo-50 border-indigo-200">
                            <CardHeader>
                              <CardTitle>多空对冲</CardTitle>
                            </CardHeader>
                            <CardContent className="space-y-2">
                              <div className="flex justify-between">
                                <span className="text-slate-500">总收益</span>
                                <span
                                  className={cn(
                                    'font-bold',
                                    backtestResult.long_short.total_return >= 0
                                      ? 'text-green-600'
                                      : 'text-red-600'
                                  )}
                                >
                                  {(backtestResult.long_short.total_return * 100).toFixed(2)}%
                                </span>
                              </div>
                              <div className="flex justify-between">
                                <span className="text-slate-500">年化收益</span>
                                <span>{(backtestResult.long_short.annual_return * 100).toFixed(2)}%</span>
                              </div>
                              <div className="flex justify-between">
                                <span className="text-slate-500">夏普比率</span>
                                <span className="font-bold">
                                  {backtestResult.long_short.sharpe_ratio.toFixed(2)}
                                </span>
                              </div>
                            </CardContent>
                          </Card>
                        )}
                      </div>
                    </>
                  ) : (
                    <div className="flex justify-center p-8">
                      <Loader2 className="w-8 h-8 animate-spin text-slate-400" />
                    </div>
                  )}
                </div>
              )}

              {/* Correlation Tab */}
              {activeTab === 'correlation' && (
                <div className="space-y-4">
                  <Card>
                    <CardHeader>
                      <CardTitle>因子相关性热力图</CardTitle>
                    </CardHeader>
                    <CardContent>
                      {correlationResult ? (
                        <CorrelationHeatmap data={correlationResult.correlation_matrix} />
                      ) : (
                        <div className="h-[400px] flex items-center justify-center">
                          <Loader2 className="w-8 h-8 animate-spin text-slate-400" />
                        </div>
                      )}
                    </CardContent>
                  </Card>

                  {/* High Correlation Pairs */}
                  {correlationResult && correlationResult.high_correlation_pairs.length > 0 && (
                    <Card>
                      <CardHeader>
                        <CardTitle>高相关性因子对</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                          {correlationResult.high_correlation_pairs.map((pair, index) => (
                            <Card key={index} className="bg-slate-50">
                              <CardContent className="p-4">
                                <div className="text-sm text-slate-600">
                                  {pair.factor1} ↔ {pair.factor2}
                                </div>
                                <div
                                  className={cn(
                                    'text-2xl font-bold mt-1',
                                    pair.correlation > 0 ? 'text-green-600' : 'text-red-600'
                                  )}
                                >
                                  {pair.correlation > 0 ? '+' : ''}
                                  {(pair.correlation * 100).toFixed(1)}%
                                </div>
                              </CardContent>
                            </Card>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  )}
                </div>
              )}
            </>
          ) : (
            <Card>
              <CardContent className="p-8 text-center text-slate-500">
                请选择一个因子进行分析
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}

export default FactorResearch
