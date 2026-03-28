import React from 'react'

interface TooltipData {
  time: string
  open: number
  high: number
  low: number
  close: number
  volume: number
  change: number
  changePercent: number
  ma5?: number | null
  ma10?: number | null
  ma20?: number | null
  ma60?: number | null
  bollUpper?: number | null
  bollMiddle?: number | null
  bollLower?: number | null
}

interface ChartTooltipProps {
  visible: boolean
  x: number
  y: number
  data: TooltipData | null
  containerRef: React.RefObject<HTMLDivElement>
}

export default function ChartTooltip({ visible, x, y, data, containerRef }: ChartTooltipProps) {
  if (!visible || !data) return null

  // Calculate position to keep tooltip within container
  const container = containerRef.current
  const containerRect = container?.getBoundingClientRect()

  const tooltipWidth = 200
  const tooltipHeight = 280

  let left = x + 15
  let top = y + 15

  if (containerRect) {
    if (left + tooltipWidth > containerRect.width) {
      left = x - tooltipWidth - 15
    }
    if (top + tooltipHeight > containerRect.height) {
      top = y - tooltipHeight - 15
    }
  }

  // Ensure minimum positions
  left = Math.max(10, left)
  top = Math.max(10, top)

  const isUp = data.change >= 0
  const changeColor = isUp ? 'text-red-600' : 'text-green-600'
  const bgColor = isUp ? 'bg-red-50' : 'bg-green-50'

  const formatPrice = (price: number | null | undefined) => {
    if (price === null || price === undefined) return '-'
    return price.toFixed(2)
  }

  const formatVolume = (vol: number) => {
    if (vol >= 100000000) return (vol / 100000000).toFixed(2) + '亿'
    if (vol >= 10000) return (vol / 10000).toFixed(0) + '万'
    return vol.toString()
  }

  return (
    <div
      className="absolute z-50 bg-white border border-gray-200 rounded-lg shadow-lg p-3 text-sm min-w-[180px]"
      style={{ left, top }}
    >
      {/* Date */}
      <div className="font-bold text-gray-800 mb-2 pb-1 border-b border-gray-100">
        {data.time}
      </div>

      {/* OHLCV Grid */}
      <div className="grid grid-cols-2 gap-x-3 gap-y-1 mb-2">
        <div>
          <span className="text-gray-500">开</span>
          <span className="ml-2 font-medium">{formatPrice(data.open)}</span>
        </div>
        <div>
          <span className="text-gray-500">高</span>
          <span className="ml-2 font-medium text-red-600">{formatPrice(data.high)}</span>
        </div>
        <div>
          <span className="text-gray-500">低</span>
          <span className="ml-2 font-medium text-green-600">{formatPrice(data.low)}</span>
        </div>
        <div>
          <span className="text-gray-500">收</span>
          <span className="ml-2 font-medium">{formatPrice(data.close)}</span>
        </div>
      </div>

      {/* Change */}
      <div className={`flex items-center justify-between py-1 px-2 rounded ${bgColor} mb-2`}>
        <span className="text-gray-600">涨跌</span>
        <div className="text-right">
          <span className={`font-medium ${changeColor}`}>
            {isUp ? '+' : ''}{data.change.toFixed(2)}
          </span>
          <span className={`ml-2 ${changeColor}`}>
            ({isUp ? '+' : ''}{data.changePercent.toFixed(2)}%)
          </span>
        </div>
      </div>

      {/* Volume */}
      <div className="flex justify-between text-gray-600 mb-2">
        <span>成交量</span>
        <span className="font-medium">{formatVolume(data.volume)}</span>
      </div>

      {/* MA Lines */}
      {(data.ma5 || data.ma10 || data.ma20 || data.ma60) && (
        <div className="border-t border-gray-100 pt-2 mt-2">
          <div className="text-xs text-gray-400 mb-1">均线</div>
          <div className="grid grid-cols-2 gap-1 text-xs">
            {data.ma5 && (
              <div>
                <span className="text-orange-500">MA5</span>
                <span className="ml-1 font-medium">{formatPrice(data.ma5)}</span>
              </div>
            )}
            {data.ma10 && (
              <div>
                <span className="text-blue-500">MA10</span>
                <span className="ml-1 font-medium">{formatPrice(data.ma10)}</span>
              </div>
            )}
            {data.ma20 && (
              <div>
                <span className="text-purple-500">MA20</span>
                <span className="ml-1 font-medium">{formatPrice(data.ma20)}</span>
              </div>
            )}
            {data.ma60 && (
              <div>
                <span className="text-green-500">MA60</span>
                <span className="ml-1 font-medium">{formatPrice(data.ma60)}</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* BOLL Bands */}
      {(data.bollUpper || data.bollMiddle || data.bollLower) && (
        <div className="border-t border-gray-100 pt-2 mt-2">
          <div className="text-xs text-gray-400 mb-1">布林带</div>
          <div className="space-y-1 text-xs">
            {data.bollUpper && (
              <div>
                <span className="text-purple-400">上轨</span>
                <span className="ml-1 font-medium">{formatPrice(data.bollUpper)}</span>
              </div>
            )}
            {data.bollMiddle && (
              <div>
                <span className="text-purple-500">中轨</span>
                <span className="ml-1 font-medium">{formatPrice(data.bollMiddle)}</span>
              </div>
            )}
            {data.bollLower && (
              <div>
                <span className="text-purple-400">下轨</span>
                <span className="ml-1 font-medium">{formatPrice(data.bollLower)}</span>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}