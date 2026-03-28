import { useState, useRef, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { stockApi, marketApi } from '@/services/api'
import type { StockBasic } from '@/types'
import clsx from 'clsx'

interface StockSearchProps {
  value: string
  onChange: (tsCode: string, name: string | null, price: number | null) => void
  placeholder?: string
}

export default function StockSearch({
  value,
  onChange,
  placeholder = '输入股票代码或名称',
}: StockSearchProps) {
  const [keyword, setKeyword] = useState('')
  const [isOpen, setIsOpen] = useState(false)
  const [selectedIndex, setSelectedIndex] = useState(0)
  const inputRef = useRef<HTMLInputElement>(null)
  const dropdownRef = useRef<HTMLDivElement>(null)

  // 搜索股票
  const { data: searchResult, isFetching } = useQuery({
    queryKey: ['stockSearch', keyword],
    queryFn: () => stockApi.search(keyword, 10),
    enabled: keyword.length >= 1,
    staleTime: 30000,
  })

  const stocks: StockBasic[] = searchResult?.items || []

  // 点击外部关闭下拉
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        dropdownRef.current &&
        !dropdownRef.current.contains(event.target as Node) &&
        inputRef.current &&
        !inputRef.current.contains(event.target as Node)
      ) {
        setIsOpen(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  // 键盘导航
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (!isOpen || stocks.length === 0) return

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault()
        setSelectedIndex((prev) => (prev + 1) % stocks.length)
        break
      case 'ArrowUp':
        e.preventDefault()
        setSelectedIndex((prev) => (prev - 1 + stocks.length) % stocks.length)
        break
      case 'Enter':
        e.preventDefault()
        if (stocks[selectedIndex]) {
          selectStock(stocks[selectedIndex])
        }
        break
      case 'Escape':
        setIsOpen(false)
        break
    }
  }

  // 选择股票
  const selectStock = async (stock: { ts_code: string; name: string | null }) => {
    setKeyword('')
    setIsOpen(false)
    inputRef.current?.blur()

    // 获取实时价格
    try {
      const quote = await marketApi.getQuote(stock.ts_code)
      onChange(stock.ts_code, stock.name, quote.price)
    } catch {
      onChange(stock.ts_code, stock.name, null)
    }
  }

  return (
    <div className="relative">
      <input
        ref={inputRef}
        type="text"
        value={isOpen ? keyword : value}
        onChange={(e) => {
          setKeyword(e.target.value)
          setIsOpen(true)
          setSelectedIndex(0)
        }}
        onFocus={() => {
          setKeyword('')
          setIsOpen(true)
        }}
        onKeyDown={handleKeyDown}
        placeholder={placeholder}
        className="form-input w-full"
      />

      {/* 下拉列表 */}
      {isOpen && keyword.length >= 1 && (
        <div
          ref={dropdownRef}
          className="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg max-h-60 overflow-y-auto"
        >
          {isFetching ? (
            <div className="px-3 py-2 text-gray-500 text-sm">搜索中...</div>
          ) : stocks.length === 0 ? (
            <div className="px-3 py-2 text-gray-500 text-sm">未找到匹配的股票</div>
          ) : (
            stocks.map((stock, index) => (
              <div
                key={stock.ts_code}
                onClick={() => selectStock(stock)}
                className={clsx(
                  'px-3 py-2 cursor-pointer flex justify-between items-center',
                  index === selectedIndex ? 'bg-primary-50' : 'hover:bg-gray-50'
                )}
              >
                <div>
                  <span className="font-medium">{stock.name || stock.ts_code}</span>
                  <span className="ml-2 text-sm text-gray-500">{stock.ts_code}</span>
                </div>
                {stock.industry && (
                  <span className="text-xs text-gray-400">{stock.industry}</span>
                )}
              </div>
            ))
          )}
        </div>
      )}
    </div>
  )
}