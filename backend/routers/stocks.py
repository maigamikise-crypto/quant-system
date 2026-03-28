# -*- coding: utf-8 -*-
"""
股票数据API路由
"""
from datetime import date
from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
import pandas as pd

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pyquant.data.database import get_session
from backend.services.stock_service import StockService
from backend.schemas.stock import (
    StockBasicResponse,
    StockListResponse,
    KlineResponse,
    KlineListResponse,
)
from pyquant.strategy.indicators import moving_average, exponential_moving_average, bollinger_bands

router = APIRouter(prefix="/stocks", tags=["stocks"])


def get_db():
    """获取数据库会话"""
    session = get_session()
    try:
        yield session
    finally:
        session.close()


@router.get("", response_model=StockListResponse, summary="获取股票列表")
async def get_stocks(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    market: Optional[str] = Query(None, description="市场类型"),
    industry: Optional[str] = Query(None, description="行业"),
    db: Session = Depends(get_db),
):
    """获取股票列表，支持分页和搜索"""
    service = StockService(db)
    stocks, total = service.get_stock_list(
        page=page,
        page_size=page_size,
        keyword=keyword,
        market=market,
        industry=industry,
    )

    total_pages = (total + page_size - 1) // page_size

    return StockListResponse(
        items=[StockBasicResponse.model_validate(s) for s in stocks],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/search", summary="股票搜索")
async def search_stocks(
    keyword: str = Query(..., min_length=1, description="搜索关键词"),
    limit: int = Query(10, ge=1, le=100, description="返回数量限制"),
    db: Session = Depends(get_db),
):
    """快速搜索股票"""
    service = StockService(db)
    stocks = service.search_stocks(keyword, limit)
    return {
        "items": [StockBasicResponse.model_validate(s) for s in stocks],
        "total": len(stocks),
    }


@router.get("/markets", summary="获取市场类型列表")
async def get_markets(db: Session = Depends(get_db)):
    """获取所有市场类型"""
    service = StockService(db)
    markets = service.get_market_list()
    return {"markets": markets}


@router.get("/industries", summary="获取行业列表")
async def get_industries(db: Session = Depends(get_db)):
    """获取所有行业"""
    service = StockService(db)
    industries = service.get_industry_list()
    return {"industries": industries}


@router.get("/{ts_code}", response_model=StockBasicResponse, summary="获取股票详情")
async def get_stock_detail(ts_code: str, db: Session = Depends(get_db)):
    """根据股票代码获取详细信息"""
    service = StockService(db)
    stock = service.get_stock_by_code(ts_code)

    if not stock:
        raise HTTPException(status_code=404, detail=f"股票 {ts_code} 不存在")

    return StockBasicResponse.model_validate(stock)


@router.get("/{ts_code}/kline", response_model=KlineListResponse, summary="获取K线数据")
async def get_kline(
    ts_code: str,
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    db: Session = Depends(get_db),
):
    """获取股票K线数据"""
    service = StockService(db)

    # 先检查股票是否存在
    stock = service.get_stock_by_code(ts_code)
    if not stock:
        raise HTTPException(status_code=404, detail=f"股票 {ts_code} 不存在")

    klines = service.get_kline_data(ts_code, start_date, end_date)

    return KlineListResponse(
        items=[KlineResponse.model_validate(k) for k in klines],
        total=len(klines),
    )


@router.get("/{ts_code}/kline-with-indicators", summary="获取K线数据（含指标）")
async def get_kline_with_indicators(
    ts_code: str,
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    indicators: Optional[str] = Query(None, description="指标列表，逗号分隔，如 MA5,MA10,MA20,BOLL"),
    db: Session = Depends(get_db),
):
    """获取股票K线数据和技术指标"""
    service = StockService(db)

    # 先检查股票是否存在
    stock = service.get_stock_by_code(ts_code)
    if not stock:
        raise HTTPException(status_code=404, detail=f"股票 {ts_code} 不存在")

    klines = service.get_kline_data(ts_code, start_date, end_date)

    if not klines:
        return {"items": [], "total": 0}

    # 转换为 DataFrame
    df = pd.DataFrame([{
        'trade_date': k.trade_date,
        'open': k.open,
        'high': k.high,
        'low': k.low,
        'close': k.close,
        'pre_close': k.pre_close,
        'volume': k.volume,
        'amount': k.amount,
        'pct_chg': k.pct_chg,
    } for k in klines])

    # 解析指标参数
    indicator_list = indicators.split(',') if indicators else ['MA5', 'MA10', 'MA20']
    indicator_list = [ind.strip().upper() for ind in indicator_list]

    # 计算指标
    close_series = df['close']

    # MA 指标
    ma_periods = {'MA5': 5, 'MA10': 10, 'MA20': 20, 'MA60': 60}
    for ind in indicator_list:
        if ind in ma_periods:
            df[ind.lower()] = moving_average(close_series, ma_periods[ind])

    # EMA 指标
    ema_periods = {'EMA12': 12, 'EMA26': 26}
    for ind in indicator_list:
        if ind in ema_periods:
            df[ind.lower()] = exponential_moving_average(close_series, ema_periods[ind])

    # BOLL 布林带
    if 'BOLL' in indicator_list:
        upper, middle, lower = bollinger_bands(close_series, period=20, std_dev=2.0)
        df['boll_upper'] = upper
        df['boll_middle'] = middle
        df['boll_lower'] = lower

    # 构建返回数据
    items = []
    for _, row in df.iterrows():
        item = {
            'ts_code': ts_code,
            'trade_date': row['trade_date'],
            'open': row['open'],
            'high': row['high'],
            'low': row['low'],
            'close': row['close'],
            'pre_close': row['pre_close'],
            'volume': row['volume'],
            'amount': row['amount'],
            'pct_chg': row['pct_chg'],
        }

        # 添加指标值
        for col in df.columns:
            if col not in item and col != 'trade_date':
                val = row[col]
                if pd.notna(val):
                    item[col] = float(val)

        items.append(item)

    return {"items": items, "total": len(items)}