#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双均线策略测试 - 使用模拟数据
"""
import sys
from datetime import date, timedelta
from decimal import Decimal

import pandas as pd
import numpy as np

# 添加项目路径
sys.path.insert(0, "/Users/wuxiao/workspace/quant-system")

from pyquant.strategy.dual_moving_average import (
    DualMovingAverageStrategy,
    FastMAStrategy,
    MediumMAStrategy,
    SlowMAStrategy,
    GoldenCrossStrategy,
)
from pyquant.backtest.engine import BacktestEngine, BacktestConfig
from pyquant.backtest.report import BacktestReport


def generate_mock_data(
    start_date: date = date(2023, 1, 1),
    end_date: date = date(2025, 12, 31),
    ts_code: str = "000001.SZ",
    initial_price: float = 20.0,
    volatility: float = 0.02,
    trend: float = 0.0003,
) -> pd.DataFrame:
    """
    生成模拟股票数据

    Args:
        start_date: 开始日期
        end_date: 结束日期
        ts_code: 股票代码
        initial_price: 初始价格
        volatility: 日波动率
        trend: 日均趋势

    Returns:
        模拟 K 线数据
    """
    # 生成日期序列（简化：假设每天都有交易）
    dates = pd.date_range(start=start_date, end=end_date, freq="B")  # 工作日

    data = []
    price = initial_price

    for i, trade_date in enumerate(dates):
        # 随机游走 + 趋势
        daily_return = np.random.normal(trend, volatility)
        price = price * (1 + daily_return)

        # 生成 OHLC
        open_price = price * (1 + np.random.uniform(-0.01, 0.01))
        high_price = max(open_price, price) * (1 + np.random.uniform(0, 0.02))
        low_price = min(open_price, price) * (1 - np.random.uniform(0, 0.02))
        close_price = price

        # 成交量（随机）
        volume = np.random.randint(1000000, 10000000)
        amount = volume * close_price

        data.append({
            "ts_code": ts_code,
            "trade_date": trade_date.strftime("%Y-%m-%d"),
            "open": round(open_price, 2),
            "high": round(high_price, 2),
            "low": round(low_price, 2),
            "close": round(close_price, 2),
            "volume": volume,
            "amount": amount,
        })

    return pd.DataFrame(data)


def print_report(report: BacktestReport, strategy_name: str):
    """打印回测报告"""
    print("\n" + "=" * 60)
    print(f"策略：{strategy_name}")
    print("=" * 60)

    print(f"\n【收益指标】")
    print(f"  总收益率：    {report.total_return:.2%}")
    print(f"  年化收益率：  {report.annual_return:.2%}")
    print(f"  最大回撤：    {report.max_drawdown:.2%}")
    print(f"  夏普比率：    {report.sharpe_ratio:.3f}")
    print(f"  胜率：        {report.win_rate:.2%}")

    print(f"\n【交易统计】")
    print(f"  总交易次数：  {report.total_trades}")
    buy_count = sum(1 for t in report.trades if t.trade_type == "buy")
    sell_count = sum(1 for t in report.trades if t.trade_type == "sell")
    print(f"  买入次数：    {buy_count}")
    print(f"  卖出次数：    {sell_count}")

    # 计算盈亏分布
    winning_trades = [t for t in report.trades if t.trade_type == "sell" and t.profit and t.profit > 0]
    losing_trades = [t for t in report.trades if t.trade_type == "sell" and t.profit and t.profit < 0]
    print(f"  盈利交易：    {len(winning_trades)}")
    print(f"  亏损交易：    {len(losing_trades)}")

    if not report.daily_values.empty:
        print(f"\n【最新持仓】")
        print(f"  现金：        {report.daily_values['cash'].iloc[-1]:,.2f}")
        print(f"  持仓市值：    {report.daily_values['position_value'].iloc[-1]:,.2f}")
        print(f"  总资产：      {report.daily_values['total_value'].iloc[-1]:,.2f}")

    # 打印前 10 笔交易
    print(f"\n【前 10 笔交易】")
    for i, trade in enumerate(report.trades[:10], 1):
        profit_str = f"+{trade.profit:.2f}" if trade.profit and trade.profit > 0 else f"{trade.profit:.2f}" if trade.profit else "-"
        print(f"  {i}. {trade.ts_code} | {trade.trade_type.upper():4} | "
              f"{trade.shares:5}股 | ¥{trade.price:.2f} | 盈亏：{profit_str}")

    print("=" * 60)


def run_backtest(
    strategy=None,
    initial_cash: Decimal = Decimal("1000000"),
    data: pd.DataFrame = None,
):
    """运行回测"""
    if data is None or data.empty:
        print("数据为空，回测终止")
        return

    if strategy is None:
        strategy = DualMovingAverageStrategy(short_window=20, long_window=60)

    print(f"\n策略参数：{strategy.get_parameters()}")

    config = BacktestConfig(
        initial_cash=initial_cash,
        commission_rate=Decimal("0.0003"),
        stamp_duty_rate=Decimal("0.001"),
        slippage_rate=Decimal("0.001"),
        position_ratio=Decimal("0.95"),
    )

    engine = BacktestEngine(strategy=strategy, config=config)
    report = engine.run(data, price_col="close", date_col="trade_date")

    print_report(report, strategy.name)

    return report


def compare_strategies(data: pd.DataFrame):
    """对比不同参数策略"""
    print("\n" + "=" * 60)
    print("策略参数对比测试")
    print("=" * 60)

    params_list = [
        (5, 20, "快速策略"),
        (10, 60, "中速策略"),
        (20, 60, "经典金叉"),
        (20, 120, "慢速策略"),
    ]

    results = []

    for short_win, long_win, name in params_list:
        print(f"\n测试 {name} ({short_win}/{long_win})...")

        strategy = DualMovingAverageStrategy(
            short_window=short_win,
            long_window=long_win,
            name=name,
        )

        config = BacktestConfig(initial_cash=Decimal("1000000"))
        engine = BacktestEngine(strategy=strategy, config=config)
        report = engine.run(data, price_col="close", date_col="trade_date")

        results.append({
            "策略": name,
            "参数": f"{short_win}/{long_win}",
            "总收益率": f"{report.total_return:.2%}",
            "年化收益": f"{report.annual_return:.2%}",
            "最大回撤": f"{report.max_drawdown:.2%}",
            "夏普比率": f"{report.sharpe_ratio:.3f}",
            "胜率": f"{report.win_rate:.2%}",
            "交易次数": report.total_trades,
        })

        print_report(report, name)

    # 打印对比表
    print("\n" + "=" * 80)
    print("策略对比结果")
    print("=" * 80)

    df_results = pd.DataFrame(results)
    print(df_results.to_string(index=False))

    return df_results


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("双均线策略回测（模拟数据）")
    print("=" * 60)

    # 生成模拟数据
    print("\n生成模拟股票数据...")
    np.random.seed(42)  # 固定随机种子，保证结果可复现
    mock_data = generate_mock_data(
        start_date=date(2023, 1, 1),
        end_date=date(2025, 12, 31),
        ts_code="000001.SZ",
        initial_price=20.0,
        volatility=0.02,
        trend=0.0003,
    )
    print(f"生成 {len(mock_data)} 条数据")
    print(f"价格范围：{mock_data['close'].min():.2f} - {mock_data['close'].max():.2f}")

    # 运行单个策略回测
    print("\n\n>>> 运行经典金叉策略 (20/60)")
    run_backtest(
        strategy=GoldenCrossStrategy(),
        data=mock_data,
    )

    # 对比不同策略
    compare_strategies(mock_data)
