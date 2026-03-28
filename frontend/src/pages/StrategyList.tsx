import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { strategyApi } from '@/services/api'
import clsx from 'clsx'
import type { StrategyInfo, StrategyParameter } from '@/types'

export default function StrategyList() {
  const [selectedCategory, setSelectedCategory] = useState<string>('all')
  const [selectedStrategy, setSelectedStrategy] = useState<StrategyInfo | null>(null)
  const [showParamModal, setShowParamModal] = useState(false)
  const [paramValues, setParamValues] = useState<Record<string, string | number>>({})

  const { data: strategies, isLoading } = useQuery({
    queryKey: ['strategies', selectedCategory],
    queryFn: () => strategyApi.getList(selectedCategory === 'all' ? undefined : selectedCategory),
  })

  const { data: categoriesData } = useQuery({
    queryKey: ['strategy-categories'],
    queryFn: strategyApi.getCategories,
  })

  const { data: leaderboardData } = useQuery({
    queryKey: ['strategy-leaderboard'],
    queryFn: () => strategyApi.getLeaderboard('avg_return', 'desc', 10),
  })

  const categories = categoriesData?.categories || []
  const leaderboard = leaderboardData?.rankings || []

  const getCategoryColor = (category: string) => {
    switch (category) {
      case 'trend':
        return { bg: 'bg-blue-50', text: 'text-blue-700', border: 'border-blue-200' }
      case 'oscillator':
        return { bg: 'bg-purple-50', text: 'text-purple-700', border: 'border-purple-200' }
      case 'momentum':
        return { bg: 'bg-green-50', text: 'text-green-700', border: 'border-green-200' }
      default:
        return { bg: 'bg-gray-50', text: 'text-gray-700', border: 'border-gray-200' }
    }
  }

  const getCategoryName = (category: string) => {
    const cat = categories.find((c: { id: string; name: string }) => c.id === category)
    return cat?.name || category
  }

  const openParamModal = (strategy: StrategyInfo) => {
    const defaults: Record<string, string | number> = {}
    strategy.parameters.forEach(p => {
      defaults[p.name] = p.default
    })
    setParamValues(defaults)
    setSelectedStrategy(strategy)
    setShowParamModal(true)
  }

  const getStrategyStats = (strategyName: string) => {
    return leaderboard.find(s => s.strategy_name === strategyName)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">策略中心</h1>
          <p className="text-gray-500 mt-1">选择策略进行回测分析</p>
        </div>
        <div className="flex items-center gap-2 text-sm text-gray-500">
          <span className="px-2 py-1 bg-primary-100 text-primary-700 rounded">
            {strategies?.strategies.length || 0} 个策略
          </span>
        </div>
      </div>

      {/* Leaderboard */}
      {leaderboard.length > 0 && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <svg className="w-5 h-5 text-yellow-500" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M5 2a1 1 0 011 1v1h1a1 1 0 010 2H6v1a1 1 0 01-2 0V6H3a1 1 0 010-2h1V3a1 1 0 011-1zm0 10a1 1 0 011 1v1h1a1 1 0 110 2H6v1a1 1 0 11-2 0v-1H3a1 1 0 110-2h1v-1a1 1 0 011-1zM12 2a1 1 0 01.967.744L14.146 7.2 17.5 9.134a1 1 0 010 1.732l-3.354 1.935-1.18 4.455a1 1 0 01-1.933 0L9.854 12.8 6.5 10.866a1 1 0 010-1.732l3.354-1.935 1.18-4.455A1 1 0 0112 2z" clipRule="evenodd" />
              </svg>
              策略排行榜
            </h2>
            <Link
              to="/strategies/leaderboard"
              className="text-sm text-primary-600 hover:text-primary-700 font-medium"
            >
              查看全部 →
            </Link>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {leaderboard.slice(0, 6).map((stat, index) => (
              <div key={stat.strategy_name} className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                <div className={clsx(
                  'w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold',
                  index === 0 ? 'bg-yellow-100 text-yellow-700' :
                  index === 1 ? 'bg-gray-200 text-gray-700' :
                  index === 2 ? 'bg-orange-100 text-orange-700' :
                  'bg-gray-100 text-gray-500'
                )}>
                  {index + 1}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-gray-900 truncate">{stat.display_name || stat.strategy_name}</p>
                  <p className="text-xs text-gray-500">{stat.total_backtests} 次回测</p>
                </div>
                <div className={clsx(
                  'text-sm font-semibold',
                  stat.avg_return >= 0 ? 'text-red-600' : 'text-green-600'
                )}>
                  {stat.avg_return >= 0 ? '+' : ''}{stat.avg_return.toFixed(2)}%
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Category Filter */}
      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => setSelectedCategory('all')}
          className={clsx(
            'px-4 py-2 rounded-lg text-sm font-medium transition-all',
            selectedCategory === 'all'
              ? 'bg-primary-600 text-white shadow-md'
              : 'bg-white text-gray-700 hover:bg-gray-50 border border-gray-200'
          )}
        >
          全部策略
        </button>
        {categories.map((cat: { id: string; name: string; count: number }) => (
          <button
            key={cat.id}
            onClick={() => setSelectedCategory(cat.id)}
            className={clsx(
              'px-4 py-2 rounded-lg text-sm font-medium transition-all',
              selectedCategory === cat.id
                ? 'bg-primary-600 text-white shadow-md'
                : 'bg-white text-gray-700 hover:bg-gray-50 border border-gray-200'
            )}
          >
            {cat.name}
            <span className="ml-1.5 text-xs opacity-70">({cat.count})</span>
          </button>
        ))}
      </div>

      {isLoading ? (
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-2 text-gray-500 text-sm">加载中...</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {strategies?.strategies.map((strategy) => {
            const stats = getStrategyStats(strategy.name)
            const colors = getCategoryColor(strategy.category)

            return (
              <div key={strategy.name} className="card group hover:shadow-lg transition-all duration-200 border border-gray-100">
                {/* Header */}
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900 group-hover:text-primary-600 transition-colors">
                      {strategy.display_name}
                    </h3>
                    <span className={clsx(
                      'inline-block mt-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium border',
                      colors.bg, colors.text, colors.border
                    )}>
                      {getCategoryName(strategy.category)}
                    </span>
                  </div>
                  <div className="w-10 h-10 bg-gradient-to-br from-primary-100 to-primary-200 rounded-xl flex items-center justify-center shadow-sm">
                    <svg className="w-5 h-5 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                    </svg>
                  </div>
                </div>

                {/* Description */}
                <p className="text-sm text-gray-600 mb-4 line-clamp-2">{strategy.description}</p>

                {/* Stats */}
                {stats && (
                  <div className="flex items-center gap-4 mb-4 p-2 bg-gray-50 rounded-lg">
                    <div className="text-center flex-1">
                      <p className="text-xs text-gray-500">回测次数</p>
                      <p className="font-semibold text-gray-900">{stats.total_backtests}</p>
                    </div>
                    <div className="w-px h-8 bg-gray-200"></div>
                    <div className="text-center flex-1">
                      <p className="text-xs text-gray-500">平均收益</p>
                      <p className={clsx('font-semibold', stats.avg_return >= 0 ? 'text-red-600' : 'text-green-600')}>
                        {stats.avg_return >= 0 ? '+' : ''}{stats.avg_return.toFixed(2)}%
                      </p>
                    </div>
                    <div className="w-px h-8 bg-gray-200"></div>
                    <div className="text-center flex-1">
                      <p className="text-xs text-gray-500">最高收益</p>
                      <p className={clsx('font-semibold', stats.best_return >= 0 ? 'text-red-600' : 'text-green-600')}>
                        {stats.best_return >= 0 ? '+' : ''}{stats.best_return.toFixed(2)}%
                      </p>
                    </div>
                  </div>
                )}

                {/* Parameters */}
                <div className="border-t border-gray-100 pt-4 mb-4">
                  <h4 className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-2">参数设置</h4>
                  <div className="space-y-1.5">
                    {strategy.parameters.slice(0, 3).map((param) => (
                      <div key={param.name} className="flex items-center justify-between text-sm">
                        <span className="text-gray-500">{param.description}</span>
                        <span className="font-mono text-gray-700 bg-gray-100 px-1.5 py-0.5 rounded text-xs">
                          {param.default}
                        </span>
                      </div>
                    ))}
                    {strategy.parameters.length > 3 && (
                      <p className="text-xs text-gray-400">+{strategy.parameters.length - 3} 更多参数</p>
                    )}
                  </div>
                </div>

                {/* Actions */}
                <div className="flex gap-2">
                  <button
                    onClick={() => openParamModal(strategy)}
                    className="flex-1 btn btn-primary text-center"
                  >
                    配置并运行
                  </button>
                  <a
                    href={`/backtest?strategy=${strategy.name}`}
                    className="btn bg-gray-100 text-gray-700 hover:bg-gray-200 text-center"
                  >
                    快速回测
                  </a>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* Category Info */}
      <div className="card bg-gradient-to-br from-gray-50 to-white border border-gray-100">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">策略分类说明</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {categories.map((cat: { id: string; name: string; description: string }) => {
            const colors = getCategoryColor(cat.id)
            return (
              <div key={cat.id} className={clsx('p-4 rounded-xl border', colors.bg, colors.border)}>
                <h4 className={clsx('font-semibold mb-2', colors.text)}>
                  {cat.name}
                </h4>
                <p className="text-sm text-gray-600">{cat.description}</p>
              </div>
            )
          })}
        </div>
      </div>

      {/* Parameter Configuration Modal */}
      {showParamModal && selectedStrategy && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-2xl max-w-md w-full max-h-[90vh] overflow-auto">
            <div className="p-6 border-b border-gray-100">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-semibold text-gray-900">{selectedStrategy.display_name}</h2>
                <button
                  onClick={() => setShowParamModal(false)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
              <p className="text-sm text-gray-500 mt-1">{selectedStrategy.description}</p>
            </div>

            <div className="p-6 space-y-4">
              {selectedStrategy.parameters.map((param) => (
                <ParamInput
                  key={param.name}
                  param={param}
                  value={paramValues[param.name]}
                  onChange={(value) => setParamValues(prev => ({ ...prev, [param.name]: value }))}
                />
              ))}
            </div>

            <div className="p-6 border-t border-gray-100 flex gap-3">
              <button
                onClick={() => setShowParamModal(false)}
                className="flex-1 btn bg-gray-100 text-gray-700 hover:bg-gray-200"
              >
                取消
              </button>
              <a
                href={`/backtest?strategy=${selectedStrategy.name}&params=${encodeURIComponent(JSON.stringify(paramValues))}`}
                className="flex-1 btn btn-primary text-center"
              >
                开始回测
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

// Parameter Input Component
function ParamInput({ param, value, onChange }: {
  param: StrategyParameter
  value: string | number
  onChange: (value: string | number) => void
}) {
  const inputId = `param-${param.name}`

  if (param.type === 'int' || param.type === 'float') {
    return (
      <div>
        <label htmlFor={inputId} className="block text-sm font-medium text-gray-700 mb-1">
          {param.description}
        </label>
        <div className="flex items-center gap-2">
          <input
            id={inputId}
            type="number"
            value={value}
            min={param.min_value}
            max={param.max_value}
            onChange={(e) => onChange(param.type === 'int' ? parseInt(e.target.value) : parseFloat(e.target.value))}
            className="flex-1 px-3 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
          />
          <span className="text-xs text-gray-400 whitespace-nowrap">
            {param.min_value} ~ {param.max_value}
          </span>
        </div>
      </div>
    )
  }

  return (
    <div>
      <label htmlFor={inputId} className="block text-sm font-medium text-gray-700 mb-1">
        {param.description}
      </label>
      <input
        id={inputId}
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
      />
    </div>
  )
}