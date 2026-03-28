# -*- coding: utf-8 -*-
"""
FastAPI应用入口
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.routers import stocks_router, backtest_router, strategies_router, system_router, tasks_router, data_router, trading_router, factors_router, market_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    print("Starting Quant System API...")

    # 初始化数据库表
    from pyquant.data.database import init_database
    init_database()

    # 启动调度器
    try:
        from backend.services.scheduler_service import get_scheduler
        scheduler = get_scheduler()
        scheduler.start()
        print("Scheduler started successfully")
    except Exception as e:
        print(f"Failed to start scheduler: {e}")

    yield

    # 关闭时清理
    print("Shutting down Quant System API...")

    # 停止调度器
    try:
        from backend.services.scheduler_service import get_scheduler
        scheduler = get_scheduler()
        scheduler.stop()
        print("Scheduler stopped")
    except Exception:
        pass


app = FastAPI(
    title="量化交易系统 API",
    description="A股量化交易系统后端API，提供股票数据查询、策略回测等功能",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(stocks_router, prefix="/api")
app.include_router(backtest_router, prefix="/api")
app.include_router(strategies_router, prefix="/api")
app.include_router(system_router, prefix="/api")
app.include_router(tasks_router, prefix="/api")
app.include_router(data_router, prefix="/api")
app.include_router(trading_router, prefix="/api")
app.include_router(factors_router, prefix="/api")
app.include_router(market_router, prefix="/api")


@app.get("/", summary="API根路径")
async def root():
    """API根路径，返回基本信息"""
    return {
        "name": "量化交易系统 API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", summary="健康检查")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy", "service": "quant-system-api"}


@app.get("/api", summary="API信息")
async def api_info():
    """API信息端点"""
    return {
        "endpoints": {
            "stocks": "/api/stocks",
            "backtest": "/api/backtest",
            "strategies": "/api/strategies",
            "system": "/api/system",
            "data": "/api/data",
            "trade": "/api/trade",
            "factors": "/api/factors",
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )