// Stock types
export interface StockBasic {
  ts_code: string
  symbol: string | null
  name: string | null
  area: string | null
  industry: string | null
  market: string | null
  list_date: string | null
  delist_date: string | null
  is_hs: string | null
}

export interface StockListResponse {
  items: StockBasic[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface KlineData {
  ts_code: string
  trade_date: string
  open: number | null
  high: number | null
  low: number | null
  close: number | null
  pre_close: number | null
  volume: number | null
  amount: number | null
  pct_chg: number | null
}

export interface KlineListResponse {
  items: KlineData[]
  total: number
}

// Strategy types
export interface StrategyParameter {
  name: string
  type: string
  default: string | number
  min_value?: number
  max_value?: number
  description: string
}

export interface StrategyInfo {
  name: string
  display_name: string
  description: string
  parameters: StrategyParameter[]
  category: string
}

export interface StrategyListResponse {
  strategies: StrategyInfo[]
}

// 排行榜排序字段
export type LeaderboardSortField =
  | 'total_return'
  | 'avg_return'
  | 'sharpe_ratio'
  | 'max_drawdown'
  | 'win_rate'
  | 'best_return'

export interface StrategyStats {
  strategy_name: string
  display_name?: string
  total_backtests: number
  avg_return: number
  best_return: number
  worst_return: number
  avg_sharpe_ratio: number
  avg_max_drawdown: number
  avg_win_rate: number
  win_rate: number
  last_backtest: string | null
  rank?: number
}

export interface StrategyLeaderboardResponse {
  rankings: StrategyStats[]
}

// 排行榜详情条目
export interface LeaderboardEntry {
  backtest_id: string
  stock_code: string
  stock_name?: string | null
  start_date: string
  end_date: string
  total_return: number
  sharpe_ratio: number
  max_drawdown: number
  win_rate: number
  total_trades: number
  created_at: string
}

// 策略排行榜详情
export interface StrategyLeaderboardDetail {
  strategy_name: string
  display_name?: string | null
  total_backtests: number
  history: LeaderboardEntry[]
}

// Backtest types
export interface BacktestRequest {
  ts_code: string
  strategy_name: string
  start_date: string
  end_date: string
  initial_cash: string
  parameters?: Record<string, string | number>
}

export interface TradeRecord {
  ts_code: string
  trade_type: string
  shares: number
  price: number
  amount: number
  commission: number
  timestamp: string | null
  profit: number | null
}

export interface DailyValue {
  date: string
  cash: number
  position_value: number
  total_value: number
  return_rate: number
}

export interface MonthlyReturn {
  year: number
  month: number
  return_rate: number
}

export interface TradeStats {
  total_trades: number
  winning_trades: number
  losing_trades: number
  win_rate: string
  avg_profit: string
  avg_loss: string
  profit_loss_ratio: string
  total_commission: string
}

export interface PositionStats {
  avg_position_days: string
  max_position_days: number
  position_count: number
  turnover_rate: string
}

export interface BacktestMetrics {
  returns: {
    total_return: number
    annualized_return: number
    alpha: number
  }
  risk: {
    volatility: number
    max_drawdown: number
    max_drawdown_duration: number
    var_95: number
    cvar_95: number
  }
  risk_adjusted: {
    sharpe_ratio: number
    sortino_ratio: number
    calmar_ratio: number
  }
  trades: {
    total_trades: number
    winning_trades: number
    losing_trades: number
    win_rate: number
    profit_factor: number
    avg_profit: number
    avg_loss: number
    max_profit: number
    max_loss: number
    avg_holding_days: number
  }
  monthly: {
    best_month: number
    worst_month: number
    positive_months: number
    negative_months: number
    monthly_returns: Record<string, number>
  }
}

export interface BacktestReport {
  total_return: string
  annual_return: string
  max_drawdown: string
  sharpe_ratio: string
  win_rate: string
  total_trades: number
  trades: TradeRecord[]
  daily_values: DailyValue[]
  monthly_returns: MonthlyReturn[]
  trade_stats: TradeStats | null
  position_stats: PositionStats | null
  metrics: BacktestMetrics | null  // 扩展绩效指标
}

export interface BacktestResponse {
  success: boolean
  message: string
  report: BacktestReport | null
}

export interface BacktestHistoryItem {
  id: string
  ts_code: string
  strategy_name: string
  start_date: string
  end_date: string
  total_return: string
  created_at: string
}

export interface BacktestHistoryResponse {
  items: BacktestHistoryItem[]
  total: number
}

// System types
export interface SystemStatus {
  status: string
  stock_count: number
  kline_count: number
  last_update: string | null
  server_time: string
}

export interface DatabaseStats {
  stocks: {
    total: number
    markets: number
    industries: number
  }
  klines: {
    total: number
    date_range: {
      start: string
      end: string
    } | null
  }
  trade_calendar: {
    trade_days: number
  }
}

// Data management types
export interface DataStats {
  stocks: {
    total: number
    markets: number
    industries: number
  }
  klines: {
    total: number
    avg_per_stock: number
  }
  coverage: {
    covered_stocks: number
    coverage_rate: number
    date_range: {
      start: string
      end: string
    } | null
  }
  last_update: string | null
}

export interface StockCoverage {
  ts_code: string
  name: string | null
  kline_count: number
  first_date: string | null
  last_date: string | null
  data_completeness: number
}

export interface DataCoverage {
  total_stocks: number
  covered_stocks: number
  coverage_rate: number
  date_range: {
    start: string
    end: string
  } | null
  stocks: StockCoverage[]
}

export interface DataUpdateStatus {
  is_updating: boolean
  last_update_start: string | null
  last_update_end: string | null
  last_update_status: string | null
  update_progress: number | null
}

// Trading types
export interface OrderRequest {
  ts_code: string
  direction: 'buy' | 'sell'
  order_type: 'market' | 'limit'
  price: number
  volume: number
}

export interface Order {
  order_id: string
  ts_code: string
  direction: string
  order_type: string
  price: number
  volume: number
  filled_volume: number
  filled_price: number
  status: 'pending' | 'submitted' | 'filled' | 'cancelled' | 'rejected'
  message: string
  created_at: string
  updated_at: string
}

export interface Position {
  ts_code: string
  name?: string | null
  volume: number
  available_volume: number
  avg_cost: number
  current_price: number
  market_value: number
  profit: number
  profit_pct: number
}

export interface Account {
  total_asset: number
  cash: number
  market_value: number
  frozen_cash: number
  available_cash: number
}

export interface Trade {
  order_id: string
  ts_code: string
  direction: string
  volume: number
  price: number
  amount: number
  time: string
}

export interface PositionListResponse {
  positions: Position[]
  total_profit: number
  total_profit_pct: number
}

export interface OrderListResponse {
  orders: Order[]
  total: number
}

export interface TradeListResponse {
  trades: Trade[]
  total: number
}

// ============= Trading Settings Types =============

export interface BrokerType {
  type: string
  name: string
  requires_connection: boolean
}

export interface TradingSettings {
  broker_type: string
  account_id: string
  initial_cash: number
  base_url: string | null
  api_key: string | null
  commission_rate: number
  stamp_duty_rate: number
  min_commission: number
  max_position_ratio: number
  max_single_trade_ratio: number
  enable_risk_control: boolean
  is_connected: boolean
}

export interface TradingSettingsRequest {
  broker_type: string
  account_id?: string
  initial_cash?: number
  base_url?: string
  api_key?: string
  api_secret?: string
  commission_rate?: number
  stamp_duty_rate?: number
  min_commission?: number
  max_position_ratio?: number
  max_single_trade_ratio?: number
  enable_risk_control?: boolean
}

export interface ConnectionStatus {
  broker_type: string
  is_connected: boolean
  account_id: string | null
}

// Factor research types
export interface Factor {
  id: string
  name: string
  description: string
  category: 'technical' | 'fundamental'
  params: Record<string, FactorParam>
}

export interface FactorParam {
  name: string
  type: string
  default: number | string
  min?: number
  max?: number
  description: string
}

export interface FactorValue {
  date: string
  value: number
}

export interface FactorCalculateResponse {
  factor_id: string
  ts_code: string
  values: FactorValue[]
}

export interface ICStats {
  ic_mean: number
  ic_std: number
  ir: number
  ic_win_rate: number
  ic_positive_count: number
  ic_negative_count: number
  max_ic: number
  min_ic: number
  max_consecutive_wins: number
  max_consecutive_losses: number
  total_periods: number
}

export interface ICSeriesItem {
  date: string
  ic: number
}

export interface ICAnalysisResponse {
  factor_id: string
  stats: ICStats
  ic_series: ICSeriesItem[]
}

export interface QuantileReturnItem {
  date: string
  return: number
}

export interface QuantileReturns {
  quantile_returns: Record<string, QuantileReturnItem[]>
  long_short_returns: QuantileReturnItem[]
  quantile_cumulative: Record<string, number>
  long_short_cumulative: number
  long_short_mean: number
  long_short_std: number
  long_short_sharpe: number
}

export interface CorrelationMatrixItem {
  factor1: string
  factor2: string
  correlation: number
  x: number
  y: number
}

export interface CorrelationMatrix {
  factors: string[]
  matrix: CorrelationMatrixItem[]
}

export interface HighCorrelationPair {
  factor1: string
  factor2: string
  correlation: number
  abs_correlation: number
}

export interface CorrelationResponse {
  correlation_matrix: CorrelationMatrix
  high_correlation_pairs: HighCorrelationPair[]
}

export interface QuantileStats {
  total_return: number
  annual_return: number
  annual_volatility: number
  sharpe_ratio: number
  max_drawdown: number
  win_rate: number
}

export interface EquityCurveItem {
  date: string
  value: number
}

export interface FactorBacktestResponse {
  factor_id: string
  quantile_count: number
  total_days: number
  quantiles: Record<string, QuantileStats>
  long_short?: QuantileStats
  equity_curves: Record<string, EquityCurveItem[]>
}

// ============= Portfolio Backtest Types =============

export interface StrategyWeightConfig {
  strategy_name: string
  weight: number
  parameters?: Record<string, string | number>
}

export interface PortfolioBacktestRequest {
  ts_code: string
  strategies: StrategyWeightConfig[]
  start_date: string
  end_date: string
  initial_cash: string
}

export interface StrategyComparisonItem {
  strategy: string
  total_return: number
  annual_return: number
  max_drawdown: number
  sharpe_ratio: number
  win_rate: number
  total_trades: number
}

export interface PortfolioBacktestResponse {
  success: boolean
  message: string
  report: BacktestReport | null
  strategy_comparison: StrategyComparisonItem[] | null
}