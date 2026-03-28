# -*- coding: utf-8 -*-
"""
Strategy related Pydantic schemas
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class LeaderboardSortField(str, Enum):
    """排行榜排序字段"""
    TOTAL_RETURN = "total_return"
    AVG_RETURN = "avg_return"
    SHARPE_RATIO = "sharpe_ratio"
    MAX_DRAWDOWN = "max_drawdown"
    WIN_RATE = "win_rate"
    BEST_RETURN = "best_return"


class StrategyParameter(BaseModel):
    """策略参数定义"""
    name: str = Field(..., description="参数名称")
    type: str = Field(..., description="参数类型 (int, float, str)")
    default: Any = Field(..., description="默认值")
    min_value: Optional[float] = Field(None, description="最小值")
    max_value: Optional[float] = Field(None, description="最大值")
    description: str = Field("", description="参数说明")


class StrategyInfo(BaseModel):
    """策略信息"""
    name: str = Field(..., description="策略名称")
    display_name: str = Field(..., description="显示名称")
    description: str = Field(..., description="策略描述")
    parameters: List[StrategyParameter] = Field(default_factory=list, description="参数列表")
    category: str = Field("trend", description="策略类别")


class StrategyListResponse(BaseModel):
    """策略列表响应"""
    strategies: List[StrategyInfo]


class StrategyValidateRequest(BaseModel):
    """策略参数验证请求"""
    strategy_name: str = Field(..., description="策略名称")
    parameters: Dict[str, Any] = Field(..., description="参数字典")


class StrategyValidateResponse(BaseModel):
    """策略参数验证响应"""
    valid: bool
    message: str
    errors: Optional[List[str]] = None


class StrategyCategory(BaseModel):
    """策略分类"""
    id: str = Field(..., description="分类ID")
    name: str = Field(..., description="分类名称")
    description: str = Field("", description="分类描述")
    count: int = Field(0, description="该分类下的策略数量")


class StrategyCategoryListResponse(BaseModel):
    """策略分类列表响应"""
    categories: List[StrategyCategory]


class StrategyStats(BaseModel):
    """策略统计数据"""
    strategy_name: str = Field(..., description="策略名称")
    display_name: Optional[str] = Field(None, description="显示名称")
    total_backtests: int = Field(0, description="回测总次数")
    avg_return: float = Field(0.0, description="平均收益率(%)")
    best_return: float = Field(0.0, description="最高收益率(%)")
    worst_return: float = Field(0.0, description="最低收益率(%)")
    avg_sharpe_ratio: float = Field(0.0, description="平均夏普比率")
    avg_max_drawdown: float = Field(0.0, description="平均最大回撤(%)")
    avg_win_rate: float = Field(0.0, description="平均胜率(%)")
    win_rate: float = Field(0.0, description="胜率(兼容旧字段)")
    last_backtest: Optional[str] = Field(None, description="最近回测时间")
    rank: Optional[int] = Field(None, description="排名")


class StrategyLeaderboardResponse(BaseModel):
    """策略排行榜响应"""
    rankings: List[StrategyStats] = Field(default_factory=list, description="策略排行")


class LeaderboardEntry(BaseModel):
    """排行榜详情条目"""
    backtest_id: str = Field(..., description="回测ID")
    stock_code: str = Field(..., description="股票代码")
    stock_name: Optional[str] = Field(None, description="股票名称")
    start_date: str = Field(..., description="开始日期")
    end_date: str = Field(..., description="结束日期")
    total_return: float = Field(..., description="总收益率(%)")
    sharpe_ratio: float = Field(0.0, description="夏普比率")
    max_drawdown: float = Field(0.0, description="最大回撤(%)")
    win_rate: float = Field(0.0, description="胜率(%)")
    total_trades: int = Field(0, description="交易次数")
    created_at: str = Field(..., description="回测时间")


class StrategyLeaderboardDetail(BaseModel):
    """策略排行榜详情"""
    strategy_name: str = Field(..., description="策略名称")
    display_name: Optional[str] = Field(None, description="显示名称")
    total_backtests: int = Field(0, description="回测总次数")
    history: List[LeaderboardEntry] = Field(default_factory=list, description="回测历史")