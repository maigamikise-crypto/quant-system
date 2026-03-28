# -*- coding: utf-8 -*-
"""
双均线趋势跟踪策略 (Dual Moving Average Crossover)

经典的金叉/死叉策略:
- 金叉 (买入信号): 短期均线上穿长期均线
- 死叉 (卖出信号): 短期均线下穿长期均线

参数说明:
- 短周期 (short_window): 通常 5/10/20 日
- 长周期 (long_window): 通常 20/60/120 日
- 止损比例 (stop_loss_pct): 亏损超过此比例时止损
- 止盈比例 (take_profit_pct): 盈利超过此比例时止盈
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional, List, Dict, Any

import pandas as pd

from pyquant.strategy.base import BaseStrategy, Signal, SignalType
from pyquant.strategy.indicators import moving_average


@dataclass
class DualMovingAverageConfig:
    """双均线策略配置"""
    short_window: int = 20
    long_window: int = 60
    stop_loss_pct: float = 0.05  # 止损比例 5%
    take_profit_pct: float = 0.10  # 止盈比例 10%

    def validate(self) -> tuple[bool, str]:
        """验证配置参数"""
        if self.short_window >= self.long_window:
            return False, "短周期必须小于长周期"
        if self.short_window < 1:
            return False, "短周期不能小于1"
        if self.long_window < 2:
            return False, "长周期不能小于2"
        if self.stop_loss_pct < 0 or self.stop_loss_pct > 1:
            return False, "止损比例必须在0-1之间"
        if self.take_profit_pct < 0 or self.take_profit_pct > 1:
            return False, "止盈比例必须在0-1之间"
        return True, ""


class DualMovingAverageStrategy(BaseStrategy):
    """
    双均线交叉策略

    策略逻辑:
    1. 当短周期均线上穿长周期均线时 -> 产生买入信号 (金叉)
    2. 当短周期均线下穿长周期均线时 -> 产生卖出信号 (死叉)
    3. 可选止损止盈: 持仓时检查止损止盈条件

    优点:
    - 简单清晰，易于理解
    - 能捕捉主要趋势行情
    - 参数可调，适应不同品种

    缺点:
    - 震荡市会产生较多假信号
    - 有一定滞后性
    """

    # 策略元数据
    display_name = "双均线策略"
    description = "金叉买入 (短周期上穿长周期), 死叉卖出"
    category = "trend"

    def __init__(
        self,
        short_window: int = 20,
        long_window: int = 60,
        stop_loss_pct: float = 0.05,
        take_profit_pct: float = 0.10,
        name: str = "DualMA",
    ):
        """
        初始化策略

        Args:
            short_window: 短周期均线周期
            long_window: 长周期均线周期
            stop_loss_pct: 止损比例 (如 0.05 表示 5%)
            take_profit_pct: 止盈比例 (如 0.10 表示 10%)
            name: 策略名称
        """
        super().__init__(name=name)
        self.config = DualMovingAverageConfig(
            short_window=short_window,
            long_window=long_window,
            stop_loss_pct=stop_loss_pct,
            take_profit_pct=take_profit_pct,
        )
        self.short_window = short_window
        self.long_window = long_window

        # 用于追踪当前持仓状态
        self._position_map = {}  # ts_code -> 是否持仓

    def generate_signals(self, data: Optional[pd.DataFrame] = None) -> List[Signal]:
        """
        生成交易信号

        Args:
            data: K 线数据，需包含 ts_code, trade_date, close 列

        Returns:
            交易信号列表
        """
        if data is None:
            data = self._data

        if data is None or data.empty:
            return []

        signals = []

        # 支持单只股票和多只股票
        if "ts_code" in data.columns and data["ts_code"].nunique() > 1:
            # 多只股票，分组处理
            for ts_code, group in data.groupby("ts_code"):
                group_signals = self._generate_signals_for_stock(ts_code, group)
                signals.extend(group_signals)
        else:
            # 单只股票
            ts_code = data["ts_code"].iloc[0] if "ts_code" in data.columns else "UNKNOWN"
            signals = self._generate_signals_for_stock(ts_code, data)

        return signals

    def _generate_signals_for_stock(
        self,
        ts_code: str,
        data: pd.DataFrame
    ) -> List[Signal]:
        """为单只股票生成信号"""
        signals = []

        # 计算均线
        data = data.copy().sort_values("trade_date")
        data["ma_short"] = moving_average(data["close"], self.short_window)
        data["ma_long"] = moving_average(data["close"], self.long_window)

        # 初始化持仓状态
        in_position = False

        # 遍历数据生成信号 (从长周期之后开始，确保均线有值)
        for i in range(self.long_window, len(data)):
            row = data.iloc[i]
            prev_row = data.iloc[i - 1]

            trade_date = row["trade_date"]
            if isinstance(trade_date, str):
                from datetime import datetime
                trade_date = datetime.strptime(trade_date, "%Y-%m-%d").date()
            elif hasattr(trade_date, "date"):
                trade_date = trade_date.date()

            close_price = Decimal(str(row["close"]))
            ma_short_curr = row["ma_short"]
            ma_long_curr = row["ma_long"]
            ma_short_prev = prev_row["ma_short"]
            ma_long_prev = prev_row["ma_long"]

            # 检查是否有效 (均线有值)
            if pd.isna(ma_short_curr) or pd.isna(ma_long_curr):
                continue

            # 金叉：短周期从下向上穿越长周期
            if ma_short_prev <= ma_long_prev and ma_short_curr > ma_long_curr:
                signals.append(Signal(
                    ts_code=ts_code,
                    signal_type=SignalType.BUY,
                    date=trade_date,
                    price=close_price,
                    confidence=1.0,
                    reason=f"金叉：MA{self.short_window}上穿 MA{self.long_window}",
                ))
                in_position = True

            # 死叉：短周期从上向下穿越长周期
            elif ma_short_prev >= ma_long_prev and ma_short_curr < ma_long_curr:
                if in_position:  # 只有在持仓状态下才产生卖出信号
                    signals.append(Signal(
                        ts_code=ts_code,
                        signal_type=SignalType.SELL,
                        date=trade_date,
                        price=close_price,
                        confidence=1.0,
                        reason=f"死叉：MA{self.short_window}下穿 MA{self.long_window}",
                    ))
                    in_position = False

        return signals

    def get_parameters(self) -> Dict[str, Any]:
        """
        获取策略参数定义，包含完整的元数据

        Returns:
            参数字典，包含类型、默认值、范围、描述等
        """
        return {
            "short_window": {
                "name": "short_window",
                "type": "int",
                "default": self.config.short_window,
                "min_value": 1,
                "max_value": 100,
                "description": "短周期均线周期",
            },
            "long_window": {
                "name": "long_window",
                "type": "int",
                "default": self.config.long_window,
                "min_value": 2,
                "max_value": 200,
                "description": "长周期均线周期",
            },
            "stop_loss_pct": {
                "name": "stop_loss_pct",
                "type": "float",
                "default": self.config.stop_loss_pct,
                "min_value": 0.0,
                "max_value": 0.5,
                "description": "止损比例 (如 0.05 表示亏损 5% 时止损)",
            },
            "take_profit_pct": {
                "name": "take_profit_pct",
                "type": "float",
                "default": self.config.take_profit_pct,
                "min_value": 0.0,
                "max_value": 1.0,
                "description": "止盈比例 (如 0.10 表示盈利 10% 时止盈)",
            },
        }

    @classmethod
    def get_parameter_schema(cls) -> List[Dict[str, Any]]:
        """
        获取参数 Schema，用于 API 返回

        Returns:
            参数列表，每个参数包含完整定义
        """
        return [
            {"name": "short_window", "type": "int", "default": 20, "min_value": 1, "max_value": 100, "description": "短周期均线周期"},
            {"name": "long_window", "type": "int", "default": 60, "min_value": 2, "max_value": 200, "description": "长周期均线周期"},
            {"name": "stop_loss_pct", "type": "float", "default": 0.05, "min_value": 0.0, "max_value": 0.5, "description": "止损比例"},
            {"name": "take_profit_pct", "type": "float", "default": 0.10, "min_value": 0.0, "max_value": 1.0, "description": "止盈比例"},
        ]

    def __repr__(self) -> str:
        return f"DualMovingAverageStrategy(short={self.short_window}, long={self.long_window})"


# 常用参数预设
class FastMAStrategy(DualMovingAverageStrategy):
    """快速策略 (5/20 日均线)"""
    def __init__(self):
        super().__init__(short_window=5, long_window=20, name="FastMA-5/20")


class MediumMAStrategy(DualMovingAverageStrategy):
    """中速策略 (10/60 日均线)"""
    def __init__(self):
        super().__init__(short_window=10, long_window=60, name="MediumMA-10/60")


class SlowMAStrategy(DualMovingAverageStrategy):
    """慢速策略 (20/120 日均线)"""
    def __init__(self):
        super().__init__(short_window=20, long_window=120, name="SlowMA-20/120")


# 经典均线组合
class GoldenCrossStrategy(DualMovingAverageStrategy):
    """
    经典金叉策略 (20/60 日均线)
    最常用的中期趋势策略
    """
    def __init__(self):
        super().__init__(short_window=20, long_window=60, name="GoldenCross-20/60")
