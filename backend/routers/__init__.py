# -*- coding: utf-8 -*-
"""
API Router modules
"""
from .stocks import router as stocks_router
from .backtest import router as backtest_router
from .strategies import router as strategies_router
from .system import router as system_router
from .tasks import router as tasks_router
from .data import router as data_router
from .trading import router as trading_router
from .factors import router as factors_router
from .market import router as market_router

__all__ = [
    "stocks_router",
    "backtest_router",
    "strategies_router",
    "system_router",
    "tasks_router",
    "data_router",
    "trading_router",
    "factors_router",
    "market_router",
]