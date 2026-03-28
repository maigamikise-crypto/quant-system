import { useEffect, useRef } from 'react'
import { createChart, IChartApi, ColorType, CrosshairMode } from 'lightweight-charts'

interface ReturnChartProps {
  data: Array<{
    date: string
    value: number
  }>
  baseline?: number
  title?: string
  height?: number
  color?: string
}

export default function ReturnChart({
  data,
  baseline = 1000000,
  title = '资产曲线',
  height = 300,
  color = '#3b82f6',
}: ReturnChartProps) {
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
          labelBackgroundColor: '#2962FF',
        },
        horzLine: {
          color: '#758696',
          width: 1,
          style: 3,
          labelBackgroundColor: '#2962FF',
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

    // Add area series
    const areaSeries = chart.addAreaSeries({
      topColor: `${color}40`,
      bottomColor: `${color}10`,
      lineColor: color,
      lineWidth: 2,
      crosshairMarkerVisible: true,
    })

    // Convert data
    const chartData = data.map((item) => ({
      time: item.date.replace(/-/g, ''),
      value: item.value,
    }))

    areaSeries.setData(chartData)

    // Add baseline
    const baselineSeries = chart.addLineSeries({
      color: '#9ca3af',
      lineWidth: 1,
      lineStyle: 2, // Dashed
      crosshairMarkerVisible: false,
    })

    const baselineData = data.map((item) => ({
      time: item.date.replace(/-/g, ''),
      value: baseline,
    }))

    baselineSeries.setData(baselineData)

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
  }, [data, baseline, height, color])

  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-2">
        <div className="text-sm font-medium text-gray-700">{title}</div>
        <div className="flex items-center gap-4 text-xs text-gray-500">
          <span className="flex items-center gap-1">
            <span className="w-3 h-0.5 bg-blue-500 rounded"></span>
            资产
          </span>
          <span className="flex items-center gap-1">
            <span className="w-3 h-0.5 bg-gray-400 border-dashed"></span>
            基准
          </span>
        </div>
      </div>
      <div ref={chartContainerRef} className="w-full" style={{ height }} />
    </div>
  )
}