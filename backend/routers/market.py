# -*- coding: utf-8 -*-
"""
市场行情 API 路由
"""
from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pyquant.data.database import get_session
from backend.services.stock_service import StockService

router = APIRouter(prefix="/market", tags=["market"])


def get_db():
    """获取数据库会话"""
    session = get_session()
    try:
        yield session
    finally:
        session.close()


@router.get("/quote/{ts_code}", summary="获取股票行情")
async def get_quote(ts_code: str, db: Session = Depends(get_db)):
    """
    获取单只股票的最新行情

    - **ts_code**: 股票代码（如 000001.SZ）
    """
    service = StockService(db)
    quote = service.get_latest_quote(ts_code)

    if not quote:
        raise HTTPException(status_code=404, detail=f"股票 {ts_code} 不存在")

    return quote


@router.post("/quotes", summary="批量获取行情")
async def get_quotes(ts_codes: List[str] = Query(..., description="股票代码列表"), db: Session = Depends(get_db)):
    """
    批量获取多只股票的最新行情

    - **ts_codes**: 股票代码列表
    """
    service = StockService(db)
    quotes = service.get_latest_quotes(ts_codes)
    return {"quotes": quotes}