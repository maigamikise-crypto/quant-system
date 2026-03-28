import { useEffect, useRef, useState, useCallback } from 'react'
import {
  createChart,
  IChartApi,
  CandlestickData,
  ColorType,
  ISeriesApi,
  PriceScaleMode,
  CrosshairMode,
  LineStyle,
  MouseEventParams,
  LineWidth,
} from 'lightweight-charts'
import type { KlineData } from '@/types'
import ChartTooltip from './ChartTooltip'

export interface MAData {
  ma5?: number | null
  ma10?: number | null
  ma20?: number | null
  ma60?: number | null
  ema12?: number | null
  ema26?: number | null
  bollUpper?: number | null
  bollMiddle?: number | null
  bollLower?: number | null
}

export interface EnhancedKlineData extends KlineData, MAData {}

interface KLineChartProps {
  data: EnhancedKlineData[]
  height?: number
  showVolume?: boolean
  selectedIndicators?: string[]
  theme?: 'light' | 'dark'
}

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
  ema12?: number | null
  ema26?: number | null
  bollUpper?: number | null
  bollMiddle?: number | null
  bollLower?: number | null
}

interface IndicatorConfig {
  color: string
  lineWidth: LineWidth
  lineStyle?: LineStyle
}

const INDICATOR_CONFIG: Record<string, IndicatorConfig> = {
  MA5: { color: '#ff9800', lineWidth: 1 },
  MA10: { color: '#2196f3', lineWidth: 1 },
  MA20: { color: '#9c27b0', lineWidth: 1 },
  MA60: { color: '#4caf50', lineWidth: 1 },
  EMA12: { color: '#00bcd4', lineWidth: 1 },
  EMA26: { color: '#ff5722', lineWidth: 1 },
  BOLL_UPPER: { color: '#9c27b0', lineWidth: 1, lineStyle: LineStyle.Dashed },
  BOLL_MIDDLE: { color: '#9c27b0', lineWidth: 1 },
  BOLL_LOWER: { color: '#9c27b0', lineWidth: 1, lineStyle: LineStyle.Dashed },
}

export default function KLineChart({
  data,
  height = 500,
  showVolume = true,
  selectedIndicators = ['MA5', 'MA10', 'MA20'],
  theme = 'light',
}: KLineChartProps) {
  const chartContainerRef = useRef<HTMLDivElement>(null)
  const chartRef = useRef<IChartApi | null>(null)
  const candlestickSeriesRef = useRef<ISeriesApi<'Candlestick'> | null>(null)
  const volumeSeriesRef = useRef<ISeriesApi<'Histogram'> | null>(null)
  const indicatorSeriesRefs = useRef<Map<string, ISeriesApi<'Line'>>>(new Map())

  const [tooltipData, setTooltipData] = useState<TooltipData | null>(null)
  const [tooltipVisible, setTooltipVisible] = useState(false)
  const [tooltipPosition, setTooltipPosition] = useState({ x: 0, y: 0 })

  const formatDate = useCallback((date: string) => {
    return date.replace(/-/g, '')
  }, [])

  // Theme colors
  const colors = theme === 'dark' ? {
    background: '#1a1a1a',
    textColor: '#d1d4dc',
    grid: '#2a2a2a',
    border: '#444',
    up: '#26a69a',
    down: '#ef5350',
    crosshair: '#758696',
  } : {
    background: '#ffffff',
    textColor: '#333',
    grid: '#f0f0f0',
    border: '#cccccc',
    up: '#ef4444',
    down: '#10b981',
    crosshair: '#758696',
  }

  useEffect(() => {
    if (!chartContainerRef.current) return

    // Clear previous chart
    if (chartRef.current) {
      chartRef.current.remove()
    }
    indicatorSeriesRefs.current.clear()

    // Create chart with TradingView-style crosshair
    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: colors.background },
        textColor: colors.textColor,
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
      },
      width: chartContainerRef.current.clientWidth,
      height: height,
      grid: {
        vertLines: { color: colors.grid },
        horzLines: { color: colors.grid },
      },
      crosshair: {
        mode: CrosshairMode.Normal,
        vertLine: {
          width: 1,
          color: colors.crosshair,
          style: LineStyle.Dashed,
          labelBackgroundColor: '#2962FF',
          labelVisible: true,
        },
        horzLine: {
          width: 1,
          color: colors.crosshair,
          style: LineStyle.Dashed,
          labelBackgroundColor: '#2962FF',
          labelVisible: true,
        },
      },
      rightPriceScale: {
        borderColor: colors.border,
        mode: PriceScaleMode.Normal,
      },
      timeScale: {
        borderColor: colors.border,
        timeVisible: true,
        secondsVisible: false,
        rightBarStaysOnScroll: true,
        tickMarkFormatter: (time: string) => {
          // Format as MM-DD
          if (time.length === 8) {
            return `${time.slice(4, 6)}-${time.slice(6, 8)}`
          }
          return time
        },
      },
      leftPriceScale: {
        visible: false,
      },
    })

    chartRef.current = chart

    // Add candlestick series
    const candlestickSeries = chart.addCandlestickSeries({
      upColor: colors.up,
      downColor: colors.down,
      borderDownColor: colors.down,
      borderUpColor: colors.up,
      wickDownColor: colors.down,
      wickUpColor: colors.up,
      priceFormat: {
        type: 'price',
        precision: 2,
        minMove: 0.01,
      },
    })
    candlestickSeriesRef.current = candlestickSeries

    // Convert data
    const chartData: CandlestickData[] = data.map((item) => ({
      time: formatDate(item.trade_date),
      open: item.open || 0,
      high: item.high || 0,
      low: item.low || 0,
      close: item.close || 0,
    }))

    candlestickSeries.setData(chartData)

    // Add indicator lines based on selection
    const addIndicatorLine = (id: string, dataKey: keyof MAData, config: IndicatorConfig) => {
      const indicatorData = data
        .filter(item => item[dataKey] !== null && item[dataKey] !== undefined)
        .map((item) => ({
          time: formatDate(item.trade_date),
          value: item[dataKey] as number,
        }))

      if (indicatorData.length > 0) {
        const seriesOptions: any = {
          color: config.color,
          lineWidth: config.lineWidth,
          crosshairMarkerVisible: false,
          priceLineVisible: false,
          lastValueVisible: true,
          title: id.replace('_', ' ').replace('BOLL', ''),
        }
        if (config.lineStyle !== undefined) {
          seriesOptions.lineStyle = config.lineStyle
        }
        const series = chart.addLineSeries(seriesOptions)
        series.setData(indicatorData)
        indicatorSeriesRefs.current.set(id, series)
      }
    }

    // Add selected MA/EMA indicators
    const indicatorKeys: Record<string, keyof MAData> = {
      MA5: 'ma5',
      MA10: 'ma10',
      MA20: 'ma20',
      MA60: 'ma60',
      EMA12: 'ema12',
      EMA26: 'ema26',
      BOLL_UPPER: 'bollUpper',
      BOLL_MIDDLE: 'bollMiddle',
      BOLL_LOWER: 'bollLower',
    }

    selectedIndicators.forEach((id) => {
      const dataKey = indicatorKeys[id]
      const config = INDICATOR_CONFIG[id]
      if (dataKey && config) {
        addIndicatorLine(id, dataKey, config)
      }
    })

    // Add volume series
    if (showVolume) {
      const volumeSeries = chart.addHistogramSeries({
        color: '#26a69a',
        priceFormat: {
          type: 'volume',
        },
        priceScaleId: 'volume',
      })
      volumeSeriesRef.current = volumeSeries

      const volumeData = data.map((item) => ({
        time: formatDate(item.trade_date),
        value: item.volume || 0,
        color: (item.close || 0) >= (item.pre_close || 0) ? `${colors.up}80` : `${colors.down}80`,
      }))

      volumeSeries.setData(volumeData)
    }

    // Crosshair move handler for tooltip
    const handleCrosshairMove = (param: MouseEventParams) => {
      if (!param.point || !param.time) {
        setTooltipVisible(false)
        setTooltipData(null)
        return
      }

      const dataIndex = data.findIndex(d => formatDate(d.trade_date) === param.time)
      if (dataIndex === -1) {
        setTooltipVisible(false)
        return
      }

      const item = data[dataIndex]
      const prevItem = dataIndex > 0 ? data[dataIndex - 1] : item
      const preClose = item.pre_close || prevItem.close || item.open || 0
      const change = (item.close || 0) - preClose
      const changePercent = preClose !== 0 ? (change / preClose) * 100 : 0

      setTooltipData({
        time: item.trade_date,
        open: item.open || 0,
        high: item.high || 0,
        low: item.low || 0,
        close: item.close || 0,
        volume: item.volume || 0,
        change,
        changePercent,
        ma5: item.ma5,
        ma10: item.ma10,
        ma20: item.ma20,
        ma60: item.ma60,
        ema12: item.ema12,
        ema26: item.ema26,
        bollUpper: item.bollUpper,
        bollMiddle: item.bollMiddle,
        bollLower: item.bollLower,
      })

      setTooltipPosition({
        x: param.point.x,
        y: param.point.y,
      })
      setTooltipVisible(true)
    }

    chart.subscribeCrosshairMove(handleCrosshairMove)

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
      chart.unsubscribeCrosshairMove(handleCrosshairMove)
      chart.remove()
    }
  }, [data, height, showVolume, selectedIndicators, theme, colors, formatDate])

  return (
    <div className="w-full relative" ref={chartContainerRef}>
      <div ref={chartContainerRef} className="w-full" style={{ height }} />

      {/* Floating Tooltip */}
      <ChartTooltip
        visible={tooltipVisible}
        x={tooltipPosition.x}
        y={tooltipPosition.y}
        data={tooltipData}
        containerRef={chartContainerRef}
      />
    </div>
  )
}