# -*- coding: utf-8 -*-
"""
Stock related Pydantic schemas
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field


class StockBasicResponse(BaseModel):
    """股票基础信息响应"""
    ts_code: str = Field(..., description="TS代码")
    symbol: Optional[str] = Field(None, description="股票代码")
    name: Optional[str] = Field(None, description="股票名称")
    area: Optional[str] = Field(None, description="地域")
    industry: Optional[str] = Field(None, description="所属行业")
    market: Optional[str] = Field(None, description="市场类型")
    list_date: Optional[date] = Field(None, description="上市日期")
    delist_date: Optional[date] = Field(None, description="退市日期")
    is_hs: Optional[str] = Field(None, description="是否沪深港通标的")

    class Config:
        from_attributes = True


class StockListResponse(BaseModel):
    """股票列表响应"""
    items: List[StockBasicResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class KlineResponse(BaseModel):
    """K线数据响应"""
    ts_code: str
    trade_date: date
    open: Optional[Decimal] = None
    high: Optional[Decimal] = None
    low: Optional[Decimal] = None
    close: Optional[Decimal] = None
    pre_close: Optional[Decimal] = None
    volume: Optional[int] = None
    amount: Optional[Decimal] = None
    pct_chg: Optional[Decimal] = None

    class Config:
        from_attributes = True


class KlineListResponse(BaseModel):
    """K线数据列表响应"""
    items: List[KlineResponse]
    total: int


class StockSearchRequest(BaseModel):
    """股票搜索请求"""
    keyword: str = Field(..., min_length=1, max_length=50, description="搜索关键词")
    limit: int = Field(10, ge=1, le=100, description="返回数量限制")