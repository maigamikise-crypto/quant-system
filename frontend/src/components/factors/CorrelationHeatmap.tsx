import React from 'react'
import { CorrelationMatrix } from '@/types'

interface CorrelationHeatmapProps {
  data: CorrelationMatrix
}

export const CorrelationHeatmap: React.FC<CorrelationHeatmapProps> = ({ data }) => {
  const { factors, matrix } = data

  // Get correlation value for a pair
  const getCorrelation = (factor1: string, factor2: string): number => {
    const item = matrix.find(
      (m) =>
        (m.factor1 === factor1 && m.factor2 === factor2) ||
        (m.factor1 === factor2 && m.factor2 === factor1)
    )
    return item?.correlation ?? 0
  }

  // Get color based on correlation value
  const getColor = (correlation: number): string => {
    const absCorr = Math.abs(correlation)
    if (absCorr < 0.3) return '#dcfce7' // Light green (weak)
    if (absCorr < 0.5) return '#bbf7d0' // Medium green
    if (absCorr < 0.7) return '#86efac' // Strong green
    if (absCorr < 0.9) return '#4ade80' // Very strong
    return '#22c55e' // Extremely strong
  }

  const getTextColor = (correlation: number): string => {
    return Math.abs(correlation) > 0.5 ? '#fff' : '#374151'
  }

  return (
    <div className="overflow-x-auto">
      <div
        className="grid gap-1 items-center"
        style={{
          gridTemplateColumns: `auto ${factors.map(() => '60px').join(' ')}`,
        }}
      >
        {/* Header row */}
        <div />
        {factors.map((factor) => (
          <div
            key={`header-${factor}`}
            className="text-xs font-bold text-center transform -rotate-45 origin-bottom-left whitespace-nowrap"
            style={{ height: '40px' }}
          >
            {factor}
          </div>
        ))}

        {/* Data rows */}
        {factors.map((rowFactor) => (
          <React.Fragment key={`row-${rowFactor}`}>
            {/* Row label */}
            <div className="text-xs font-bold text-right pr-2">{rowFactor}</div>

            {/* Cells */}
            {factors.map((colFactor) => {
              const correlation = getCorrelation(rowFactor, colFactor)
              const isDiagonal = rowFactor === colFactor

              return (
                <div
                  key={`cell-${rowFactor}-${colFactor}`}
                  title={`${rowFactor} ↔ ${colFactor}: ${(correlation * 100).toFixed(1)}%`}
                  className="w-12 h-12 flex items-center justify-center text-xs rounded cursor-pointer transition-transform hover:scale-110"
                  style={{
                    backgroundColor: isDiagonal ? '#1f2937' : getColor(correlation),
                    color: isDiagonal ? '#fff' : getTextColor(correlation),
                  }}
                >
                  {isDiagonal ? '1.00' : correlation.toFixed(2)}
                </div>
              )
            })}
          </React.Fragment>
        ))}
      </div>
    </div>
  )
}
