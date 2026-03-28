# -*- coding: utf-8 -*-
"""
Trading related Pydantic schemas
"""
from typing import Optional, List
from pydantic import BaseModel, Field
from decimal import Decimal


class OrderRequest(BaseModel):
    """下单请求"""
    ts_code: str = Field(..., description="股票代码")
    direction: str = Field(..., description="方向: buy/sell")
    order_type: str = Field("limit", description="订单类型: market/limit")
    price: float = Field(..., description="价格")
    volume: int = Field(..., description="数量（股）")


class OrderResponse(BaseModel):
    """订单响应"""
    order_id: str = Field(..., description="订单ID")
    ts_code: str = Field(..., description="股票代码")
    direction: str = Field(..., description="方向")
    order_type: str = Field(..., description="订单类型")
    price: float = Field(..., description="委托价格")
    volume: int = Field(..., description="委托数量")
    filled_volume: int = Field(0, description="成交数量")
    filled_price: float = Field(0.0, description="成交价格")
    status: str = Field(..., description="状态")
    message: str = Field("", description="消息")
    created_at: str = Field(..., description="创建时间")
    updated_at: str = Field(..., description="更新时间")


class PositionResponse(BaseModel):
    """持仓响应"""
    ts_code: str = Field(..., description="股票代码")
    name: Optional[str] = Field(None, description="股票名称")
    volume: int = Field(..., description="持仓数量")
    available_volume: int = Field(..., description="可用数量")
    avg_cost: float = Field(..., description="成本价")
    current_price: float = Field(..., description="当前价")
    market_value: float = Field(..., description="市值")
    profit: float = Field(..., description="盈亏金额")
    profit_pct: float = Field(..., description="盈亏比例(%)")


class AccountResponse(BaseModel):
    """账户响应"""
    total_asset: float = Field(..., description="总资产")
    cash: float = Field(..., description="现金")
    market_value: float = Field(..., description="持仓市值")
    frozen_cash: float = Field(0.0, description="冻结资金")
    available_cash: float = Field(..., description="可用资金")


class TradeResponse(BaseModel):
    """成交响应"""
    order_id: str = Field(..., description="订单ID")
    ts_code: str = Field(..., description="股票代码")
    direction: str = Field(..., description="方向")
    volume: int = Field(..., description="成交数量")
    price: float = Field(..., description="成交价格")
    amount: float = Field(..., description="成交金额")
    time: str = Field(..., description="成交时间")


class PositionListResponse(BaseModel):
    """持仓列表响应"""
    positions: List[PositionResponse] = Field(default_factory=list)
    total_profit: float = Field(0.0, description="总盈亏")
    total_profit_pct: float = Field(0.0, description="总盈亏比例(%)")


class OrderListResponse(BaseModel):
    """订单列表响应"""
    orders: List[OrderResponse] = Field(default_factory=list)
    total: int = Field(0, description="总数量")


class TradeListResponse(BaseModel):
    """成交列表响应"""
    trades: List[TradeResponse] = Field(default_factory=list)
    total: int = Field(0, description="总数量")


# ============= Trading Settings Schemas =============

class BrokerTypeResponse(BaseModel):
    """Broker类型响应"""
    type: str = Field(..., description="类型标识")
    name: str = Field(..., description="类型名称")
    requires_connection: bool = Field(False, description="是否需要连接")


class TradingSettingsResponse(BaseModel):
    """交易设置响应"""
    broker_type: str = Field(..., description="券商类型")
    account_id: str = Field(..., description="账户ID")
    initial_cash: float = Field(..., description="初始资金")
    base_url: Optional[str] = Field(None, description="API地址")
    api_key: Optional[str] = Field(None, description="API Key")
    commission_rate: float = Field(0.0003, description="佣金费率")
    stamp_duty_rate: float = Field(0.001, description="印花税率")
    min_commission: float = Field(5.0, description="最低佣金")
    max_position_ratio: float = Field(0.8, description="最大仓位比例")
    max_single_trade_ratio: float = Field(0.2, description="单笔最大比例")
    enable_risk_control: bool = Field(True, description="启用风控")
    is_connected: bool = Field(False, description="是否已连接")


class TradingSettingsRequest(BaseModel):
    """交易设置请求"""
    broker_type: str = Field(..., description="券商类型")
    account_id: Optional[str] = Field(None, description="账户ID")
    initial_cash: Optional[float] = Field(1000000, description="初始资金")
    base_url: Optional[str] = Field(None, description="API地址")
    api_key: Optional[str] = Field(None, description="API Key")
    api_secret: Optional[str] = Field(None, description="API Secret")
    commission_rate: Optional[float] = Field(0.0003, description="佣金费率")
    stamp_duty_rate: Optional[float] = Field(0.001, description="印花税率")
    min_commission: Optional[float] = Field(5.0, description="最低佣金")
    max_position_ratio: Optional[float] = Field(0.8, description="最大仓位比例")
    max_single_trade_ratio: Optional[float] = Field(0.2, description="单笔最大比例")
    enable_risk_control: Optional[bool] = Field(True, description="启用风控")
