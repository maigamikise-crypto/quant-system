import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { tradingApi, marketApi } from '@/services/api'
import clsx from 'clsx'
import StockSearch from '@/components/trading/StockSearch'

// 下单表单组件
function OrderForm({ onSuccess }: { onSuccess: () => void }) {
  const [tsCode, setTsCode] = useState('')
  const [stockName, setStockName] = useState<string | null>(null)
  const [currentPrice, setCurrentPrice] = useState<number | null>(null)
  const [direction, setDirection] = useState<'buy' | 'sell'>('buy')
  const [orderType, setOrderType] = useState<'market' | 'limit'>('limit')
  const [price, setPrice] = useState('')
  const [volume, setVolume] = useState('100')

  const queryClient = useQueryClient()

  const placeOrderMutation = useMutation({
    mutationFn: tradingApi.placeOrder,
    onSuccess: () => {
      alert('下单成功')
      queryClient.invalidateQueries({ queryKey: ['orders'] })
      queryClient.invalidateQueries({ queryKey: ['positions'] })
      queryClient.invalidateQueries({ queryKey: ['account'] })
      queryClient.invalidateQueries({ queryKey: ['trades'] })
      onSuccess()
    },
    onError: (error: any) => {
      alert(`下单失败: ${error.response?.data?.detail || error.message}`)
    },
  })

  const handleStockSelect = (code: string, name: string | null, quotePrice: number | null) => {
    setTsCode(code)
    setStockName(name)
    setCurrentPrice(quotePrice)
    // 如果有限价，自动填充当前价
    if (quotePrice) {
      setPrice(quotePrice.toFixed(2))
    }
  }

  const handleUseCurrentPrice = () => {
    if (currentPrice) {
      setPrice(currentPrice.toFixed(2))
    }
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!tsCode || !price || !volume) {
      alert('请填写完整信息')
      return
    }

    placeOrderMutation.mutate({
      ts_code: tsCode,
      direction,
      order_type: orderType,
      price: parseFloat(price),
      volume: parseInt(volume),
    })
  }

  return (
    <form onSubmit={handleSubmit} className="card">
      <h3 className="text-lg font-semibold mb-4">模拟下单</h3>

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            股票代码
          </label>
          <StockSearch
            value={tsCode}
            onChange={handleStockSelect}
            placeholder="输入股票代码或名称搜索"
          />
          {stockName && (
            <p className="text-sm text-gray-500 mt-1">{stockName}</p>
          )}
        </div>

        {currentPrice && (
          <div className="bg-gray-50 rounded-lg p-3">
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-500">当前价</span>
              <span className="text-lg font-bold text-gray-900">
                ¥{currentPrice.toFixed(2)}
              </span>
            </div>
            <button
              type="button"
              onClick={handleUseCurrentPrice}
              className="mt-2 text-xs text-primary-600 hover:text-primary-700"
            >
              使用当前价
            </button>
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            买卖方向
          </label>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => setDirection('buy')}
              className={clsx(
                'flex-1 py-2 px-4 rounded-lg font-medium transition-colors',
                direction === 'buy'
                  ? 'bg-red-500 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              )}
            >
              买入
            </button>
            <button
              type="button"
              onClick={() => setDirection('sell')}
              className={clsx(
                'flex-1 py-2 px-4 rounded-lg font-medium transition-colors',
                direction === 'sell'
                  ? 'bg-green-500 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              )}
            >
              卖出
            </button>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            订单类型
          </label>
          <select
            value={orderType}
            onChange={(e) => setOrderType(e.target.value as 'market' | 'limit')}
            className="form-select w-full"
          >
            <option value="limit">限价单</option>
            <option value="market">市价单</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            价格
          </label>
          <input
            type="number"
            step="0.01"
            value={price}
            onChange={(e) => setPrice(e.target.value)}
            placeholder="输入价格"
            className="form-input w-full"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            数量（股）
          </label>
          <input
            type="number"
            step="100"
            value={volume}
            onChange={(e) => setVolume(e.target.value)}
            placeholder="100的倍数"
            className="form-input w-full"
          />
          <p className="text-xs text-gray-500 mt-1">A股最小交易单位为100股</p>
        </div>

        <button
          type="submit"
          disabled={placeOrderMutation.isPending}
          className={clsx(
            'w-full py-3 rounded-lg font-medium text-white transition-colors',
            direction === 'buy'
              ? 'bg-red-500 hover:bg-red-600'
              : 'bg-green-500 hover:bg-green-600',
            placeOrderMutation.isPending && 'opacity-50 cursor-not-allowed'
          )}
        >
          {placeOrderMutation.isPending ? '提交中...' : direction === 'buy' ? '买入' : '卖出'}
        </button>
      </div>
    </form>
  )
}

// 账户资金卡片
function AccountCard() {
  const { data: account, isLoading } = useQuery({
    queryKey: ['account'],
    queryFn: tradingApi.getAccount,
    refetchInterval: 5000,
  })

  if (isLoading) {
    return (
      <div className="card animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
        <div className="h-8 bg-gray-200 rounded w-1/2"></div>
      </div>
    )
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">账户资金</h3>
      <div className="grid grid-cols-2 gap-4">
        <div>
          <p className="text-sm text-gray-500">总资产</p>
          <p className="text-xl font-bold">¥{(account?.total_asset || 0).toLocaleString()}</p>
        </div>
        <div>
          <p className="text-sm text-gray-500">现金</p>
          <p className="text-xl font-bold">¥{(account?.cash || 0).toLocaleString()}</p>
        </div>
        <div>
          <p className="text-sm text-gray-500">持仓市值</p>
          <p className="text-xl font-bold">¥{(account?.market_value || 0).toLocaleString()}</p>
        </div>
        <div>
          <p className="text-sm text-gray-500">可用资金</p>
          <p className="text-xl font-bold">¥{(account?.available_cash || 0).toLocaleString()}</p>
        </div>
      </div>
    </div>
  )
}

// 持仓列表
function PositionList() {
  const queryClient = useQueryClient()
  const { data, isLoading } = useQuery({
    queryKey: ['positions'],
    queryFn: tradingApi.getPositions,
    refetchInterval: 5000,
  })

  const positions = data?.positions || []

  // 获取持仓股票的实时行情
  const tsCodes = positions.map(p => p.ts_code)
  const { data: quotesData } = useQuery({
    queryKey: ['positionQuotes', tsCodes],
    queryFn: () => tsCodes.length > 0 ? marketApi.getQuotes(tsCodes) : { quotes: [] },
    enabled: tsCodes.length > 0,
    refetchInterval: 10000,
  })

  // 更新 PaperBroker 的价格
  const updatePriceMutation = useMutation({
    mutationFn: ({ tsCode, price }: { tsCode: string; price: number }) =>
      tradingApi.updatePrice(tsCode, price),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['positions'] })
      queryClient.invalidateQueries({ queryKey: ['account'] })
    },
  })

  // 当获取到新行情时更新价格
  React.useEffect(() => {
    if (quotesData?.quotes) {
      quotesData.quotes.forEach(quote => {
        if (quote.price) {
          updatePriceMutation.mutate({ tsCode: quote.ts_code, price: quote.price })
        }
      })
    }
  }, [quotesData])

  if (isLoading) {
    return (
      <div className="card animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
        <div className="space-y-2">
          <div className="h-8 bg-gray-200 rounded"></div>
          <div className="h-8 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">持仓列表</h3>
        <span className="text-sm text-gray-500">
          总盈亏: {' '}
          <span className={clsx(
            (data?.total_profit || 0) >= 0 ? 'text-red-500' : 'text-green-500'
          )}>
            {(data?.total_profit || 0) >= 0 ? '+' : ''}
            ¥{(data?.total_profit || 0).toFixed(2)}
          </span>
        </span>
      </div>

      {positions.length === 0 ? (
        <p className="text-gray-500 text-center py-8">暂无持仓</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-2">代码</th>
                <th className="text-right py-2">数量</th>
                <th className="text-right py-2">成本价</th>
                <th className="text-right py-2">现价</th>
                <th className="text-right py-2">盈亏</th>
              </tr>
            </thead>
            <tbody>
              {positions.map((pos) => (
                <tr key={pos.ts_code} className="border-b border-gray-100 last:border-0">
                  <td className="py-2">{pos.ts_code}</td>
                  <td className="text-right py-2">{pos.volume}</td>
                  <td className="text-right py-2">{pos.avg_cost.toFixed(2)}</td>
                  <td className="text-right py-2">{pos.current_price.toFixed(2)}</td>
                  <td className={clsx(
                    'text-right py-2',
                    pos.profit >= 0 ? 'text-red-500' : 'text-green-500'
                  )}>
                    {pos.profit >= 0 ? '+' : ''}{pos.profit.toFixed(2)}
                    <span className="text-xs ml-1">
                      ({pos.profit >= 0 ? '+' : ''}{pos.profit_pct.toFixed(2)}%)
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

// 订单列表
function OrderList() {
  const queryClient = useQueryClient()
  const { data, isLoading } = useQuery({
    queryKey: ['orders'],
    queryFn: () => tradingApi.getOrders(),
    refetchInterval: 3000,
  })

  const cancelMutation = useMutation({
    mutationFn: tradingApi.cancelOrder,
    onSuccess: () => {
      alert('撤单成功')
      queryClient.invalidateQueries({ queryKey: ['orders'] })
    },
    onError: (error: any) => {
      alert(`撤单失败: ${error.response?.data?.detail || error.message}`)
    },
  })

  const orders = data?.orders || []

  const getStatusText = (status: string) => {
    const map: Record<string, string> = {
      pending: '待报',
      submitted: '已报',
      filled: '已成',
      cancelled: '已撤',
      rejected: '拒绝',
    }
    return map[status] || status
  }

  const getStatusColor = (status: string) => {
    const map: Record<string, string> = {
      pending: 'text-gray-500',
      submitted: 'text-blue-500',
      filled: 'text-green-500',
      cancelled: 'text-gray-400',
      rejected: 'text-red-500',
    }
    return map[status] || 'text-gray-500'
  }

  if (isLoading) {
    return (
      <div className="card animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
        <div className="space-y-2">
          <div className="h-8 bg-gray-200 rounded"></div>
          <div className="h-8 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">今日订单</h3>

      {orders.length === 0 ? (
        <p className="text-gray-500 text-center py-8">暂无订单</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-2">时间</th>
                <th className="text-left py-2">代码</th>
                <th className="text-left py-2">方向</th>
                <th className="text-right py-2">价格</th>
                <th className="text-right py-2">数量</th>
                <th className="text-center py-2">状态</th>
                <th className="text-right py-2">操作</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((order) => (
                <tr key={order.order_id} className="border-b border-gray-100 last:border-0">
                  <td className="py-2">{order.created_at.split('T')[1]?.slice(0, 8) || '-'}</td>
                  <td className="py-2">{order.ts_code}</td>
                  <td className={clsx(
                    'py-2',
                    order.direction === 'buy' ? 'text-red-500' : 'text-green-500'
                  )}>
                    {order.direction === 'buy' ? '买入' : '卖出'}
                  </td>
                  <td className="text-right py-2">{order.price.toFixed(2)}</td>
                  <td className="text-right py-2">
                    {order.filled_volume > 0 ? `${order.filled_volume}/${order.volume}` : order.volume}
                  </td>
                  <td className={clsx('text-center py-2', getStatusColor(order.status))}>
                    {getStatusText(order.status)}
                  </td>
                  <td className="text-right py-2">
                    {order.status === 'submitted' && (
                      <button
                        onClick={() => cancelMutation.mutate(order.order_id)}
                        disabled={cancelMutation.isPending}
                        className="text-xs text-red-500 hover:text-red-600"
                      >
                        撤单
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

// 成交记录
function TradeList() {
  const { data, isLoading } = useQuery({
    queryKey: ['trades'],
    queryFn: tradingApi.getTrades,
    refetchInterval: 5000,
  })

  const trades = data?.trades || []

  if (isLoading) {
    return (
      <div className="card animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
        <div className="space-y-2">
          <div className="h-8 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">今日成交</h3>

      {trades.length === 0 ? (
        <p className="text-gray-500 text-center py-8">暂无成交</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-2">时间</th>
                <th className="text-left py-2">代码</th>
                <th className="text-left py-2">方向</th>
                <th className="text-right py-2">价格</th>
                <th className="text-right py-2">数量</th>
                <th className="text-right py-2">金额</th>
              </tr>
            </thead>
            <tbody>
              {trades.map((trade, idx) => (
                <tr key={idx} className="border-b border-gray-100 last:border-0">
                  <td className="py-2">{trade.time.split('T')[1]?.slice(0, 8) || '-'}</td>
                  <td className="py-2">{trade.ts_code}</td>
                  <td className={clsx(
                    'py-2',
                    trade.direction === 'buy' ? 'text-red-500' : 'text-green-500'
                  )}>
                    {trade.direction === 'buy' ? '买入' : '卖出'}
                  </td>
                  <td className="text-right py-2">{trade.price.toFixed(2)}</td>
                  <td className="text-right py-2">{trade.volume}</td>
                  <td className="text-right py-2">¥{trade.amount.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default function TradingCenter() {
  const handleOrderSuccess = () => {
    // 表单提交成功后的回调
  }

  return (
    <div className="p-4 sm:p-6">
      {/* 页面标题 */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">模拟交易中心</h1>
        <p className="text-gray-600">使用模拟资金进行股票交易练习</p>
      </div>

      {/* 主要内容区 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 左侧：下单表单 */}
        <div className="lg:col-span-1">
          <OrderForm onSuccess={handleOrderSuccess} />
        </div>

        {/* 右侧：账户和持仓 */}
        <div className="lg:col-span-2 space-y-6">
          <AccountCard />
          <PositionList />
        </div>
      </div>

      {/* 底部：订单和成交 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
        <OrderList />
        <TradeList />
      </div>

      {/* 说明 */}
      <div className="mt-6 text-xs text-gray-500">
        <p>* 模拟交易使用虚拟资金，不会产生真实交易</p>
        <p>* A股交易规则：T+1制度，当日买入次日才能卖出</p>
        <p>* 交易数量必须是100股的整数倍</p>
      </div>
    </div>
  )
}
