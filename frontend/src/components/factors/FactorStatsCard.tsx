import React from 'react'
import { TrendingUp, TrendingDown, BarChart3, Activity } from 'lucide-react'
import type { ICStats } from '@/types'

interface FactorStatsCardProps {
  stats: ICStats
}

interface StatItemProps {
  label: string
  value: string | number
  icon: React.ElementType
  color?: 'green' | 'red' | 'blue' | 'gray'
}

const StatItem: React.FC<StatItemProps> = ({ label, value, icon: Icon, color = 'blue' }) => {
  const colorClasses = {
    green: 'text-green-600',
    red: 'text-red-600',
    blue: 'text-blue-600',
    gray: 'text-gray-600',
  }

  const bgClasses = {
    green: 'bg-green-50',
    red: 'bg-red-50',
    blue: 'bg-blue-50',
    gray: 'bg-gray-50',
  }

  return (
    <div className={`p-4 rounded-xl border border-slate-200 ${bgClasses[color]}`}>
      <div className="flex items-center gap-2 mb-2">
        <Icon className={`w-4 h-4 ${colorClasses[color]}`} />
        <span className="text-sm text-slate-500">{label}</span>
      </div>
      <div className={`text-xl font-bold ${colorClasses[color]}`}>{value}</div>
    </div>
  )
}

export const FactorStatsCard: React.FC<FactorStatsCardProps> = ({ stats }) => {
  const formatPercent = (value: number) => `${(value * 100).toFixed(2)}%`
  const formatNumber = (value: number) => value.toFixed(4)

  const statItems: StatItemProps[] = [
    {
      label: 'IC 均值',
      value: formatNumber(stats.ic_mean),
      icon: Activity,
      color: stats.ic_mean >= 0 ? 'green' : 'red',
    },
    {
      label: 'IC 标准差',
      value: formatNumber(stats.ic_std),
      icon: BarChart3,
      color: 'blue',
    },
    {
      label: '信息比率 (IR)',
      value: formatNumber(stats.ir),
      icon: TrendingUp,
      color: stats.ir >= 0.5 ? 'green' : 'gray',
    },
    {
      label: 'IC 胜率',
      value: formatPercent(stats.ic_win_rate),
      icon: TrendingUp,
      color: stats.ic_win_rate >= 0.5 ? 'green' : 'gray',
    },
    {
      label: '最大 IC',
      value: formatNumber(stats.max_ic),
      icon: TrendingUp,
      color: 'green',
    },
    {
      label: '最小 IC',
      value: formatNumber(stats.min_ic),
      icon: TrendingDown,
      color: 'red',
    },
    {
      label: 'IC 正次数',
      value: stats.ic_positive_count,
      icon: TrendingUp,
      color: 'green',
    },
    {
      label: 'IC 负次数',
      value: stats.ic_negative_count,
      icon: TrendingDown,
      color: 'red',
    },
    {
      label: '最大连续胜',
      value: stats.max_consecutive_wins,
      icon: TrendingUp,
      color: 'green',
    },
    {
      label: '最大连续败',
      value: stats.max_consecutive_losses,
      icon: TrendingDown,
      color: 'red',
    },
    {
      label: '总期数',
      value: stats.total_periods,
      icon: Activity,
      color: 'blue',
    },
    {
      label: 'IC 分布',
      value: `${stats.ic_positive_count}:${stats.ic_negative_count}`,
      icon: BarChart3,
      color: 'blue',
    },
  ]

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
      {statItems.map((item, index) => (
        <StatItem key={index} {...item} />
      ))}
    </div>
  )
}
