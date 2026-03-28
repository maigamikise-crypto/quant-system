# -*- coding: utf-8 -*-
"""
策略API路由
"""
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.services.backtest_service import BacktestService
from backend.schemas.strategy import (
    StrategyInfo,
    StrategyListResponse,
    StrategyParameter,
    StrategyValidateRequest,
    StrategyValidateResponse,
    StrategyCategory,
    StrategyCategoryListResponse,
    StrategyStats,
    StrategyLeaderboardResponse,
    StrategyLeaderboardDetail,
    LeaderboardEntry,
    LeaderboardSortField,
)

router = APIRouter(prefix="/strategies", tags=["strategies"])

# 全局服务实例
_backtest_service = BacktestService()

# 分类定义
CATEGORIES = {
    "trend": {"name": "趋势策略", "description": "基于价格趋势的策略，在趋势形成时入场，趋势结束时离场"},
    "oscillator": {"name": "震荡指标", "description": "利用超买超卖信号进行交易，在价格极端位置反向操作"},
    "momentum": {"name": "动量策略", "description": "基于价格动量的策略，追踪强势股票，卖出弱势股票"},
}


@router.get("/categories", response_model=StrategyCategoryListResponse, summary="获取策略分类")
async def get_strategy_categories():
    """获取所有策略分类"""
    service = _backtest_service
    strategies = service.get_available_strategies()

    # 统计各分类的策略数量
    category_counts = {}
    for s in strategies:
        cat = s["category"]
        category_counts[cat] = category_counts.get(cat, 0) + 1

    # 构建分类列表
    categories = []
    for cat_id, cat_info in CATEGORIES.items():
        categories.append(StrategyCategory(
            id=cat_id,
            name=cat_info["name"],
            description=cat_info["description"],
            count=category_counts.get(cat_id, 0),
        ))

    # 添加未定义的分类
    for cat_id, count in category_counts.items():
        if cat_id not in CATEGORIES:
            categories.append(StrategyCategory(
                id=cat_id,
                name=cat_id,
                description="",
                count=count,
            ))

    return StrategyCategoryListResponse(categories=categories)


@router.get("/leaderboard", response_model=StrategyLeaderboardResponse, summary="获取策略排行榜")
async def get_strategy_leaderboard(
    sort_by: LeaderboardSortField = Query(LeaderboardSortField.AVG_RETURN, description="排序字段"),
    sort_order: str = Query("desc", description="排序方向 (asc/desc)"),
    limit: int = Query(10, ge=1, le=50, description="返回数量")
):
    """获取策略排行榜，支持多种排序维度"""
    service = _backtest_service
    history = service.get_backtest_history(limit=500)  # 获取更多历史用于统计

    # 按策略聚合统计
    strategy_stats = {}
    for record in history:
        strategy_name = record.get("strategy_name")
        if not strategy_name:
            continue

        if strategy_name not in strategy_stats:
            strategy_stats[strategy_name] = {
                "strategy_name": strategy_name,
                "total_backtests": 0,
                "returns": [],
                "sharpe_ratios": [],
                "max_drawdowns": [],
                "win_rates": [],
                "last_backtest": None,
            }

        stats = strategy_stats[strategy_name]
        stats["total_backtests"] += 1

        # 解析收益率字符串 (如 "12.5%")
        return_str = record.get("total_return", "0%")
        try:
            return_val = float(return_str.replace("%", ""))
            stats["returns"].append(return_val)
        except (ValueError, AttributeError):
            pass

        # 从报告对象中提取更多指标
        report = record.get("report")
        if report:
            # 提取夏普比率
            try:
                sharpe = float(report.sharpe_ratio)
                stats["sharpe_ratios"].append(sharpe)
            except (ValueError, AttributeError):
                pass

            # 提取最大回撤
            try:
                mdd = float(report.max_drawdown)
                stats["max_drawdowns"].append(mdd * 100)  # 转换为百分比
            except (ValueError, AttributeError):
                pass

            # 提取胜率
            try:
                wr = float(report.win_rate)
                stats["win_rates"].append(wr * 100)  # 转换为百分比
            except (ValueError, AttributeError):
                pass

        # 更新最近回测时间
        created_at = record.get("created_at")
        if created_at:
            if not stats["last_backtest"] or created_at > stats["last_backtest"]:
                stats["last_backtest"] = created_at

    # 计算平均值并构建排行榜
    rankings = []
    for strategy_name, stats in strategy_stats.items():
        # 获取策略显示名称
        strategy_info = _backtest_service.get_strategy_info(strategy_name)
        display_name = strategy_info.get("display_name") if strategy_info else strategy_name

        avg_return = sum(stats["returns"]) / len(stats["returns"]) if stats["returns"] else 0
        best_return = max(stats["returns"]) if stats["returns"] else 0
        worst_return = min(stats["returns"]) if stats["returns"] else 0
        avg_sharpe = sum(stats["sharpe_ratios"]) / len(stats["sharpe_ratios"]) if stats["sharpe_ratios"] else 0
        avg_mdd = sum(stats["max_drawdowns"]) / len(stats["max_drawdowns"]) if stats["max_drawdowns"] else 0
        avg_wr = sum(stats["win_rates"]) / len(stats["win_rates"]) if stats["win_rates"] else 0

        rankings.append(StrategyStats(
            strategy_name=strategy_name,
            display_name=display_name,
            total_backtests=stats["total_backtests"],
            avg_return=round(avg_return, 2),
            best_return=round(best_return, 2),
            worst_return=round(worst_return, 2),
            avg_sharpe_ratio=round(avg_sharpe, 2),
            avg_max_drawdown=round(avg_mdd, 2),
            avg_win_rate=round(avg_wr, 2),
            win_rate=round(avg_wr, 2),
            last_backtest=stats["last_backtest"],
        ))

    # 根据排序字段排序
    reverse = sort_order.lower() == "desc"
    if sort_by == LeaderboardSortField.TOTAL_RETURN:
        rankings.sort(key=lambda x: x.best_return, reverse=reverse)
    elif sort_by == LeaderboardSortField.AVG_RETURN:
        rankings.sort(key=lambda x: x.avg_return, reverse=reverse)
    elif sort_by == LeaderboardSortField.SHARPE_RATIO:
        rankings.sort(key=lambda x: x.avg_sharpe_ratio, reverse=reverse)
    elif sort_by == LeaderboardSortField.MAX_DRAWDOWN:
        rankings.sort(key=lambda x: x.avg_max_drawdown, reverse=reverse)
    elif sort_by == LeaderboardSortField.WIN_RATE:
        rankings.sort(key=lambda x: x.avg_win_rate, reverse=reverse)
    elif sort_by == LeaderboardSortField.BEST_RETURN:
        rankings.sort(key=lambda x: x.best_return, reverse=reverse)

    # 添加排名
    for i, ranking in enumerate(rankings):
        ranking.rank = i + 1

    return StrategyLeaderboardResponse(rankings=rankings[:limit])


@router.get("/leaderboard/detail", response_model=StrategyLeaderboardDetail, summary="获取策略排行榜详情")
async def get_strategy_leaderboard_detail(
    strategy_name: str = Query(..., description="策略名称"),
    limit: int = Query(20, ge=1, le=100, description="返回数量")
):
    """获取指定策略的详细回测历史"""
    service = _backtest_service
    history = service.get_backtest_history(limit=500)

    # 过滤指定策略的记录
    strategy_records = [
        r for r in history
        if r.get("strategy_name") == strategy_name
    ]

    if not strategy_records:
        raise HTTPException(status_code=404, detail=f"策略 {strategy_name} 没有回测记录")

    # 获取策略显示名称
    strategy_info = service.get_strategy_info(strategy_name)
    display_name = strategy_info.get("display_name") if strategy_info else strategy_name

    # 构建历史记录
    history_entries = []
    for record in strategy_records[:limit]:
        report = record.get("report")

        # 解析收益率
        return_str = record.get("total_return", "0%")
        try:
            total_return = float(return_str.replace("%", ""))
        except (ValueError, AttributeError):
            total_return = 0.0

        # 从报告中提取指标
        sharpe_ratio = 0.0
        max_drawdown = 0.0
        win_rate = 0.0
        total_trades = 0

        if report:
            try:
                sharpe_ratio = float(report.sharpe_ratio)
            except (ValueError, AttributeError):
                pass
            try:
                max_drawdown = float(report.max_drawdown) * 100
            except (ValueError, AttributeError):
                pass
            try:
                win_rate = float(report.win_rate) * 100
            except (ValueError, AttributeError):
                pass
            try:
                total_trades = int(report.total_trades)
            except (ValueError, AttributeError):
                pass

        history_entries.append(LeaderboardEntry(
            backtest_id=record.get("id", ""),
            stock_code=record.get("ts_code", ""),
            start_date=str(record.get("start_date", "")),
            end_date=str(record.get("end_date", "")),
            total_return=round(total_return, 2),
            sharpe_ratio=round(sharpe_ratio, 2),
            max_drawdown=round(max_drawdown, 2),
            win_rate=round(win_rate, 2),
            total_trades=total_trades,
            created_at=record.get("created_at", ""),
        ))

    # 按创建时间排序
    history_entries.sort(key=lambda x: x.created_at, reverse=True)

    return StrategyLeaderboardDetail(
        strategy_name=strategy_name,
        display_name=display_name,
        total_backtests=len(strategy_records),
        history=history_entries,
    )


@router.get("", response_model=StrategyListResponse, summary="获取策略列表")
async def get_strategies(category: Optional[str] = Query(None, description="按分类过滤")):
    """获取所有可用策略"""
    service = _backtest_service
    strategies = service.get_available_strategies()

    # 按分类过滤
    if category:
        strategies = [s for s in strategies if s["category"] == category]

    result = []
    for s in strategies:
        params = [StrategyParameter(**p) for p in s["parameters"]]
        result.append(StrategyInfo(
            name=s["name"],
            display_name=s["display_name"],
            description=s["description"],
            category=s["category"],
            parameters=params,
        ))

    return StrategyListResponse(strategies=result)


@router.get("/{strategy_name}", response_model=StrategyInfo, summary="获取策略详情")
async def get_strategy_detail(strategy_name: str):
    """获取指定策略的详细信息"""
    service = _backtest_service
    info = service.get_strategy_info(strategy_name)

    if not info:
        raise HTTPException(status_code=404, detail=f"策略 {strategy_name} 不存在")

    params = [StrategyParameter(**p) for p in info["parameters"]]
    return StrategyInfo(
        name=info["name"],
        display_name=info["display_name"],
        description=info["description"],
        category=info["category"],
        parameters=params,
    )


@router.post("/validate", response_model=StrategyValidateResponse, summary="验证策略参数")
async def validate_strategy_parameters(request: StrategyValidateRequest):
    """验证策略参数是否有效"""
    service = _backtest_service
    valid, message, errors = service.validate_parameters(
        request.strategy_name, request.parameters
    )

    return StrategyValidateResponse(
        valid=valid,
        message=message,
        errors=errors if errors else None,
    )