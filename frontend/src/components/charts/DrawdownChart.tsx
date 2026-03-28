import { useEffect, useRef } from 'react'
import { createChart, IChartApi, ColorType, CrosshairMode } from 'lightweight-charts'

interface DrawdownChartProps {
  data: Array<{
    date: string
    value: number
  }>
  height?: number
}

export default function DrawdownChart({ data, height = 200 }: DrawdownChartProps) {
  const chartContainerRef = useRef<HTMLDivElement>(null)
  const chartRef = useRef<IChartApi | null>(null)

  useEffect(() => {
    if (!chartContainerRef.current || data.length === 0) return

    // Clear previous chart
    if (chartRef.current) {
      chartRef.current.remove()
    }

    // Create chart
    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: '#ffffff' },
        textColor: '#333',
      },
      width: chartContainerRef.current.clientWidth,
      height: height,
      grid: {
        vertLines: { color: '#f0f0f0' },
        horzLines: { color: '#f0f0f0' },
      },
      crosshair: {
        mode: CrosshairMode.Normal,
        vertLine: {
          color: '#758696',
          width: 1,
          style: 3,
          labelBackgroundColor: '#ef4444',
        },
        horzLine: {
          color: '#758696',
          width: 1,
          style: 3,
          labelBackgroundColor: '#ef4444',
        },
      },
      rightPriceScale: {
        borderColor: '#cccccc',
      },
      timeScale: {
        borderColor: '#cccccc',
        timeVisible: true,
        secondsVisible: false,
      },
    })

    chartRef.current = chart

    // Add histogram series
    const histogramSeries = chart.addHistogramSeries({
      color: '#ef4444',
      priceFormat: {
        type: 'percent',
      },
    })

    // Convert data (drawdown is negative)
    const chartData = data.map((item) => ({
      time: item.date.replace(/-/g, ''),
      value: -Math.abs(item.value) * 100, // Convert to percentage
      color: item.value > 0.05 ? '#dc2626' : item.value > 0.03 ? '#f87171' : '#fca5a5',
    }))

    histogramSeries.setData(chartData)

    // Fit content
    chart.timeScale().fitContent()

    // Handle resize
    const handleResize = () => {
      if (chartContainerRef.current) {
        chart.applyOptions({ width: chartContainerRef.current.clientWidth })
      }
    }

    window.addEventListener('resize', handleResize)

    return () => {
      window.removeEventListener('resize', handleResize)
      chart.remove()
    }
  }, [data, height])

  // Calculate max drawdown
  const maxDrawdown = data.length > 0
    ? Math.max(...data.map(d => Math.abs(d.value))) * 100
    : 0

  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-2">
        <div className="text-sm font-medium text-gray-700">回撤曲线</div>
        <div className="text-xs text-gray-500">
          最大回撤: <span className="font-medium text-red-600">{maxDrawdown.toFixed(2)}%</span>
        </div>
      </div>
      <div ref={chartContainerRef} className="w-full" style={{ height }} />
    </div>
  )
}