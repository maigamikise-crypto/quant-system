# -*- coding: utf-8 -*-
"""
Factor research related Pydantic schemas
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class FactorInfo(BaseModel):
    """因子信息"""
    id: str = Field(..., description="因子ID")
    name: str = Field(..., description="因子名称")
    description: str = Field(..., description="因子描述")
    category: str = Field(..., description="因子类别: technical/fundamental")
    params: Dict[str, Any] = Field(default_factory=dict, description="因子参数")


class FactorParam(BaseModel):
    """因子参数定义"""
    name: str = Field(..., description="参数名称")
    type: str = Field(..., description="参数类型: int/float/str")
    default: Any = Field(..., description="默认值")
    min: Optional[float] = Field(None, description="最小值")
    max: Optional[float] = Field(None, description="最大值")
    description: str = Field("", description="参数描述")


class FactorCalculateRequest(BaseModel):
    """因子计算请求"""
    factor_id: str = Field(..., description="因子ID")
    params: Dict[str, Any] = Field(default_factory=dict, description="因子参数")
    ts_code: Optional[str] = Field(None, description="股票代码(可选)")
    start_date: Optional[str] = Field(None, description="开始日期")
    end_date: Optional[str] = Field(None, description="结束日期")


class FactorCalculateResponse(BaseModel):
    """因子计算响应"""
    factor_id: str = Field(..., description="因子ID")
    ts_code: str = Field(..., description="股票代码")
    values: List[Dict[str, Any]] = Field(default_factory=list, description="因子值列表")


class ICAnalysisRequest(BaseModel):
    """IC分析请求"""
    factor_id: str = Field(..., description="因子ID")
    params: Dict[str, Any] = Field(default_factory=dict, description="因子参数")
    start_date: str = Field(..., description="开始日期")
    end_date: str = Field(..., description="结束日期")
    universe: Optional[List[str]] = Field(None, description="股票池(可选)")
    method: str = Field("spearman", description="相关系数方法: spearman/pearson")


class ICStats(BaseModel):
    """IC统计信息"""
    ic_mean: float = Field(..., description="IC均值")
    ic_std: float = Field(..., description="IC标准差")
    ir: float = Field(..., description="信息比率")
    ic_win_rate: float = Field(..., description="IC胜率")
    ic_positive_count: int = Field(..., description="IC正次数")
    ic_negative_count: int = Field(..., description="IC负次数")
    max_ic: float = Field(..., description="最大IC")
    min_ic: float = Field(..., description="最小IC")
    max_consecutive_wins: int = Field(..., description="最大连续胜次数")
    max_consecutive_losses: int = Field(..., description="最大连续败次数")
    total_periods: int = Field(..., description="总期数")


class ICAnalysisResponse(BaseModel):
    """IC分析响应"""
    factor_id: str = Field(..., description="因子ID")
    stats: ICStats = Field(..., description="IC统计信息")
    ic_series: List[Dict[str, Any]] = Field(default_factory=list, description="IC时间序列")


class QuantileReturns(BaseModel):
    """分位数收益"""
    quantile_returns: Dict[str, List[Dict[str, Any]]] = Field(..., description="分组收益")
    long_short_returns: List[Dict[str, Any]] = Field(..., description="多空对冲收益")
    quantile_cumulative: Dict[str, float] = Field(..., description="分组累计收益")
    long_short_cumulative: float = Field(..., description="多空累计收益")
    long_short_mean: float = Field(..., description="多空平均收益")
    long_short_std: float = Field(..., description="多空收益标准差")
    long_short_sharpe: float = Field(..., description="多空夏普比率")


class CorrelationRequest(BaseModel):
    """相关性分析请求"""
    factor_ids: List[str] = Field(..., description="因子ID列表")
    params: Dict[str, Dict[str, Any]] = Field(default_factory=dict, description="因子参数")
    start_date: str = Field(..., description="开始日期")
    end_date: str = Field(..., description="结束日期")
    universe: Optional[List[str]] = Field(None, description="股票池(可选)")
    method: str = Field("pearson", description="相关系数方法: pearson/spearman")


class CorrelationMatrix(BaseModel):
    """相关性矩阵数据"""
    factors: List[str] = Field(..., description="因子列表")
    matrix: List[Dict[str, Any]] = Field(..., description="相关性数据")


class CorrelationResponse(BaseModel):
    """相关性分析响应"""
    correlation_matrix: CorrelationMatrix = Field(..., description="相关性矩阵")
    high_correlation_pairs: List[Dict[str, Any]] = Field(..., description="高相关性因子对")


class FactorBacktestRequest(BaseModel):
    """因子回测请求"""
    factor_id: str = Field(..., description="因子ID")
    params: Dict[str, Any] = Field(default_factory=dict, description="因子参数")
    start_date: str = Field(..., description="开始日期")
    end_date: str = Field(..., description="结束日期")
    universe: Optional[List[str]] = Field(None, description="股票池(可选)")
    quantiles: int = Field(5, description="分组数量")


class QuantileStats(BaseModel):
    """分组统计"""
    total_return: float = Field(..., description="总收益")
    annual_return: float = Field(..., description="年化收益")
    annual_volatility: float = Field(..., description="年化波动率")
    sharpe_ratio: float = Field(..., description="夏普比率")
    max_drawdown: float = Field(..., description="最大回撤")
    win_rate: float = Field(..., description="胜率")


class FactorBacktestResponse(BaseModel):
    """因子回测响应"""
    factor_id: str = Field(..., description="因子ID")
    quantile_count: int = Field(..., description="分组数量")
    total_days: int = Field(..., description="总天数")
    quantiles: Dict[str, QuantileStats] = Field(..., description="分组统计")
    long_short: Optional[QuantileStats] = Field(None, description="多空对冲统计")
    equity_curves: Dict[str, List[Dict[str, Any]]] = Field(..., description="收益曲线")


class FactorListResponse(BaseModel):
    """因子列表响应"""
    factors: List[FactorInfo] = Field(default_factory=list, description="因子列表")
    total: int = Field(..., description="总数")
