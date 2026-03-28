import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { strategyApi } from '@/services/api'
import type { StrategyInfo, StrategyWeightConfig } from '@/types'
import clsx from 'clsx'

interface StrategyWeightSelectorProps {
  selected: StrategyWeightConfig[]
  onChange: (strategies: StrategyWeightConfig[]) => void
}

export default function StrategyWeightSelector({
  selected,
  onChange,
}: StrategyWeightSelectorProps) {
  const [expandedStrategy, setExpandedStrategy] = useState<string | null>(null)

  // Fetch available strategies
  const { data: strategiesData } = useQuery({
    queryKey: ['strategies'],
    queryFn: () => strategyApi.getList(),
  })

  const strategies = strategiesData?.strategies || []

  // Calculate total weight
  const totalWeight = selected.reduce((sum, s) => sum + s.weight, 0)
  const isWeightValid = Math.abs(totalWeight - 1) < 0.01

  // Auto-normalize weights
  const normalizeWeights = () => {
    if (selected.length === 0) return
    const equalWeight = 1 / selected.length
    onChange(selected.map(s => ({ ...s, weight: equalWeight })))
  }

  // Toggle strategy selection
  const toggleStrategy = (strategyName: string) => {
    const isSelected = selected.some(s => s.strategy_name === strategyName)
    if (isSelected) {
      onChange(selected.filter(s => s.strategy_name !== strategyName))
    } else {
      // Add with default weight
      const strategy = strategies.find(s => s.name === strategyName)
      const defaultParams: Record<string, string | number> = {}
      strategy?.parameters.forEach(p => {
        defaultParams[p.name] = p.default
      })
      onChange([...selected, {
        strategy_name: strategyName,
        weight: 0,
        parameters: defaultParams,
      }])
    }
  }

  // Update weight for a strategy
  const updateWeight = (strategyName: string, weight: number) => {
    onChange(selected.map(s =>
      s.strategy_name === strategyName ? { ...s, weight } : s
    ))
  }

  // Update parameters for a strategy
  const updateParameters = (strategyName: string, params: Record<string, string | number>) => {
    onChange(selected.map(s =>
      s.strategy_name === strategyName ? { ...s, parameters: params } : s
    ))
  }

  // Get selected strategy info
  const getSelectedInfo = (strategyName: string): StrategyInfo | undefined => {
    return strategies.find(s => s.name === strategyName)
  }

  return (
    <div className="space-y-4">
      {/* Available Strategies */}
      <div>
        <h4 className="text-sm font-medium text-gray-700 mb-2">可用策略</h4>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
          {strategies.map((strategy) => {
            const isSelected = selected.some(s => s.strategy_name === strategy.name)
            return (
              <button
                key={strategy.name}
                onClick={() => toggleStrategy(strategy.name)}
                className={clsx(
                  'p-2 border rounded-lg text-left transition-colors text-sm',
                  isSelected
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-200 hover:border-gray-300'
                )}
              >
                <span className="font-medium">{strategy.display_name}</span>
                {isSelected && (
                  <span className="ml-1 text-primary-600">✓</span>
                )}
              </button>
            )
          })}
        </div>
      </div>

      {/* Selected Strategies with Weights */}
      {selected.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h4 className="text-sm font-medium text-gray-700">策略权重配置</h4>
            <div className="flex items-center gap-2">
              <span className={clsx(
                'text-sm',
                isWeightValid ? 'text-green-600' : 'text-red-600'
              )}>
                权重和: {(totalWeight * 100).toFixed(1)}%
              </span>
              <button
                onClick={normalizeWeights}
                className="text-xs text-primary-600 hover:text-primary-700"
              >
                平均分配
              </button>
            </div>
          </div>

          {selected.map((sw) => {
            const info = getSelectedInfo(sw.strategy_name)
            const isExpanded = expandedStrategy === sw.strategy_name

            return (
              <div key={sw.strategy_name} className="border rounded-lg p-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-sm">{info?.display_name || sw.strategy_name}</span>
                    <button
                      onClick={() => setExpandedStrategy(isExpanded ? null : sw.strategy_name)}
                      className="text-xs text-gray-500 hover:text-gray-700"
                    >
                      {isExpanded ? '收起参数' : '展开参数'}
                    </button>
                  </div>
                  <div className="flex items-center gap-2">
                    <input
                      type="number"
                      value={sw.weight}
                      onChange={(e) => updateWeight(sw.strategy_name, parseFloat(e.target.value) || 0)}
                      min={0}
                      max={1}
                      step={0.1}
                      className="w-20 px-2 py-1 text-sm border rounded"
                    />
                    <span className="text-sm text-gray-500">
                      ({(sw.weight * 100).toFixed(0)}%)
                    </span>
                  </div>
                </div>

                {/* Parameters */}
                {isExpanded && info && info.parameters.length > 0 && (
                  <div className="mt-3 pt-3 border-t grid grid-cols-2 sm:grid-cols-3 gap-2">
                    {info.parameters.map((param) => (
                      <div key={param.name}>
                        <label className="block text-xs text-gray-500 mb-1">
                          {param.description}
                        </label>
                        <input
                          type={param.type === 'int' ? 'number' : param.type === 'float' ? 'number' : 'text'}
                          value={sw.parameters?.[param.name] ?? param.default}
                          onChange={(e) => {
                            const value = param.type === 'int'
                              ? parseInt(e.target.value)
                              : param.type === 'float'
                                ? parseFloat(e.target.value)
                                : e.target.value
                            updateParameters(sw.strategy_name, {
                              ...sw.parameters,
                              [param.name]: value,
                            })
                          }}
                          min={param.min_value}
                          max={param.max_value}
                          step={param.type === 'float' ? '0.01' : '1'}
                          className="w-full px-2 py-1 text-sm border rounded"
                        />
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}

      {/* Validation Message */}
      {selected.length > 0 && !isWeightValid && (
        <p className="text-sm text-red-600">
          权重之和必须为 100%，请调整权重配置
        </p>
      )}
    </div>
  )
}