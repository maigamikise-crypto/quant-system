# -*- coding: utf-8 -*-
"""
回测API路由
"""
from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException, BackgroundTasks
from decimal import Decimal

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.services.backtest_service import BacktestService
from backend.schemas.backtest import (
    BacktestRequest,
    BacktestResponse,
    BacktestReportResponse,
    BacktestHistoryResponse,
    BacktestHistoryItem,
    PortfolioBacktestRequest,
    PortfolioBacktestResponse,
    StrategyComparisonItem,
)

router = APIRouter(prefix="/backtest", tags=["backtest"])

# 全局服务实例
_backtest_service = BacktestService()


@router.post("/run", response_model=BacktestResponse, summary="运行回测")
async def run_backtest(request: BacktestRequest):
    """
    运行策略回测

    - **ts_code**: 股票代码
    - **strategy_name**: 策略名称
    - **start_date**: 开始日期
    - **end_date**: 结束日期
    - **initial_cash**: 初始资金
    - **parameters**: 策略参数
    """
    try:
        service = _backtest_service

        # 验证策略参数
        if request.parameters:
            valid, msg, errors = service.validate_parameters(
                request.strategy_name, request.parameters
            )
            if not valid:
                return BacktestResponse(success=False, message=msg)

        # 运行回测
        report = service.run_backtest(
            ts_code=request.ts_code,
            strategy_name=request.strategy_name,
            start_date=request.start_date,
            end_date=request.end_date,
            initial_cash=request.initial_cash,
            parameters=request.parameters,
        )

        # 保存结果
        record_id = service.save_backtest_result(
            ts_code=request.ts_code,
            strategy_name=request.strategy_name,
            start_date=request.start_date,
            end_date=request.end_date,
            report=report,
        )

        # 格式化响应
        report_response = service.format_report_response(report)

        return BacktestResponse(
            success=True,
            message="回测完成",
            report=report_response,
        )

    except ValueError as e:
        return BacktestResponse(success=False, message=str(e))
    except Exception as e:
        return BacktestResponse(success=False, message=f"回测失败: {str(e)}")


@router.get("/history", response_model=BacktestHistoryResponse, summary="回测历史记录")
async def get_backtest_history(limit: int = Query(20, ge=1, le=100)):
    """获取历史回测记录"""
    service = _backtest_service
    records = service.get_backtest_history(limit)

    items = []
    for r in records:
        items.append(BacktestHistoryItem(
            id=r["id"],
            ts_code=r["ts_code"],
            strategy_name=r["strategy_name"],
            start_date=r["start_date"],
            end_date=r["end_date"],
            total_return=f"{r['total_return'] * 100:.2f}%",
            created_at=r["created_at"],
        ))

    return BacktestHistoryResponse(items=items, total=len(items))


@router.get("/{record_id}", summary="获取回测报告详情")
async def get_backtest_report(record_id: str):
    """根据ID获取回测报告详情"""
    service = _backtest_service
    record = service.get_backtest_report(record_id)

    if not record:
        raise HTTPException(status_code=404, detail=f"回测记录 {record_id} 不存在")

    report = record["report"]
    report_response = service.format_report_response(report)

    return {
        "id": record_id,
        "ts_code": record["ts_code"],
        "strategy_name": record["strategy_name"],
        "start_date": record["start_date"],
        "end_date": record["end_date"],
        "created_at": record["created_at"],
        "report": report_response,
    }


@router.post("/portfolio/run", response_model=PortfolioBacktestResponse, summary="运行组合回测")
async def run_portfolio_backtest(request: PortfolioBacktestRequest):
    """
    运行多策略组合回测

    - **ts_code**: 股票代码
    - **strategies**: 策略权重配置列表（权重和必须为1）
    - **start_date**: 开始日期
    - **end_date**: 结束日期
    - **initial_cash**: 初始资金
    """
    try:
        service = _backtest_service

        # 运行组合回测
        report, comparison_list = service.run_portfolio_backtest(
            ts_code=request.ts_code,
            strategies=request.strategies,
            start_date=request.start_date,
            end_date=request.end_date,
            initial_cash=request.initial_cash,
        )

        # 格式化报告响应
        report_response = service.format_report_response(report)

        # 格式化策略对比
        strategy_comparison = [
            StrategyComparisonItem(**item) for item in comparison_list
        ]

        return PortfolioBacktestResponse(
            success=True,
            message="组合回测完成",
            report=report_response,
            strategy_comparison=strategy_comparison,
        )

    except ValueError as e:
        return PortfolioBacktestResponse(success=False, message=str(e))
    except Exception as e:
        return PortfolioBacktestResponse(success=False, message=f"组合回测失败: {str(e)}")