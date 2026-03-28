# -*- coding: utf-8 -*-
"""
组合管理模块
"""
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Optional, Dict


@dataclass
class Position:
    """持仓"""
    ts_code: str
    shares: int = 0
    cost_price: Decimal = Decimal("0")
    current_price: Decimal = Decimal("0")

    @property
    def market_value(self) -> Decimal:
        """市值"""
        return self.current_price * self.shares

    @property
    def profit_loss(self) -> Decimal:
        """浮动盈亏"""
        return (self.current_price - self.cost_price) * self.shares

    @property
    def profit_loss_ratio(self) -> Decimal:
        """浮动盈亏比例"""
        if self.cost_price == 0:
            return Decimal("0")
        return (self.current_price - self.cost_price) / self.cost_price


@dataclass
class Portfolio:
    """投资组合"""
    cash: Decimal = Decimal("0")
    positions: Dict[str, Position] = field(default_factory=dict)

    @property
    def position_value(self) -> Decimal:
        """持仓总市值"""
        return sum(p.market_value for p in self.positions.values())

    @property
    def total_value(self) -> Decimal:
        """总资产"""
        return self.cash + self.position_value

    @property
    def position_ratio(self) -> Decimal:
        """仓位比例"""
        if self.total_value == 0:
            return Decimal("0")
        return self.position_value / self.total_value

    def get_position(self, ts_code: str) -> Optional[Position]:
        """获取持仓"""
        return self.positions.get(ts_code)

    def buy(self, ts_code: str, shares: int, price: Decimal) -> None:
        """
        买入

        Args:
            ts_code: 股票代码
            shares: 股数
            price: 价格
        """
        cost = price * shares
        if cost > self.cash:
            raise ValueError(f"资金不足: 需要 {cost}, 可用 {self.cash}")

        self.cash -= cost

        if ts_code in self.positions:
            # 加仓
            pos = self.positions[ts_code]
            total_cost = pos.cost_price * pos.shares + cost
            total_shares = pos.shares + shares
            pos.cost_price = total_cost / total_shares
            pos.shares = total_shares
            pos.current_price = price
        else:
            # 新开仓
            self.positions[ts_code] = Position(
                ts_code=ts_code,
                shares=shares,
                cost_price=price,
                current_price=price,
            )

    def sell(self, ts_code: str, shares: int, price: Decimal) -> None:
        """
        卖出

        Args:
            ts_code: 股票代码
            shares: 股数
            price: 价格
        """
        if ts_code not in self.positions:
            raise ValueError(f"无持仓: {ts_code}")

        pos = self.positions[ts_code]
        if pos.shares < shares:
            raise ValueError(f"持仓不足: 需要 {shares}, 持有 {pos.shares}")

        income = price * shares
        self.cash += income

        pos.shares -= shares
        if pos.shares == 0:
            del self.positions[ts_code]
        else:
            pos.current_price = price

    def update_market_value(self, ts_code: str, price: Decimal) -> None:
        """
        更新持仓市值

        Args:
            ts_code: 股票代码
            price: 当前价格
        """
        if ts_code in self.positions:
            self.positions[ts_code].current_price = price

    def summary(self) -> Dict:
        """
        组合摘要

        Returns:
            组合信息字典
        """
        return {
            "cash": float(self.cash),
            "position_value": float(self.position_value),
            "total_value": float(self.total_value),
            "position_ratio": float(self.position_ratio),
            "positions": [
                {
                    "ts_code": p.ts_code,
                    "shares": p.shares,
                    "cost_price": float(p.cost_price),
                    "current_price": float(p.current_price),
                    "market_value": float(p.market_value),
                    "profit_loss": float(p.profit_loss),
                    "profit_loss_ratio": float(p.profit_loss_ratio),
                }
                for p in self.positions.values()
            ],
        }


# ============= 多策略组合回测 =============

from dataclasses import dataclass as original_dataclass
from datetime import date, datetime
from typing import List, Optional, TYPE_CHECKING
import pandas as pd
import numpy as np

from pyquant.strategy.base import BaseStrategy, Signal, SignalType
from pyquant.backtest.report import BacktestReport, TradeRecord

if TYPE_CHECKING:
    from pyquant.backtest.engine import BacktestConfig, BacktestEngine


@original_dataclass
class StrategyWeight:
    """策略权重配置"""
    strategy: BaseStrategy
    weight: Decimal  # 权重 (0-1 之间)
    name: str = ""

    def __post_init__(self):
        if not self.name:
            self.name = self.strategy.name
        if self.weight < 0 or self.weight > 1:
            raise ValueError(f"权重必须在 0-1 之间：{self.weight}")


@original_dataclass
class PortfolioBacktestConfig:
    """组合回测配置"""
    initial_cash: Decimal = Decimal("1000000")
    commission_rate: Decimal = Decimal("0.0003")
    stamp_duty_rate: Decimal = Decimal("0.001")
    slippage_rate: Decimal = Decimal("0.001")
    min_commission: Decimal = Decimal("5")


class PortfolioBacktester:
    """
    多策略组合回测器

    特点:
    - 支持多个策略并行运行
    - 按权重分配资金到各策略
    - 生成组合维度的回测报告
    """

    def __init__(
        self,
        strategies: List[StrategyWeight],
        config: Optional[PortfolioBacktestConfig] = None,
    ):
        """
        初始化组合回测器

        Args:
            strategies: 策略权重列表
            config: 回测配置
        """
        # 验证权重和为 1
        total_weight = sum(s.weight for s in strategies)
        if abs(total_weight - Decimal("1")) > Decimal("0.01"):
            raise ValueError(f"所有策略权重之和必须为 1，当前为{total_weight}")

        self.strategies = strategies
        self.config = config or PortfolioBacktestConfig()
        self.strategy_results: Dict[str, BacktestReport] = {}
        self.combined_trades: List[TradeRecord] = []
        self.daily_values: List[Dict] = []

    def run(
        self,
        data: pd.DataFrame,
        price_col: str = "close",
        date_col: str = "trade_date",
    ) -> BacktestReport:
        """
        运行组合回测

        Args:
            data: 历史 K 线数据
            price_col: 价格列名
            date_col: 日期列名

        Returns:
            组合回测报告
        """
        # 延迟导入避免循环依赖
        from pyquant.backtest.engine import BacktestConfig, BacktestEngine

        # 重置状态
        self.strategy_results = {}
        self.combined_trades = []
        self.daily_values = []

        # 为每个策略运行独立的回测
        for strategy_weight in self.strategies:
            # 创建回测配置
            backtest_config = BacktestConfig(
                initial_cash=self.config.initial_cash * strategy_weight.weight,
                commission_rate=self.config.commission_rate,
                stamp_duty_rate=self.config.stamp_duty_rate,
                slippage_rate=self.config.slippage_rate,
                min_commission=self.config.min_commission,
            )

            # 运行回测
            engine = BacktestEngine(
                strategy=strategy_weight.strategy,
                config=backtest_config,
            )

            report = engine.run(data, price_col, date_col)
            self.strategy_results[strategy_weight.name] = report
            self.combined_trades.extend(report.trades)

        # 合并每日净值
        self._merge_daily_values(date_col)

        # 生成组合报告
        return self._generate_portfolio_report()

    def _merge_daily_values(self, date_col: str) -> None:
        """合并各策略的每日净值"""
        if not self.strategy_results:
            return

        # 收集所有日期
        all_dates = set()
        for report in self.strategy_results.values():
            if not report.daily_values.empty:
                all_dates.update(report.daily_values["date"].astype(str))

        # 按日期合并
        for date_str in sorted(all_dates):
            date_val = datetime.strptime(date_str, "%Y-%m-%d").date()
            total_cash = Decimal("0")
            total_position_value = Decimal("0")

            for report in self.strategy_results.values():
                daily_row = report.daily_values[
                    report.daily_values["date"].astype(str) == date_str
                ]
                if not daily_row.empty:
                    total_cash += Decimal(str(daily_row["cash"].iloc[0]))
                    total_position_value += Decimal(str(daily_row["position_value"].iloc[0]))

            total_value = total_cash + total_position_value
            return_rate = (
                (total_value - self.config.initial_cash) / self.config.initial_cash
            )

            self.daily_values.append({
                "date": date_val,
                "cash": float(total_cash),
                "position_value": float(total_position_value),
                "total_value": float(total_value),
                "return_rate": float(return_rate),
            })

    def _generate_portfolio_report(self) -> BacktestReport:
        """生成组合回测报告"""
        values_df = pd.DataFrame(self.daily_values)

        if values_df.empty:
            return BacktestReport(
                total_return=Decimal("0"),
                annual_return=Decimal("0"),
                max_drawdown=Decimal("0"),
                sharpe_ratio=Decimal("0"),
                win_rate=Decimal("0"),
                total_trades=0,
                trades=self.combined_trades,
                daily_values=values_df,
            )

        # 计算组合指标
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
        winning_trades = [t for t in self.combined_trades if t.trade_type == "sell"]
        win_count = sum(1 for t in winning_trades if t.profit and t.profit > 0)
        win_rate = win_count / len(winning_trades) if winning_trades else 0

        return BacktestReport(
            total_return=Decimal(str(total_return)),
            annual_return=Decimal(str(annual_return)),
            max_drawdown=Decimal(str(max_drawdown)),
            sharpe_ratio=Decimal(str(sharpe)),
            win_rate=Decimal(str(win_rate)),
            total_trades=len(self.combined_trades),
            trades=self.combined_trades,
            daily_values=values_df,
        )

    def get_strategy_comparison(self) -> pd.DataFrame:
        """获取策略对比表"""
        comparison_data = []

        for name, report in self.strategy_results.items():
            comparison_data.append({
                "strategy": name,
                "total_return": float(report.total_return),
                "annual_return": float(report.annual_return),
                "max_drawdown": float(report.max_drawdown),
                "sharpe_ratio": float(report.sharpe_ratio),
                "win_rate": float(report.win_rate),
                "total_trades": report.total_trades,
            })

        return pd.DataFrame(comparison_data)