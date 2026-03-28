export interface IndicatorOption {
  id: string
  name: string
  group: 'ma' | 'boll' | 'ema'
  color: string
}

interface IndicatorSelectorProps {
  selected: string[]
  onChange: (selected: string[]) => void
}

const AVAILABLE_INDICATORS: IndicatorOption[] = [
  { id: 'MA5', name: 'MA5', group: 'ma', color: '#ff9800' },
  { id: 'MA10', name: 'MA10', group: 'ma', color: '#2196f3' },
  { id: 'MA20', name: 'MA20', group: 'ma', color: '#9c27b0' },
  { id: 'MA60', name: 'MA60', group: 'ma', color: '#4caf50' },
  { id: 'EMA12', name: 'EMA12', group: 'ema', color: '#00bcd4' },
  { id: 'EMA26', name: 'EMA26', group: 'ema', color: '#ff5722' },
  { id: 'BOLL', name: '布林带', group: 'boll', color: '#9c27b0' },
]

const GROUP_LABELS: Record<string, string> = {
  ma: '均线',
  ema: '指数均线',
  boll: '通道',
}

export default function IndicatorSelector({ selected, onChange }: IndicatorSelectorProps) {
  const toggleIndicator = (id: string) => {
    // BOLL is a special case - toggles all BOLL bands
    if (id === 'BOLL') {
      const hasBoll = selected.includes('BOLL_UPPER')
      if (hasBoll) {
        onChange(selected.filter(s => !s.startsWith('BOLL')))
      } else {
        onChange([...selected.filter(s => !s.startsWith('BOLL')), 'BOLL_UPPER', 'BOLL_MIDDLE', 'BOLL_LOWER'])
      }
      return
    }

    if (selected.includes(id)) {
      onChange(selected.filter((s) => s !== id))
    } else {
      onChange([...selected, id])
    }
  }

  const isSelected = (id: string) => {
    if (id === 'BOLL') {
      return selected.includes('BOLL_UPPER')
    }
    return selected.includes(id)
  }

  // Group indicators
  const groupedIndicators = AVAILABLE_INDICATORS.reduce((acc, indicator) => {
    if (!acc[indicator.group]) {
      acc[indicator.group] = []
    }
    acc[indicator.group].push(indicator)
    return acc
  }, {} as Record<string, IndicatorOption[]>)

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-3">
      <div className="text-sm font-medium text-gray-700 mb-2">技术指标</div>
      <div className="space-y-2">
        {Object.entries(groupedIndicators).map(([group, indicators]) => (
          <div key={group}>
            <div className="text-xs text-gray-400 mb-1">{GROUP_LABELS[group]}</div>
            <div className="flex flex-wrap gap-1">
              {indicators.map((indicator) => (
                <button
                  key={indicator.id}
                  onClick={() => toggleIndicator(indicator.id)}
                  className={`px-2 py-1 text-xs rounded transition-colors ${
                    isSelected(indicator.id)
                      ? 'text-white'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                  style={{
                    backgroundColor: isSelected(indicator.id) ? indicator.color : undefined,
                  }}
                >
                  {indicator.name}
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}