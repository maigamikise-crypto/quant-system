# -*- coding: utf-8 -*-
"""
Backtest related Pydantic schemas
"""
from datetime import date
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class BacktestRequest(BaseModel):
    """回测请求"""
    ts_code: str = Field(..., description="股票代码")
    strategy_name: str = Field(..., description="策略名称")
    start_date: date = Field(..., description="开始日期")
    end_date: date = Field(..., description="结束日期")
    initial_cash: Decimal = Field(Decimal("1000000"), description="初始资金")
    parameters: Optional[Dict[str, Any]] = Field(None, description="策略参数")


class TradeRecordResponse(BaseModel):
    """交易记录响应"""
    ts_code: str
    trade_type: str
    shares: int
    price: float
    amount: float
    commission: float
    timestamp: Optional[str] = None
    profit: Optional[float] = None


class DailyValueResponse(BaseModel):
    """每日净值响应"""
    date: str
    cash: float
    position_value: float
    total_value: float
    return_rate: float


class BacktestReportResponse(BaseModel):
    """回测报告响应"""
    total_return: str
    annual_return: str
    max_drawdown: str
    sharpe_ratio: str
    win_rate: str
    total_trades: int
    trades: List[TradeRecordResponse] = []
    daily_values: List[DailyValueResponse] = []
    monthly_returns: List[Dict[str, Any]] = []  # 月度收益热力图数据
    trade_stats: Optional[Dict[str, Any]] = None  # 交易统计
    position_stats: Optional[Dict[str, Any]] = None  # 持仓分析
    # 扩展风险收益指标
    metrics: Optional[Dict[str, Any]] = None  # 完整绩效指标


class BacktestMetricsDetail(BaseModel):
    """回测绩效指标详情"""
    # 收益指标
    total_return: float
    annualized_return: float
    alpha: float
    # 风险指标
    volatility: float
    max_drawdown: float
    max_drawdown_duration: int
    var_95: float
    cvar_95: float
    # 风险调整收益
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    # 交易统计
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    profit_factor: float
    avg_profit: float
    avg_loss: float
    max_profit: float
    max_loss: float
    avg_holding_days: float
    # 月度统计
    monthly_returns: Dict[str, float]
    best_month: float
    worst_month: float
    positive_months: int
    negative_months: int


class BacktestResponse(BaseModel):
    """回测响应"""
    success: bool
    message: str
    report: Optional[BacktestReportResponse] = None


class BacktestHistoryItem(BaseModel):
    """回测历史记录项"""
    id: str
    ts_code: str
    strategy_name: str
    start_date: date
    end_date: date
    total_return: str
    created_at: str


class BacktestHistoryResponse(BaseModel):
    """回测历史记录响应"""
    items: List[BacktestHistoryItem]
    total: int


# ============= 组合回测相关 =============

class StrategyWeightConfig(BaseModel):
    """策略权重配置"""
    strategy_name: str = Field(..., description="策略名称")
    weight: float = Field(..., ge=0.0, le=1.0, description="权重 (0-1)")
    parameters: Optional[Dict[str, Any]] = Field(None, description="策略参数")


class PortfolioBacktestRequest(BaseModel):
    """组合回测请求"""
    ts_code: str = Field(..., description="股票代码")
    strategies: List[StrategyWeightConfig] = Field(..., description="策略权重配置列表")
    start_date: date = Field(..., description="开始日期")
    end_date: date = Field(..., description="结束日期")
    initial_cash: Decimal = Field(Decimal("1000000"), description="初始资金")


class StrategyComparisonItem(BaseModel):
    """策略对比项"""
    strategy: str = Field(..., description="策略名称")
    total_return: float = Field(..., description="总收益率")
    annual_return: float = Field(..., description="年化收益率")
    max_drawdown: float = Field(..., description="最大回撤")
    sharpe_ratio: float = Field(..., description="夏普比率")
    win_rate: float = Field(..., description="胜率")
    total_trades: int = Field(..., description="交易次数")


class PortfolioBacktestResponse(BaseModel):
    """组合回测响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="消息")
    report: Optional[BacktestReportResponse] = Field(None, description="组合回测报告")
    strategy_comparison: Optional[List[StrategyComparisonItem]] = Field(None, description="策略对比")