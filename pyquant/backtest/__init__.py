# -*- coding: utf-8 -*-
"""
回测模块
"""
from .engine import BacktestEngine, BacktestConfig
from .portfolio import Portfolio, Position, PortfolioBacktester, PortfolioBacktestConfig, StrategyWeight
from .report import BacktestReport, TradeRecord
from .metrics import PerformanceMetricsCalculator, PerformanceMetricsResult

__all__ = [
    # 回测引擎
    "BacktestEngine",
    "BacktestConfig",
    # 组合管理
    "Portfolio",
    "Position",
    # 多策略组合
    "PortfolioBacktester",
    "PortfolioBacktestConfig",
    "StrategyWeight",
    # 报告
    "BacktestReport",
    "TradeRecord",
    # 绩效指标
    "PerformanceMetricsCalculator",
    "PerformanceMetricsResult",
]