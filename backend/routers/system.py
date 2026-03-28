# -*- coding: utf-8 -*-
"""
系统状态API路由
"""
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pyquant.data.database import get_session
from pyquant.data.models import StockBasic, DailyKline, TradeCalendar

router = APIRouter(prefix="/system", tags=["system"])


def get_db():
    """获取数据库会话"""
    session = get_session()
    try:
        yield session
    finally:
        session.close()


@router.get("/status", summary="获取系统状态")
async def get_system_status(db: Session = Depends(get_db)):
    """获取系统运行状态"""
    try:
        # 统计股票数量
        stock_count = db.execute(select(func.count(StockBasic.ts_code))).scalar()

        # 统计K线数据量
        kline_count = db.execute(select(func.count(DailyKline.id))).scalar()

        # 获取最后更新时间
        last_kline = db.execute(
            select(DailyKline).order_by(DailyKline.updated_at.desc()).limit(1)
        ).scalar_one_or_none()

        last_update = None
        if last_kline:
            last_update = last_kline.updated_at.isoformat()

        return {
            "status": "running",
            "stock_count": stock_count,
            "kline_count": kline_count,
            "last_update": last_update,
            "server_time": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "server_time": datetime.now().isoformat(),
        }


@router.get("/database/stats", summary="获取数据库统计")
async def get_database_stats(db: Session = Depends(get_db)):
    """获取数据库详细统计信息"""
    try:
        # 股票统计
        stock_count = db.execute(select(func.count(StockBasic.ts_code))).scalar()
        market_count = db.execute(
            select(func.count(func.distinct(StockBasic.market)))
        ).scalar()
        industry_count = db.execute(
            select(func.count(func.distinct(StockBasic.industry)))
        ).scalar()

        # K线统计
        kline_count = db.execute(select(func.count(DailyKline.id))).scalar()

        # 交易日历统计
        trade_days = db.execute(
            select(func.count(TradeCalendar.id)).where(TradeCalendar.is_open == 1)
        ).scalar()

        # 数据日期范围
        first_kline = db.execute(
            select(DailyKline).order_by(DailyKline.trade_date.asc()).limit(1)
        ).scalar_one_or_none()

        last_kline = db.execute(
            select(DailyKline).order_by(DailyKline.trade_date.desc()).limit(1)
        ).scalar_one_or_none()

        date_range = None
        if first_kline and last_kline:
            date_range = {
                "start": str(first_kline.trade_date),
                "end": str(last_kline.trade_date),
            }

        return {
            "stocks": {
                "total": stock_count,
                "markets": market_count,
                "industries": industry_count,
            },
            "klines": {
                "total": kline_count,
                "date_range": date_range,
            },
            "trade_calendar": {
                "trade_days": trade_days,
            },
        }
    except Exception as e:
        return {"error": str(e)}


@router.post("/update-data", summary="触发数据更新")
async def trigger_data_update():
    """触发后台数据更新任务"""
    try:
        from backend.services.scheduler_service import get_scheduler

        scheduler = get_scheduler()
        result = scheduler.trigger_update()

        return {
            "success": result.get("success", False),
            "message": "数据更新完成" if result.get("success") else f"更新失败: {result.get('error')}",
            "records_updated": result.get("records_updated", 0),
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"启动更新失败: {str(e)}",
            "timestamp": datetime.now().isoformat(),
        }


@router.get("/scheduler/status", summary="获取调度器状态")
async def get_scheduler_status():
    """获取调度器运行状态"""
    try:
        from backend.services.scheduler_service import get_scheduler

        scheduler = get_scheduler()
        jobs = scheduler.get_jobs()
        latest_log = scheduler.get_latest_log()

        return {
            "running": scheduler.is_running(),
            "jobs": jobs,
            "latest_update": latest_log,
        }
    except Exception as e:
        return {
            "running": False,
            "error": str(e),
        }


@router.post("/scheduler/start", summary="启动调度器")
async def start_scheduler():
    """启动定时调度器"""
    try:
        from backend.services.scheduler_service import get_scheduler

        scheduler = get_scheduler()
        scheduler.start()

        return {
            "success": True,
            "message": "调度器已启动",
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"启动失败: {str(e)}",
            "timestamp": datetime.now().isoformat(),
        }


@router.post("/scheduler/stop", summary="停止调度器")
async def stop_scheduler():
    """停止定时调度器"""
    try:
        from backend.services.scheduler_service import get_scheduler

        scheduler = get_scheduler()
        scheduler.stop()

        return {
            "success": True,
            "message": "调度器已停止",
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"停止失败: {str(e)}",
            "timestamp": datetime.now().isoformat(),
        }


@router.get("/scheduler/logs", summary="获取更新日志")
async def get_update_logs(
    limit: int = Query(20, ge=1, le=100, description="返回数量"),
    status: Optional[str] = Query(None, description="状态过滤"),
):
    """获取数据更新日志"""
    try:
        from backend.services.scheduler_service import get_scheduler

        scheduler = get_scheduler()
        logs = scheduler.get_update_logs(limit=limit, status=status)

        return {
            "logs": logs,
            "total": len(logs),
        }
    except Exception as e:
        return {
            "logs": [],
            "error": str(e),
        }


@router.get("/health", summary="健康检查")
async def health_check():
    """API健康检查端点"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}