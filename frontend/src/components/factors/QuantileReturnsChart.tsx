import React from 'react'

interface QuantileReturnsChartProps {
  data: Record<string, number>
}

export const QuantileReturnsChart: React.FC<QuantileReturnsChartProps> = ({ data }) => {
  // Transform data for chart
  const chartData = Object.entries(data).map(([name, value]) => ({
    name,
    value: value * 100, // Convert to percentage
  }))

  // Color scheme: green for top quantiles, red for bottom
  const getBarColor = (index: number) => {
    const colors = ['bg-red-400', 'bg-red-300', 'bg-red-200', 'bg-green-300', 'bg-green-400']
    return colors[index] || 'bg-gray-400'
  }

  const maxValue = Math.max(...chartData.map((d) => Math.abs(d.value)), 1)

  return (
    <div className="w-full h-[300px] flex flex-col justify-end px-4">
      <div className="flex items-end justify-around h-[250px] gap-2">
        {chartData.map((item, index) => {
          const heightPercent = (Math.abs(item.value) / maxValue) * 100
          const isNegative = item.value < 0

          return (
            <div key={item.name} className="flex flex-col items-center flex-1">
              <div className="text-xs text-slate-600 mb-1">{item.value.toFixed(1)}%</div>
              <div
                className={`w-full max-w-[60px] rounded-t ${getBarColor(index)}`}
                style={{
                  height: `${heightPercent}%`,
                  marginTop: isNegative ? 'auto' : 0,
                  borderRadius: isNegative ? '0 0 4px 4px' : '4px 4px 0 0',
                }}
              />
              <div className="text-xs text-slate-500 mt-2">{item.name}</div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
