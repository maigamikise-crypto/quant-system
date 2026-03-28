# -*- coding: utf-8 -*-
"""
Factor Research API Router
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Query
import pandas as pd

from ..schemas.factors import (
    FactorInfo, FactorListResponse,
    FactorCalculateRequest, FactorCalculateResponse,
    ICAnalysisRequest, ICAnalysisResponse, ICStats,
    CorrelationRequest, CorrelationResponse, CorrelationMatrix,
    FactorBacktestRequest, FactorBacktestResponse, QuantileStats,
    QuantileReturns
)

# 导入因子模块
import sys
sys.path.insert(0, '/app')
from pyquant.factors import (
    get_all_factors, get_factor,
    ICAnalyzer, calculate_forward_returns,
    FactorCorrelation,
    SingleFactorBacktest
)
from pyquant.factors.ic_analysis import ICAnalyzer
from pyquant.data import Database

router = APIRouter(prefix="/factors", tags=["factors"])

# 数据库实例
db = Database()


@router.get("/list", response_model=FactorListResponse)
async def get_factor_list():
    """获取可用因子列表"""
    try:
        factors = get_all_factors()
        return FactorListResponse(
            factors=[FactorInfo(**f) for f in factors],
            total=len(factors)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取因子列表失败: {str(e)}")


@router.post("/calculate", response_model=List[FactorCalculateResponse])
async def calculate_factor(request: FactorCalculateRequest):
    """计算指定因子的值"""
    try:
        factor = get_factor(request.factor_id, **request.params)
        if not factor:
            raise HTTPException(status_code=404, detail=f"因子不存在: {request.factor_id}")

        # 如果没有指定股票代码，取一些示例股票
        if request.ts_code:
            ts_codes = [request.ts_code]
        else:
            # 获取一些活跃股票
            ts_codes = ["000001.SZ", "000002.SZ", "600000.SH", "600519.SH", "000858.SZ"]

        results = []

        for ts_code in ts_codes:
            try:
                # 获取股票数据
                stock_data = db.get_daily_data(ts_code)

                if stock_data is None or len(stock_data) == 0:
                    continue

                # 日期筛选
                if request.start_date:
                    stock_data = stock_data[stock_data.index >= request.start_date]
                if request.end_date:
                    stock_data = stock_data[stock_data.index <= request.end_date]

                if len(stock_data) < 20:
                    continue

                # 计算因子值
                factor_values = factor.calculate(stock_data)

                # 转换为列表
                values = []
                for date, value in factor_values.dropna().items():
                    values.append({
                        "date": date.strftime("%Y-%m-%d"),
                        "value": float(value)
                    })

                if values:
                    results.append(FactorCalculateResponse(
                        factor_id=request.factor_id,
                        ts_code=ts_code,
                        values=values
                    ))

            except Exception as e:
                continue

        return results

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算因子失败: {str(e)}")


@router.post("/ic-analysis", response_model=ICAnalysisResponse)
async def ic_analysis(request: ICAnalysisRequest):
    """执行 IC/IR 分析"""
    try:
        factor = get_factor(request.factor_id, **request.params)
        if not factor:
            raise HTTPException(status_code=404, detail=f"因子不存在: {request.factor_id}")

        # 获取股票池
        if request.universe:
            ts_codes = request.universe
        else:
            # 默认使用一些大盘股
            ts_codes = ["000001.SZ", "000002.SZ", "000858.SZ", "002415.SZ",
                       "600000.SH", "600519.SH", "601318.SH", "601888.SH"]

        # 获取股票数据
        stock_data = {}
        for ts_code in ts_codes:
            try:
                data = db.get_daily_data(ts_code)
                if data is not None and len(data) > 50:
                    # 日期筛选
                    data = data[(data.index >= request.start_date) & (data.index <= request.end_date)]
                    if len(data) > 20:
                        stock_data[ts_code] = data
            except:
                continue

        if not stock_data:
            raise HTTPException(status_code=400, detail="无法获取有效股票数据")

        # 构建因子值和收益数据
        factor_values_dict = {}
        price_data = {}

        for ts_code, data in stock_data.items():
            fv = factor.calculate(data)
            factor_values_dict[ts_code] = fv
            price_data[ts_code] = data['close']

        factor_df = pd.DataFrame(factor_values_dict)
        price_df = pd.DataFrame(price_data)

        # 计算前瞻收益（下一期收益）
        returns_df = price_df.pct_change().shift(-1)

        # 对齐日期
        common_dates = factor_df.index.intersection(returns_df.index)
        factor_df = factor_df.loc[common_dates]
        returns_df = returns_df.loc[common_dates]

        # 执行 IC 分析
        analyzer = ICAnalyzer()
        ic_series = analyzer.calculate_ic_series(factor_df, returns_df, method=request.method)

        if len(ic_series) == 0:
            raise HTTPException(status_code=400, detail="IC 分析失败: 无有效数据")

        # 获取统计信息
        stats_dict = analyzer.get_ic_stats(ic_series)

        return ICAnalysisResponse(
            factor_id=request.factor_id,
            stats=ICStats(
                ic_mean=stats_dict.get("ic_mean", 0),
                ic_std=stats_dict.get("ic_std", 0),
                ir=stats_dict.get("ir", 0),
                ic_win_rate=stats_dict.get("ic_win_rate", 0),
                ic_positive_count=stats_dict.get("ic_positive_count", 0),
                ic_negative_count=stats_dict.get("ic_negative_count", 0),
                max_ic=stats_dict.get("max_ic", 0),
                min_ic=stats_dict.get("min_ic", 0),
                max_consecutive_wins=stats_dict.get("max_consecutive_wins", 0),
                max_consecutive_losses=stats_dict.get("max_consecutive_losses", 0),
                total_periods=stats_dict.get("total_periods", 0)
            ),
            ic_series=stats_dict.get("ic_series", [])
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"IC 分析失败: {str(e)}")


@router.post("/correlation", response_model=CorrelationResponse)
async def factor_correlation(request: CorrelationRequest):
    """计算因子相关性"""
    try:
        if len(request.factor_ids) < 2:
            raise HTTPException(status_code=400, detail="至少需要两个因子")

        # 获取股票池
        if request.universe:
            ts_codes = request.universe
        else:
            ts_codes = ["000001.SZ", "000002.SZ", "600000.SH", "600519.SH"]

        # 获取股票数据
        stock_data = {}
        for ts_code in ts_codes:
            try:
                data = db.get_daily_data(ts_code)
                if data is not None and len(data) > 50:
                    data = data[(data.index >= request.start_date) & (data.index <= request.end_date)]
                    if len(data) > 20:
                        stock_data[ts_code] = data
            except:
                continue

        # 计算多因子数据
        factor_data = {}

        for factor_id in request.factor_ids:
            params = request.params.get(factor_id, {})
            factor = get_factor(factor_id, **params)

            if not factor:
                continue

            # 计算每只股票的因子值并取平均
            factor_series_list = []
            for ts_code, data in stock_data.items():
                fv = factor.calculate(data)
                if fv is not None and len(fv) > 0:
                    factor_series_list.append(fv)

            if factor_series_list:
                # 合并并计算每日平均
                combined = pd.concat(factor_series_list, axis=1)
                factor_data[factor_id] = combined.mean(axis=1)

        if len(factor_data) < 2:
            raise HTTPException(status_code=400, detail="无法计算足够因子的数据")

        # 构建 DataFrame
        factors_df = pd.DataFrame(factor_data)
        factors_df = factors_df.dropna()

        if len(factors_df) < 10:
            raise HTTPException(status_code=400, detail="有效数据不足")

        # 计算相关性
        corr_analyzer = FactorCorrelation()
        corr_matrix = corr_analyzer.calculate_correlation_matrix(factors_df, method=request.method)

        # 获取高相关性因子对
        high_corr_pairs = corr_analyzer.get_high_correlation_pairs(threshold=0.7)

        # 构建热力图数据
        heatmap_data = corr_analyzer.get_correlation_heatmap_data()

        return CorrelationResponse(
            correlation_matrix=CorrelationMatrix(
                factors=heatmap_data["factors"],
                matrix=heatmap_data["matrix"]
            ),
            high_correlation_pairs=high_corr_pairs
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"相关性分析失败: {str(e)}")


@router.post("/backtest", response_model=FactorBacktestResponse)
async def factor_backtest(request: FactorBacktestRequest):
    """单因子回测"""
    try:
        factor = get_factor(request.factor_id, **request.params)
        if not factor:
            raise HTTPException(status_code=404, detail=f"因子不存在: {request.factor_id}")

        # 获取股票池
        if request.universe:
            ts_codes = request.universe
        else:
            ts_codes = ["000001.SZ", "000002.SZ", "000858.SZ", "002415.SZ",
                       "600000.SH", "600519.SH", "601318.SH", "601888.SH"]

        # 获取股票数据
        stock_data = {}
        for ts_code in ts_codes:
            try:
                data = db.get_daily_data(ts_code)
                if data is not None and len(data) > 50:
                    data = data[(data.index >= request.start_date) & (data.index <= request.end_date)]
                    if len(data) > 20:
                        stock_data[ts_code] = data
            except:
                continue

        if not stock_data:
            raise HTTPException(status_code=400, detail="无法获取有效股票数据")

        # 执行回测
        backtest = SingleFactorBacktest()
        results = backtest.run(
            factor=factor,
            stock_data=stock_data,
            start_date=request.start_date,
            end_date=request.end_date,
            quantiles=request.quantiles
        )

        if "error" in results:
            raise HTTPException(status_code=400, detail=results["error"])

        # 构建响应
        quantiles_stats = {}
        for q_name, q_stats in results.get("quantiles", {}).items():
            quantiles_stats[q_name] = QuantileStats(**q_stats)

        long_short_stats = None
        if "long_short" in results:
            long_short_stats = QuantileStats(**results["long_short"])

        return FactorBacktestResponse(
            factor_id=request.factor_id,
            quantile_count=results.get("quantile_count", request.quantiles),
            total_days=results.get("total_days", 0),
            quantiles=quantiles_stats,
            long_short=long_short_stats,
            equity_curves=results.get("equity_curves", {})
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"回测失败: {str(e)}")


@router.get("/quantile-returns")
async def get_quantile_returns(
    factor_id: str = Query(..., description="因子ID"),
    start_date: str = Query(..., description="开始日期"),
    end_date: str = Query(..., description="结束日期"),
    quantiles: int = Query(5, description="分组数量")
) -> QuantileReturns:
    """获取因子分位数收益"""
    try:
        factor = get_factor(factor_id)
        if not factor:
            raise HTTPException(status_code=404, detail=f"因子不存在: {factor_id}")

        # 默认股票池
        ts_codes = ["000001.SZ", "000002.SZ", "000858.SZ", "002415.SZ",
                   "600000.SH", "600519.SH", "601318.SH", "601888.SH"]

        # 获取股票数据
        stock_data = {}
        for ts_code in ts_codes:
            try:
                data = db.get_daily_data(ts_code)
                if data is not None and len(data) > 50:
                    data = data[(data.index >= start_date) & (data.index <= end_date)]
                    if len(data) > 20:
                        stock_data[ts_code] = data
            except:
                continue

        if not stock_data:
            raise HTTPException(status_code=400, detail="无法获取有效股票数据")

        # 构建因子值和收益数据
        factor_values_dict = {}
        price_data = {}

        for ts_code, data in stock_data.items():
            fv = factor.calculate(data)
            factor_values_dict[ts_code] = fv
            price_data[ts_code] = data['close']

        factor_df = pd.DataFrame(factor_values_dict)
        price_df = pd.DataFrame(price_data)

        # 计算前瞻收益
        returns_df = price_df.pct_change().shift(-1)

        # 对齐日期
        common_dates = factor_df.index.intersection(returns_df.index)
        factor_df = factor_df.loc[common_dates]
        returns_df = returns_df.loc[common_dates]

        # 计算分位数收益
        analyzer = ICAnalyzer()
        quantile_result = analyzer.calculate_quantile_returns(factor_df, returns_df, quantiles)

        return QuantileReturns(**quantile_result)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算分位数收益失败: {str(e)}")
