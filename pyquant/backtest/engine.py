# -*- coding: utf-8 -*-
"""
回测引擎
"""
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict, Callable
import pandas as pd
import numpy as np

from pyquant.strategy.base import BaseStrategy, Signal, SignalType
from .portfolio import Portfolio
from .report import BacktestReport, TradeRecord


@dataclass
class BacktestConfig:
    """回测配置"""
    initial_cash: Decimal = Decimal("1000000")  # 初始资金
    commission_rate: Decimal = Decimal("0.0003")  # 佣金率
    stamp_duty_rate: Decimal = Decimal("0.001")  # 印花税(仅卖出)
    slippage_rate: Decimal = Decimal("0.001")  # 滑点
    min_commission: Decimal = Decimal("5")  # 最低佣金
    position_ratio: Decimal = Decimal("0.95")  # 仓位比例


class BacktestEngine:
    """
    事件驱动回测引擎
    """

    def __init__(
        self,
        strategy: BaseStrategy,
        config: Optional[BacktestConfig] = None,
    ):
        """
        初始化回测引擎

        Args:
            strategy: 策略实例
            config: 回测配置
        """
        self.strategy = strategy
        self.config = config or BacktestConfig()
        self.portfolio = Portfolio(cash=self.config.initial_cash)
        self.trades: List[TradeRecord] = []
        self.daily_values: List[Dict] = []

    def run(
        self,
        data: pd.DataFrame,
        price_col: str = "close",
        date_col: str = "trade_date",
    ) -> BacktestReport:
        """
        运行回测

        Args:
            data: 历史K线数据
            price_col: 价格列名
            date_col: 日期列名

        Returns:
            回测报告
        """
        # 重置状态
        self.portfolio = Portfolio(cash=self.config.initial_cash)
        self.trades = []
        self.daily_values = []

        # 确保数据按日期排序
        if date_col in data.columns:
            data = data.sort_values(date_col).reset_index(drop=True)

        # 设置策略数据
        self.strategy.set_data(data)

        # 生成信号
        signals = self.strategy.generate_signals()

        # 建立信号索引
        signal_map: Dict[date, List[Signal]] = {}
        for signal in signals:
            if signal.date not in signal_map:
                signal_map[signal.date] = []
            signal_map[signal.date].append(signal)

        # 遍历每个交易日
        for idx, row in data.iterrows():
            current_date = row[date_col] if date_col in row else row.name
            if isinstance(current_date, str):
                current_date = datetime.strptime(current_date, "%Y-%m-%d").date()

            # 获取当前价格
            current_price = Decimal(str(row[price_col]))
            ts_code = row.get("ts_code", "UNKNOWN")

            # 处理当天的信号
            if current_date in signal_map:
                for signal in signal_map[current_date]:
                    self._execute_signal(signal, current_price)

            # 更新持仓市值
            self.portfolio.update_market_value(ts_code, current_price)

            # 记录每日净值
            total_value = self.portfolio.total_value
            self.daily_values.append({
                "date": current_date,
                "cash": float(self.portfolio.cash),
                "position_value": float(self.portfolio.position_value),
                "total_value": float(total_value),
                "return_rate": float(
                    (total_value - self.config.initial_cash) / self.config.initial_cash
                ),
            })

        # 生成报告
        return self._generate_report()

    def _execute_signal(self, signal: Signal, price: Decimal) -> None:
        """执行交易信号"""
        if signal.signal_type == SignalType.BUY:
            self._buy(signal.ts_code, price)
        elif signal.signal_type == SignalType.SELL:
            self._sell(signal.ts_code, price)

    def _buy(self, ts_code: str, price: Decimal) -> None:
        """买入"""
        # 计算可买数量
        available_cash = self.portfolio.cash * self.config.position_ratio
        # 考虑滑点
        actual_price = price * (1 + self.config.slippage_rate)
        max_shares = int(available_cash / (actual_price * 100)) * 100  # A股一手100股

        if max_shares < 100:
            return

        # 计算成本
        amount = actual_price * max_shares
        commission = max(amount * self.config.commission_rate, self.config.min_commission)
        total_cost = amount + commission

        if total_cost > self.portfolio.cash:
            return

        # 执行买入
        self.portfolio.buy(ts_code, max_shares, actual_price)

        # 记录交易
        self.trades.append(TradeRecord(
            ts_code=ts_code,
            trade_type="buy",
            shares=max_shares,
            price=actual_price,
            amount=amount,
            commission=commission,
            timestamp=signal.date if (signal := getattr(self, "_current_signal", None)) else None,
        ))

    def _sell(self, ts_code: str, price: Decimal) -> None:
        """卖出"""
        position = self.portfolio.get_position(ts_code)
        if position is None or position.shares <= 0:
            return

        shares = position.shares
        # 考虑滑点
        actual_price = price * (1 - self.config.slippage_rate)

        # 计算收入
        amount = actual_price * shares
        commission = max(amount * self.config.commission_rate, self.config.min_commission)
        stamp_duty = amount * self.config.stamp_duty_rate
        total_income = amount - commission - stamp_duty

        # 执行卖出
        self.portfolio.sell(ts_code, shares, actual_price)

        # 记录交易
        self.trades.append(TradeRecord(
            ts_code=ts_code,
            trade_type="sell",
            shares=shares,
            price=actual_price,
            amount=amount,
            commission=commission + stamp_duty,
        ))

    def _generate_report(self) -> BacktestReport:
        """生成回测报告"""
        values_df = pd.DataFrame(self.daily_values)

        if values_df.empty:
            return BacktestReport(
                total_return=Decimal("0"),
                annual_return=Decimal("0"),
                max_drawdown=Decimal("0"),
                sharpe_ratio=Decimal("0"),
                win_rate=Decimal("0"),
                total_trades=0,
                trades=self.trades,
                daily_values=values_df,
            )

        # 计算各项指标
        total_return = values_df["return_rate"].iloc[-1]

        # 最大回撤
        cummax = values_df["total_value"].cummax()
        drawdown = (cummax - values_df["total_value"]) / cummax
        max_drawdown = drawdown.max()

        # 年化收益
        days = len(values_df)
        annual_return = (1 + total_return) ** (252 / days) - 1 if days > 0 else 0

        # 夏普比率
        returns = values_df["total_value"].pct_change().dropna()
        sharpe = 0.0
        if returns.std() != 0:
            sharpe = (returns.mean() * 252) / (returns.std() * np.sqrt(252))

        # 胜率
        winning_trades = [t for t in self.trades if t.trade_type == "sell"]
        win_count = sum(1 for t in winning_trades if t.profit and t.profit > 0)
        win_rate = win_count / len(winning_trades) if winning_trades else 0

        return BacktestReport(
            total_return=Decimal(str(total_return)),
            annual_return=Decimal(str(annual_return)),
            max_drawdown=Decimal(str(max_drawdown)),
            sharpe_ratio=Decimal(str(sharpe)),
            win_rate=Decimal(str(win_rate)),
            total_trades=len(self.trades),
            trades=self.trades,
            daily_values=values_df,
        )