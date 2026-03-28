import React, { useEffect, useRef } from 'react'
import { createChart, IChartApi, ISeriesApi, LineData, LineStyle } from 'lightweight-charts'

interface ICChartProps {
  data: Array<{ date: string; ic: number }>
}

export const ICChart: React.FC<ICChartProps> = ({ data }) => {
  const chartContainerRef = useRef<HTMLDivElement>(null)
  const chartRef = useRef<IChartApi | null>(null)
  const seriesRef = useRef<ISeriesApi<'Line'> | null>(null)
  const zeroLineRef = useRef<ISeriesApi<'Line'> | null>(null)

  useEffect(() => {
    if (!chartContainerRef.current) return

    // Create chart
    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { color: 'transparent' },
        textColor: '#666',
      },
      grid: {
        vertLines: { color: '#e0e0e0' },
        horzLines: { color: '#e0e0e0' },
      },
      rightPriceScale: {
        borderColor: '#e0e0e0',
      },
      timeScale: {
        borderColor: '#e0e0e0',
        timeVisible: false,
      },
      height: 300,
    })

    chartRef.current = chart

    // Create IC series
    const icSeries = chart.addLineSeries({
      color: '#2196f3',
      lineWidth: 2,
      title: 'IC',
    })
    seriesRef.current = icSeries

    // Create zero line
    const zeroSeries = chart.addLineSeries({
      color: '#999',
      lineWidth: 1,
      lineStyle: LineStyle.Dashed,
      lastValueVisible: false,
      title: '',
    })
    zeroLineRef.current = zeroSeries

    // Handle resize
    const handleResize = () => {
      if (chartContainerRef.current && chartRef.current) {
        chartRef.current.applyOptions({
          width: chartContainerRef.current.clientWidth,
        })
      }
    }

    window.addEventListener('resize', handleResize)

    return () => {
      window.removeEventListener('resize', handleResize)
      chart.remove()
    }
  }, [])

  // Update data when props change
  useEffect(() => {
    if (!seriesRef.current || !zeroLineRef.current || data.length === 0) return

    // Convert data to chart format
    const chartData: LineData[] = data.map((item) => ({
      time: item.date,
      value: item.ic,
    }))

    seriesRef.current.setData(chartData)

    // Add zero line
    const firstDate = data[0]?.date
    const lastDate = data[data.length - 1]?.date
    if (firstDate && lastDate) {
      zeroLineRef.current.setData([
        { time: firstDate, value: 0 },
        { time: lastDate, value: 0 },
      ])
    }

    // Fit content
    if (chartRef.current) {
      chartRef.current.timeScale().fitContent()
    }
  }, [data])

  return <div ref={chartContainerRef} style={{ width: '100%', height: 300 }} />
}
