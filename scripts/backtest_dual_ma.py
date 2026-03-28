#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双均线策略回测脚本

使用方法:
    python scripts/backtest_dual_ma.py

可配置参数:
    - 股票代码
    - 回测时间范围
    - 均线周期参数
    - 初始资金
"""
import sys
from datetime import date, timedelta
from decimal import Decimal

import pandas as pd

# 添加项目路径
sys.path.insert(0, "/Users/wuxiao/workspace/quant-system")

from pyquant.data.tushare_client import TushareClient
from pyquant.strategy.dual_moving_average import DualMovingAverageStrategy, GoldenCrossStrategy
from pyquant.backtest.engine import BacktestEngine, BacktestConfig
from pyquant.backtest.report import BacktestReport


def load_data_from_tushare(
    ts_code: str,
    start_date: date,
    end_date: date,
) -> pd.DataFrame:
    """从 Tushare 获取数据"""
    client = TushareClient()

    print(f"获取股票数据：{ts_code}")
    print(f"时间范围：{start_date} ~ {end_date}")

    # 获取日 K 线
    df = client.get_daily_kline(
        ts_code=ts_code,
        start_date=start_date,
        end_date=end_date,
    )

    if df.empty:
        print("未获取到数据")
        return df

    # 获取复权因子并计算复权价格
    adj_df = client.get_adj_factor(
        ts_code=ts_code,
        start_date=start_date,
        end_date=end_date,
    )

    if not adj_df.empty:
        df = df.merge(adj_df[["ts_code", "trade_date", "adj_factor"]],
                      on=["ts_code", "trade_date"], how="left")
        df["adj_factor"] = df["adj_factor"].fillna(1.0)
        # 使用后复权
        df["close_adj"] = df["close"] * df["adj_factor"]
    else:
        df["adj_factor"] = 1.0
        df["close_adj"] = df["close"]

    # 排序
    df = df.sort_values("trade_date").reset_index(drop=True)

    print(f"获取到 {len(df)} 条数据")
    return df


def load_data_from_db(
    ts_code: str,
    start_date: date,
    end_date: date,
) -> pd.DataFrame:
    """从本地数据库获取数据"""
    # 简化版本：直接使用 Tushare 获取数据
    # 如需使用本地数据库，需要实现相应的数据库连接
    print("本地数据库功能暂不支持，使用 Tushare 获取数据")
    return load_data_from_tushare(ts_code, start_date, end_date)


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
    print(f"  买入次数：    {sum(1 for t in report.trades if t.trade_type == 'buy')}")
    print(f"  卖出次数：    {sum(1 for t in report.trades if t.trade_type == 'sell')}")

    # 计算盈亏分布
    winning_trades = [t for t in report.trades if t.trade_type == "sell" and t.profit and t.profit > 0]
    losing_trades = [t for t in report.trades if t.trade_type == "sell" and t.profit and t.profit < 0]
    print(f"  盈利交易：    {len(winning_trades)}")
    print(f"  亏损交易：    {len(losing_trades)}")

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
    ts_code: str = "000001.SZ",
    start_date: date = date(2023, 1, 1),
    end_date: date = date(2025, 12, 31),
    short_window: int = 20,
    long_window: int = 60,
    initial_cash: Decimal = Decimal("1000000"),
    use_tushare: bool = False,
):
    """
    运行回测

    Args:
        ts_code: 股票代码
        start_date: 开始日期
        end_date: 结束日期
        short_window: 短周期
        long_window: 长周期
        initial_cash: 初始资金
        use_tushare: 是否从 Tushare 获取数据
    """
    print("\n" + "=" * 60)
    print("双均线策略回测")
    print("=" * 60)

    # 1. 获取数据
    if use_tushare:
        data = load_data_from_tushare(ts_code, start_date, end_date)
    else:
        data = load_data_from_db(ts_code, start_date, end_date)

    if data.empty:
        print("数据为空，回测终止")
        return

    # 使用复权价格
    if "close_adj" in data.columns:
        data["close"] = data["close_adj"]

    # 2. 创建策略
    strategy = DualMovingAverageStrategy(
        short_window=short_window,
        long_window=long_window,
        name=f"DualMA-{short_window}/{long_window}",
    )
    print(f"\n策略参数：{strategy.get_parameters()}")

    # 3. 创建回测配置
    config = BacktestConfig(
        initial_cash=initial_cash,
        commission_rate=Decimal("0.0003"),  # 万分之三佣金
        stamp_duty_rate=Decimal("0.001"),   # 千分之一印花税
        slippage_rate=Decimal("0.001"),     # 千分之一滑点
        position_ratio=Decimal("0.95"),     # 95% 仓位
    )

    # 4. 运行回测
    engine = BacktestEngine(strategy=strategy, config=config)
    report = engine.run(data, price_col="close", date_col="trade_date")

    # 5. 打印报告
    print_report(report, strategy.name)

    # 6. 保存详细报告
    output_file = f"/Users/wuxiao/workspace/quant-system/backtest_report_{ts_code.replace('.', '_')}_{short_window}_{long_window}.csv"
    report.daily_values.to_csv(output_file, index=False)
    print(f"\n详细报告已保存到：{output_file}")

    return report


def compare_strategies(
    ts_code: str = "000001.SZ",
    start_date: date = date(2023, 1, 1),
    end_date: date = date(2025, 12, 31),
):
    """对比不同参数策略"""
    print("\n" + "=" * 60)
    print("策略参数对比测试")
    print("=" * 60)

    # 获取数据
    data = load_data_from_db(ts_code, start_date, end_date)
    if data.empty:
        print("数据为空")
        return

    if "close_adj" in data.columns:
        data["close"] = data["close_adj"]

    # 不同参数组合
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

    # 打印对比表
    print("\n" + "=" * 80)
    print("策略对比结果")
    print("=" * 80)

    df_results = pd.DataFrame(results)
    print(df_results.to_string(index=False))

    return df_results


if __name__ == "__main__":
    # 配置回测参数
    STOCK_CODE = "000001.SZ"  # 平安银行
    START_DATE = date(2023, 1, 1)
    END_DATE = date(2025, 12, 31)

    print(f"\n选择股票：{STOCK_CODE}")
    print("1. 运行单个策略回测")
    print("2. 对比不同参数策略")

    # 运行单个回测
    run_backtest(
        ts_code=STOCK_CODE,
        start_date=START_DATE,
        end_date=END_DATE,
        short_window=20,
        long_window=60,
        initial_cash=Decimal("1000000"),
    )

    # 对比不同策略
    compare_strategies(
        ts_code=STOCK_CODE,
        start_date=START_DATE,
        end_date=END_DATE,
    )
