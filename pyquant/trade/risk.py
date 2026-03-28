# -*- coding: utf-8 -*-
"""
风控模块
"""
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional, List, Dict

from pyquant.strategy.base import Signal, SignalType


@dataclass
class RiskConfig:
    """风控配置"""
    max_position_ratio: Decimal = Decimal("0.95")  # 最大仓位比例
    max_single_position_ratio: Decimal = Decimal("0.2")  # 单只股票最大仓位
    max_daily_loss_ratio: Decimal = Decimal("0.05")  # 单日最大亏损比例
    max_total_loss_ratio: Decimal = Decimal("0.1")  # 总最大亏损比例
    stop_loss_ratio: Decimal = Decimal("0.08")  # 止损比例
    take_profit_ratio: Decimal = Decimal("0.2")  # 止盈比例
    max_trades_per_day: int = 10  # 每日最大交易次数
    blacklist: List[str] = None  # 黑名单股票

    def __post_init__(self):
        if self.blacklist is None:
            self.blacklist = []


class RiskManager:
    """
    风险管理器

    负责交易前的风险检查和交易后的风险监控
    """

    def __init__(self, config: Optional[RiskConfig] = None):
        """
        初始化风控管理器

        Args:
            config: 风控配置
        """
        self.config = config or RiskConfig()
        self._daily_trades = 0
        self._daily_pnl = Decimal("0")
        self._initial_asset: Optional[Decimal] = None
        self._peak_asset: Optional[Decimal] = None

    def set_initial_asset(self, asset: Decimal) -> None:
        """设置初始资产"""
        self._initial_asset = asset
        self._peak_asset = asset

    def update_peak_asset(self, current_asset: Decimal) -> None:
        """更新峰值资产"""
        if self._peak_asset is None or current_asset > self._peak_asset:
            self._peak_asset = current_asset

    def reset_daily(self) -> None:
        """重置每日统计"""
        self._daily_trades = 0
        self._daily_pnl = Decimal("0")

    def check_signal(
        self,
        signal: Signal,
        portfolio_value: Decimal,
        positions: Dict[str, Dict],
        available_cash: Decimal,
    ) -> tuple[bool, str]:
        """
        检查交易信号

        Args:
            signal: 交易信号
            portfolio_value: 组合总价值
            positions: 持仓字典
            available_cash: 可用现金

        Returns:
            (是否通过, 原因)
        """
        # 黑名单检查
        if signal.ts_code in self.config.blacklist:
            return False, f"股票 {signal.ts_code} 在黑名单中"

        # 日交易次数检查
        if self._daily_trades >= self.config.max_trades_per_day:
            return False, "超过每日最大交易次数"

        if signal.signal_type == SignalType.BUY:
            # 单只股票仓位检查
            position_value = signal.price * signal.quantity if signal.price and signal.quantity else Decimal("0")
            single_ratio = position_value / portfolio_value if portfolio_value > 0 else Decimal("0")

            if single_ratio > self.config.max_single_position_ratio:
                return False, f"单只股票仓位 {single_ratio:.2%} 超过限制 {self.config.max_single_position_ratio:.2%}"

            # 总仓位检查
            total_position_value = sum(
                p.get("market_value", Decimal("0")) for p in positions.values()
            )
            new_total_ratio = (total_position_value + position_value) / portfolio_value

            if new_total_ratio > self.config.max_position_ratio:
                return False, f"总仓位 {new_total_ratio:.2%} 超过限制 {self.config.max_position_ratio:.2%}"

            # 资金检查
            if signal.price and signal.quantity:
                required = signal.price * signal.quantity
                if required > available_cash:
                    return False, f"资金不足: 需要 {required}, 可用 {available_cash}"

        elif signal.signal_type == SignalType.SELL:
            # 持仓检查
            if signal.ts_code not in positions:
                return False, f"无持仓: {signal.ts_code}"

            position = positions[signal.ts_code]
            if signal.quantity and signal.quantity > position.get("shares", 0):
                return False, f"持仓不足: 需要 {signal.quantity}, 持有 {position.get('shares', 0)}"

        return True, "通过"

    def check_stop_loss(
        self,
        ts_code: str,
        cost_price: Decimal,
        current_price: Decimal,
    ) -> bool:
        """
        检查是否触发止损

        Args:
            ts_code: 股票代码
            cost_price: 成本价
            current_price: 当前价

        Returns:
            是否需要止损
        """
        if cost_price == 0:
            return False

        loss_ratio = (cost_price - current_price) / cost_price
        return loss_ratio >= self.config.stop_loss_ratio

    def check_take_profit(
        self,
        ts_code: str,
        cost_price: Decimal,
        current_price: Decimal,
    ) -> bool:
        """
        检查是否触发止盈

        Args:
            ts_code: 股票代码
            cost_price: 成本价
            current_price: 当前价

        Returns:
            是否需要止盈
        """
        if cost_price == 0:
            return False

        profit_ratio = (current_price - cost_price) / cost_price
        return profit_ratio >= self.config.take_profit_ratio

    def check_drawdown(self, current_asset: Decimal) -> tuple[bool, Decimal]:
        """
        检查回撤

        Args:
            current_asset: 当前资产

        Returns:
            (是否触发风控, 回撤比例)
        """
        if self._peak_asset is None or self._peak_asset == 0:
            return False, Decimal("0")

        drawdown = (self._peak_asset - current_asset) / self._peak_asset

        if drawdown >= self.config.max_total_loss_ratio:
            return True, drawdown

        return False, drawdown

    def get_position_limit(self, ts_code: str, portfolio_value: Decimal) -> Decimal:
        """
        获取股票的最大可买金额

        Args:
            ts_code: 股票代码
            portfolio_value: 组合总价值

        Returns:
            最大可买金额
        """
        # 受单只股票仓位限制
        max_by_single = portfolio_value * self.config.max_single_position_ratio

        # 受总仓位限制
        max_by_total = portfolio_value * self.config.max_position_ratio

        return min(max_by_single, max_by_total)

    def record_trade(self) -> None:
        """记录一次交易"""
        self._daily_trades += 1

    def record_pnl(self, pnl: Decimal) -> None:
        """记录盈亏"""
        self._daily_pnl += pnl

    def get_risk_report(self, current_asset: Decimal) -> Dict:
        """
        获取风险报告

        Args:
            current_asset: 当前资产

        Returns:
            风险报告字典
        """
        _, drawdown = self.check_drawdown(current_asset)

        return {
            "daily_trades": self._daily_trades,
            "daily_pnl": float(self._daily_pnl),
            "max_trades_limit": self.config.max_trades_per_day,
            "current_drawdown": f"{float(drawdown) * 100:.2f}%",
            "max_drawdown_limit": f"{float(self.config.max_total_loss_ratio) * 100:.2f}%",
            "risk_alert": drawdown >= self.config.max_total_loss_ratio,
        }