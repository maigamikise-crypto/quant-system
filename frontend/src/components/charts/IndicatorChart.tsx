import { useEffect, useRef } from 'react'
import {
  createChart,
  IChartApi,
  ColorType,
  PriceScaleMode,
} from 'lightweight-charts'

export interface IndicatorPoint {
  time: string
  value: number
  macd?: number
  signal?: number
  hist?: number
}

interface IndicatorChartProps {
  data: IndicatorPoint[]
  indicatorType: 'macd' | 'rsi' | 'kdj' | 'obv' | 'custom'
  height?: number
  theme?: 'light' | 'dark'
  lines?: {
    key: string
    color: string
    title?: string
  }[]
}

export default function IndicatorChart({
  data,
  indicatorType,
  height = 200,
  theme = 'light',
  lines,
}: IndicatorChartProps) {
  const chartContainerRef = useRef<HTMLDivElement>(null)
  const chartRef = useRef<IChartApi | null>(null)

  useEffect(() => {
    if (!chartContainerRef.current || data.length === 0) return

    // Clear previous chart
    if (chartRef.current) {
      chartRef.current.remove()
    }

    // Theme colors
    const colors = theme === 'dark' ? {
      background: '#1a1a1a',
      textColor: '#d1d4dc',
      grid: '#2a2a2a',
      border: '#444',
    } : {
      background: '#ffffff',
      textColor: '#333',
      grid: '#f0f0f0',
      border: '#cccccc',
    }

    // Create chart
    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: colors.background },
        textColor: colors.textColor,
      },
      width: chartContainerRef.current.clientWidth,
      height: height,
      grid: {
        vertLines: { color: colors.grid },
        horzLines: { color: colors.grid },
      },
      crosshair: {
        mode: 1,
      },
      rightPriceScale: {
        borderColor: colors.border,
        mode: PriceScaleMode.Normal,
      },
      timeScale: {
        borderColor: colors.border,
        timeVisible: true,
        secondsVisible: false,
      },
      leftPriceScale: {
        visible: false,
      },
    })

    chartRef.current = chart

    // Sync time scale with main chart (if needed)
    chart.timeScale().fitContent()

    // Add data based on indicator type
    if (indicatorType === 'macd' && data[0]?.macd !== undefined) {
      // MACD line
      const macdLine = chart.addLineSeries({
        color: '#2962ff',
        lineWidth: 1,
        crosshairMarkerVisible: false,
        priceLineVisible: false,
        lastValueVisible: true,
        title: 'MACD',
      })
      macdLine.setData(
        data.map(d => ({ time: d.time, value: d.macd! }))
      )

      // Signal line
      const signalLine = chart.addLineSeries({
        color: '#ff6d00',
        lineWidth: 1,
        crosshairMarkerVisible: false,
        priceLineVisible: false,
        lastValueVisible: true,
        title: 'SIGNAL',
      })
      signalLine.setData(
        data.filter(d => d.signal !== undefined).map(d => ({ time: d.time, value: d.signal! }))
      )

      // Histogram
      const histogram = chart.addHistogramSeries({
        color: '#26a69a',
        priceFormat: { type: 'volume' },
        priceScaleId: '',
      })
      histogram.setData(
        data
          .filter(d => d.hist !== undefined)
          .map(d => ({
            time: d.time,
            value: Math.abs(d.hist!),
            color: d.hist! >= 0 ? '#26a69a' : '#ef5350',
          }))
      )
    } else if (indicatorType === 'rsi') {
      // RSI line
      const rsiLine = chart.addLineSeries({
        color: '#9c27b0',
        lineWidth: 1,
        crosshairMarkerVisible: false,
        priceLineVisible: false,
        lastValueVisible: true,
        title: 'RSI',
      })
      rsiLine.setData(
        data.map(d => ({ time: d.time, value: d.value }))
      )

      // Overbought/Oversold lines
      const overboughtLine = chart.addLineSeries({
        color: '#ef5350',
        lineWidth: 1,
        lineStyle: 2,
        crosshairMarkerVisible: false,
        priceLineVisible: false,
        lastValueVisible: false,
      })
      overboughtLine.setData([
        { time: data[0].time, value: 70 },
        { time: data[data.length - 1].time, value: 70 },
      ])

      const oversoldLine = chart.addLineSeries({
        color: '#26a69a',
        lineWidth: 1,
        lineStyle: 2,
        crosshairMarkerVisible: false,
        priceLineVisible: false,
        lastValueVisible: false,
      })
      oversoldLine.setData([
        { time: data[0].time, value: 30 },
        { time: data[data.length - 1].time, value: 30 },
      ])
    } else if (indicatorType === 'kdj') {
      // Custom lines for KDJ
      if (lines) {
        lines.forEach((line) => {
          const series = chart.addLineSeries({
            color: line.color,
            lineWidth: 1,
            crosshairMarkerVisible: false,
            priceLineVisible: false,
            lastValueVisible: true,
            title: line.title || line.key,
          })
          series.setData(
            data.map(d => ({ time: d.time, value: d.value }))
          )
        })
      }
    } else if (indicatorType === 'obv') {
      // OBV histogram
      const obvSeries = chart.addHistogramSeries({
        color: '#2196f3',
        priceFormat: { type: 'volume' },
        priceScaleId: '',
      })
      obvSeries.setData(
        data.map(d => ({
          time: d.time,
          value: d.value,
          color: d.value >= 0 ? '#26a69a' : '#ef5350',
        }))
      )
    } else if (indicatorType === 'custom' && lines) {
      // Custom lines
      lines.forEach((line) => {
        const series = chart.addLineSeries({
          color: line.color,
          lineWidth: 1,
          crosshairMarkerVisible: false,
          priceLineVisible: false,
          lastValueVisible: true,
          title: line.title || line.key,
        })
        series.setData(
          data.map(d => ({ time: d.time, value: d.value }))
        )
      })
    }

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
  }, [data, indicatorType, height, theme, lines])

  return <div ref={chartContainerRef} className="w-full" style={{ height }} />
}