# -*- coding: utf-8 -*-
"""
Data management related Pydantic schemas
"""
from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class DataStatsResponse(BaseModel):
    """数据统计响应"""
    stocks: dict = Field(..., description="股票统计")
    klines: dict = Field(..., description="K线数据统计")
    coverage: dict = Field(..., description="数据覆盖范围")
    last_update: Optional[str] = Field(None, description="最后更新时间")

    class Config:
        from_attributes = True


class StockCoverageItem(BaseModel):
    """单只股票数据覆盖信息"""
    ts_code: str = Field(..., description="TS代码")
    name: Optional[str] = Field(None, description="股票名称")
    kline_count: int = Field(0, description="K线数据条数")
    first_date: Optional[date] = Field(None, description="最早数据日期")
    last_date: Optional[date] = Field(None, description="最新数据日期")
    data_completeness: float = Field(0.0, description="数据完整度(0-1)")

    class Config:
        from_attributes = True


class DataCoverageResponse(BaseModel):
    """数据覆盖范围响应"""
    total_stocks: int = Field(..., description="总股票数量")
    covered_stocks: int = Field(..., description="有K线数据的股票数量")
    coverage_rate: float = Field(..., description="覆盖率(0-1)")
    date_range: dict = Field(..., description="数据日期范围")
    stocks: List[StockCoverageItem] = Field(default=[], description="股票覆盖详情")

    class Config:
        from_attributes = True


class DataUpdateStatusResponse(BaseModel):
    """数据更新状态响应"""
    is_updating: bool = Field(..., description="是否正在更新")
    last_update_start: Optional[str] = Field(None, description="上次更新开始时间")
    last_update_end: Optional[str] = Field(None, description="上次更新结束时间")
    last_update_status: Optional[str] = Field(None, description="上次更新状态")
    update_progress: Optional[float] = Field(None, description="更新进度(0-100)")

    class Config:
        from_attributes = True
