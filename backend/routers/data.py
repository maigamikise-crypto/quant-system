# -*- coding: utf-8 -*-
"""
数据管理API路由
"""
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pyquant.data.database import get_session
from backend.services.data_service import DataService
from backend.schemas.data import (
    DataStatsResponse,
    DataCoverageResponse,
    DataUpdateStatusResponse,
)

router = APIRouter(prefix="/data", tags=["data"])


def get_db():
    """获取数据库会话"""
    session = get_session()
    try:
        yield session
    finally:
        session.close()


@router.get("/stats", response_model=DataStatsResponse, summary="获取数据统计信息")
async def get_data_stats(db: Session = Depends(get_db)):
    """
    获取数据统计信息，包括：
    - 股票统计（总数、市场数、行业数）
    - K线数据统计（总数、平均每只股票K线数）
    - 数据覆盖范围（有数据的股票数、覆盖率、日期范围）
    - 最后更新时间
    """
    try:
        service = DataService(db)
        stats = service.get_data_stats()
        return DataStatsResponse(**stats)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取数据统计失败: {str(e)}")


@router.get("/coverage", response_model=DataCoverageResponse, summary="获取数据覆盖范围")
async def get_data_coverage(
    ts_code: Optional[str] = Query(None, description="股票代码，为空时返回所有股票"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
):
    """
    获取数据覆盖范围信息，包括：
    - 总股票数量
    - 有K线数据的股票数量
    - 覆盖率
    - 数据日期范围
    - 每只股票的数据覆盖详情
    """
    try:
        service = DataService(db)
        coverage = service.get_data_coverage(
            ts_code=ts_code,
            page=page,
            page_size=page_size,
        )
        return DataCoverageResponse(**coverage)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取数据覆盖范围失败: {str(e)}")


@router.get("/update-status", response_model=DataUpdateStatusResponse, summary="获取数据更新状态")
async def get_update_status(db: Session = Depends(get_db)):
    """
    获取数据更新状态，包括：
    - 是否正在更新
    - 上次更新时间
    - 更新状态
    - 更新进度
    """
    try:
        service = DataService(db)
        status = service.get_update_status()
        return DataUpdateStatusResponse(**status)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取更新状态失败: {str(e)}")
