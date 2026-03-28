import axios from 'axios'
import type {
  StockListResponse,
  KlineListResponse,
  StrategyListResponse,
  StrategyInfo,
  StrategyLeaderboardResponse,
  StrategyLeaderboardDetail,
  LeaderboardSortField,
  BacktestRequest,
  BacktestResponse,
  BacktestHistoryResponse,
  SystemStatus,
  DatabaseStats,
  DataStats,
  DataCoverage,
  DataUpdateStatus,
  OrderRequest,
  Order,
  Account,
  PositionListResponse,
  OrderListResponse,
  TradeListResponse,
  // Factor types
  Factor,
  FactorCalculateResponse,
  ICAnalysisResponse,
  QuantileReturns,
  CorrelationResponse,
  FactorBacktestResponse,
  // Portfolio types
  PortfolioBacktestRequest,
  PortfolioBacktestResponse,
  // Trading Settings types
  BrokerType,
  TradingSettings,
  TradingSettingsRequest,
  ConnectionStatus,
} from '@/types'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Stock APIs
export const stockApi = {
  getList: async (params: {
    page?: number
    page_size?: number
    keyword?: string
    market?: string
    industry?: string
  }): Promise<StockListResponse> => {
    const response = await api.get('/stocks', { params })
    return response.data
  },

  getDetail: async (tsCode: string) => {
    const response = await api.get(`/stocks/${tsCode}`)
    return response.data
  },

  getKline: async (
    tsCode: string,
    startDate?: string,
    endDate?: string
  ): Promise<KlineListResponse> => {
    const params: Record<string, string> = {}
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    const response = await api.get(`/stocks/${tsCode}/kline`, { params })
    return response.data
  },

  getKlineWithIndicators: async (
    tsCode: string,
    startDate?: string,
    endDate?: string,
    indicators?: string[]
  ): Promise<KlineListResponse> => {
    const params: Record<string, string> = {}
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    if (indicators && indicators.length > 0) {
      params.indicators = indicators.join(',')
    }
    const response = await api.get(`/stocks/${tsCode}/kline-with-indicators`, { params })
    return response.data
  },

  search: async (keyword: string, limit: number = 10) => {
    const response = await api.get('/stocks/search', {
      params: { keyword, limit },
    })
    return response.data
  },

  getMarkets: async () => {
    const response = await api.get('/stocks/markets')
    return response.data
  },

  getIndustries: async () => {
    const response = await api.get('/stocks/industries')
    return response.data
  },
}

// Strategy APIs
export const strategyApi = {
  getList: async (category?: string): Promise<StrategyListResponse> => {
    const params: Record<string, string> = {}
    if (category && category !== 'all') {
      params.category = category
    }
    const response = await api.get('/strategies', { params })
    return response.data
  },

  getDetail: async (strategyName: string): Promise<StrategyInfo> => {
    const response = await api.get(`/strategies/${strategyName}`)
    return response.data
  },

  getCategories: async () => {
    const response = await api.get('/strategies/categories')
    return response.data
  },

  validate: async (strategyName: string, parameters: Record<string, string | number>) => {
    const response = await api.post('/strategies/validate', {
      strategy_name: strategyName,
      parameters,
    })
    return response.data
  },

  getLeaderboard: async (
    sortBy: LeaderboardSortField = 'avg_return',
    sortOrder: 'asc' | 'desc' = 'desc',
    limit: number = 10
  ): Promise<StrategyLeaderboardResponse> => {
    const response = await api.get('/strategies/leaderboard', {
      params: { sort_by: sortBy, sort_order: sortOrder, limit },
    })
    return response.data
  },

  getLeaderboardDetail: async (
    strategyName: string,
    limit: number = 20
  ): Promise<StrategyLeaderboardDetail> => {
    const response = await api.get('/strategies/leaderboard/detail', {
      params: { strategy_name: strategyName, limit },
    })
    return response.data
  },
}

// Backtest APIs
export const backtestApi = {
  run: async (request: BacktestRequest): Promise<BacktestResponse> => {
    const response = await api.post('/backtest/run', request)
    return response.data
  },

  getHistory: async (limit: number = 20): Promise<BacktestHistoryResponse> => {
    const response = await api.get('/backtest/history', { params: { limit } })
    return response.data
  },

  getReport: async (recordId: string) => {
    const response = await api.get(`/backtest/${recordId}`)
    return response.data
  },

  runPortfolio: async (request: PortfolioBacktestRequest): Promise<PortfolioBacktestResponse> => {
    const response = await api.post('/backtest/portfolio/run', request)
    return response.data
  },
}

// System APIs
export const systemApi = {
  getStatus: async (): Promise<SystemStatus> => {
    const response = await api.get('/system/status')
    return response.data
  },

  getDatabaseStats: async (): Promise<DatabaseStats> => {
    const response = await api.get('/system/database/stats')
    return response.data
  },

  triggerDataUpdate: async () => {
    const response = await api.post('/system/update-data')
    return response.data
  },

  getSchedulerStatus: async (): Promise<{
    running: boolean
    jobs: Array<{
      id: string
      name: string
      next_run_time: string | null
      trigger: string
    }>
    latest_update?: {
      id: number
      task_name: string
      status: string
      records_updated: number
      started_at: string
      finished_at: string | null
    } | null
  }> => {
    const response = await api.get('/system/scheduler/status')
    return response.data
  },

  startScheduler: async () => {
    const response = await api.post('/system/scheduler/start')
    return response.data
  },

  stopScheduler: async () => {
    const response = await api.post('/system/scheduler/stop')
    return response.data
  },

  getUpdateLogs: async (limit: number = 20, status?: string): Promise<{
    logs: Array<{
      id: number
      task_name: string
      status: string
      records_updated: number
      error_message: string | null
      started_at: string
      finished_at: string | null
      duration_seconds: number | null
    }>
    total: number
  }> => {
    const params: Record<string, string | number> = { limit }
    if (status) params.status = status
    const response = await api.get('/system/scheduler/logs', { params })
    return response.data
  },
}

// Task APIs
export const tasksApi = {
  list: async (status: string = 'all') => {
    const response = await api.get('/tasks', { params: { status } })
    return response.data
  },

  getStats: async () => {
    const response = await api.get('/tasks/stats')
    return response.data
  },

  getDetail: async (taskId: string) => {
    const response = await api.get(`/tasks/${taskId}`)
    return response.data
  },

  complete: async (taskId: string) => {
    const response = await api.post(`/tasks/${taskId}/complete`)
    return response.data
  },

  run: async (taskId: string) => {
    const response = await api.post(`/tasks/${taskId}/run`)
    return response.data
  },
}

// Data Management APIs
export const dataApi = {
  getStats: async (): Promise<DataStats> => {
    const response = await api.get('/data/stats')
    return response.data
  },

  getCoverage: async (params?: {
    ts_code?: string
    page?: number
    page_size?: number
  }): Promise<DataCoverage> => {
    const response = await api.get('/data/coverage', { params })
    return response.data
  },

  getUpdateStatus: async (): Promise<DataUpdateStatus> => {
    const response = await api.get('/data/update-status')
    return response.data
  },
}

// Trading APIs
export const tradingApi = {
  placeOrder: async (order: OrderRequest): Promise<Order> => {
    const response = await api.post('/trade/order', order)
    return response.data
  },

  cancelOrder: async (orderId: string): Promise<void> => {
    await api.delete(`/trade/order/${orderId}`)
  },

  getOrder: async (orderId: string): Promise<Order> => {
    const response = await api.get(`/trade/order/${orderId}`)
    return response.data
  },

  getOrders: async (status?: string): Promise<OrderListResponse> => {
    const params: Record<string, string> = {}
    if (status) params.status = status
    const response = await api.get('/trade/orders', { params })
    return response.data
  },

  getPositions: async (): Promise<PositionListResponse> => {
    const response = await api.get('/trade/positions')
    return response.data
  },

  getAccount: async (): Promise<Account> => {
    const response = await api.get('/trade/account')
    return response.data
  },

  getTrades: async (): Promise<TradeListResponse> => {
    const response = await api.get('/trade/trades')
    return response.data
  },

  updatePrice: async (ts_code: string, price: number): Promise<void> => {
    await api.post('/trade/price/update', null, { params: { ts_code, price } })
  },

  resetAccount: async (initialCash: number = 1000000): Promise<void> => {
    await api.post('/trade/reset', null, { params: { initial_cash: initialCash } })
  },

  // Settings APIs
  getBrokerTypes: async (): Promise<{ brokers: BrokerType[] }> => {
    const response = await api.get('/trade/brokers')
    return response.data
  },

  getSettings: async (): Promise<TradingSettings> => {
    const response = await api.get('/trade/settings')
    return response.data
  },

  updateSettings: async (settings: TradingSettingsRequest): Promise<TradingSettings> => {
    const response = await api.post('/trade/settings', settings)
    return response.data
  },

  connect: async (): Promise<{ success: boolean; message: string }> => {
    const response = await api.post('/trade/connect')
    return response.data
  },

  disconnect: async (): Promise<{ success: boolean; message: string }> => {
    const response = await api.post('/trade/disconnect')
    return response.data
  },

  getConnectionStatus: async (): Promise<ConnectionStatus> => {
    const response = await api.get('/trade/connection-status')
    return response.data
  },
}

// Factor Research APIs
export const factorApi = {
  getFactorList: async (): Promise<{ factors: Factor[]; total: number }> => {
    const response = await api.get('/factors/list')
    return response.data
  },

  calculateFactor: async (
    factorId: string,
    params: Record<string, any>,
    tsCode?: string,
    startDate?: string,
    endDate?: string
  ): Promise<FactorCalculateResponse[]> => {
    const response = await api.post('/factors/calculate', {
      factor_id: factorId,
      params,
      ts_code: tsCode,
      start_date: startDate,
      end_date: endDate,
    })
    return response.data
  },

  icAnalysis: async (
    factorId: string,
    params: Record<string, any>,
    startDate: string,
    endDate: string,
    universe?: string[],
    method: string = 'spearman'
  ): Promise<ICAnalysisResponse> => {
    const response = await api.post('/factors/ic-analysis', {
      factor_id: factorId,
      params,
      start_date: startDate,
      end_date: endDate,
      universe,
      method,
    })
    return response.data
  },

  getCorrelation: async (
    factorIds: string[],
    params: Record<string, Record<string, any>>,
    startDate: string,
    endDate: string,
    universe?: string[],
    method: string = 'pearson'
  ): Promise<CorrelationResponse> => {
    const response = await api.post('/factors/correlation', {
      factor_ids: factorIds,
      params,
      start_date: startDate,
      end_date: endDate,
      universe,
      method,
    })
    return response.data
  },

  runBacktest: async (
    factorId: string,
    params: Record<string, any>,
    startDate: string,
    endDate: string,
    universe?: string[],
    quantiles: number = 5
  ): Promise<FactorBacktestResponse> => {
    const response = await api.post('/factors/backtest', {
      factor_id: factorId,
      params,
      start_date: startDate,
      end_date: endDate,
      universe,
      quantiles,
    })
    return response.data
  },

  getQuantileReturns: async (
    factorId: string,
    startDate: string,
    endDate: string,
    quantiles: number = 5
  ): Promise<QuantileReturns> => {
    const response = await api.get('/factors/quantile-returns', {
      params: {
        factor_id: factorId,
        start_date: startDate,
        end_date: endDate,
        quantiles,
      },
    })
    return response.data
  },
}

// Market APIs
export const marketApi = {
  getQuote: async (tsCode: string): Promise<{
    ts_code: string
    name: string | null
    price: number | null
    change: number | null
    pct_chg: number | null
    volume: number | null
    amount: number | null
    high: number | null
    low: number | null
    open: number | null
    pre_close: number | null
    trade_date: string | null
  }> => {
    const response = await api.get(`/market/quote/${tsCode}`)
    return response.data
  },

  getQuotes: async (tsCodes: string[]): Promise<{
    quotes: Array<{
      ts_code: string
      name: string | null
      price: number | null
      change: number | null
      pct_chg: number | null
      volume: number | null
      amount: number | null
      high: number | null
      low: number | null
      open: number | null
      pre_close: number | null
      trade_date: string | null
    }>
  }> => {
    const response = await api.post('/market/quotes', tsCodes)
    return response.data
  },
}

export default api