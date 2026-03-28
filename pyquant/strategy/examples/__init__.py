# -*- coding: utf-8 -*-
"""
示例策略
"""
from datetime import date
from decimal import Decimal
from typing import List, Optional
import pandas as pd

from ..base import BaseStrategy, Signal, SignalType
from ..indicators import moving_average, macd, rsi


class MAStrategy(BaseStrategy):
    """
    双均线策略

    当短期均线上穿长期均线时买入，下穿时卖出
    """

    def __init__(
        self,
        short_period: int = 5,
        long_period: int = 20,
        name: str = "MA_Strategy",
    ):
        super().__init__(name)
        self.short_period = short_period
        self.long_period = long_period

    def generate_signals(self, data: Optional[pd.DataFrame] = None) -> List[Signal]:
        if data is not None:
            self.set_data(data)

        if not self.validate_data(["close"]):
            return []

        df = self._data.copy()

        # 计算均线
        df["ma_short"] = moving_average(df["close"], self.short_period)
        df["ma_long"] = moving_average(df["close"], self.long_period)

        signals = []

        for i in range(1, len(df)):
            # 跳过NaN
            if pd.isna(df.iloc[i]["ma_short"]) or pd.isna(df.iloc[i]["ma_long"]):
                continue

            prev_short = df.iloc[i - 1]["ma_short"]
            prev_long = df.iloc[i - 1]["ma_long"]
            curr_short = df.iloc[i]["ma_short"]
            curr_long = df.iloc[i]["ma_long"]

            signal_type = SignalType.HOLD
            reason = ""

            # 金叉买入
            if prev_short <= prev_long and curr_short > curr_long:
                signal_type = SignalType.BUY
                reason = f"MA{self.short_period}上穿MA{self.long_period}"
            # 死叉卖出
            elif prev_short >= prev_long and curr_short < curr_long:
                signal_type = SignalType.SELL
                reason = f"MA{self.short_period}下穿MA{self.long_period}"

            if signal_type != SignalType.HOLD:
                signals.append(Signal(
                    ts_code=df.iloc[i].get("ts_code", "UNKNOWN"),
                    signal_type=signal_type,
                    date=df.index[i] if isinstance(df.index[i], date) else date.today(),
                    price=Decimal(str(df.iloc[i]["close"])),
                    reason=reason,
                ))

        return signals


class MACDStrategy(BaseStrategy):
    """
    MACD策略

    DIF上穿DEA买入，下穿卖出
    """

    def __init__(
        self,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9,
        name: str = "MACD_Strategy",
    ):
        super().__init__(name)
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.signal_period = signal_period

    def generate_signals(self, data: Optional[pd.DataFrame] = None) -> List[Signal]:
        if data is not None:
            self.set_data(data)

        if not self.validate_data(["close"]):
            return []

        df = self._data.copy()

        # 计算MACD
        df["dif"], df["dea"], df["macd_hist"] = macd(
            df["close"],
            self.fast_period,
            self.slow_period,
            self.signal_period,
        )

        signals = []

        for i in range(1, len(df)):
            if pd.isna(df.iloc[i]["dif"]) or pd.isna(df.iloc[i]["dea"]):
                continue

            prev_dif = df.iloc[i - 1]["dif"]
            prev_dea = df.iloc[i - 1]["dea"]
            curr_dif = df.iloc[i]["dif"]
            curr_dea = df.iloc[i]["dea"]

            signal_type = SignalType.HOLD
            reason = ""

            # 金叉买入
            if prev_dif <= prev_dea and curr_dif > curr_dea:
                signal_type = SignalType.BUY
                reason = "MACD金叉"
            # 死叉卖出
            elif prev_dif >= prev_dea and curr_dif < curr_dea:
                signal_type = SignalType.SELL
                reason = "MACD死叉"

            if signal_type != SignalType.HOLD:
                signals.append(Signal(
                    ts_code=df.iloc[i].get("ts_code", "UNKNOWN"),
                    signal_type=signal_type,
                    date=df.index[i] if isinstance(df.index[i], date) else date.today(),
                    price=Decimal(str(df.iloc[i]["close"])),
                    reason=reason,
                ))

        return signals


class RSIStrategy(BaseStrategy):
    """
    RSI策略

    RSI低于超卖线买入，高于超买线卖出
    """

    def __init__(
        self,
        period: int = 14,
        oversold: float = 30.0,
        overbought: float = 70.0,
        name: str = "RSI_Strategy",
    ):
        super().__init__(name)
        self.period = period
        self.oversold = oversold
        self.overbought = overbought

    def generate_signals(self, data: Optional[pd.DataFrame] = None) -> List[Signal]:
        if data is not None:
            self.set_data(data)

        if not self.validate_data(["close"]):
            return []

        df = self._data.copy()

        # 计算RSI
        df["rsi"] = rsi(df["close"], self.period)

        signals = []

        for i in range(1, len(df)):
            if pd.isna(df.iloc[i]["rsi"]):
                continue

            prev_rsi = df.iloc[i - 1]["rsi"]
            curr_rsi = df.iloc[i]["rsi"]

            signal_type = SignalType.HOLD
            reason = ""

            # 超卖买入
            if prev_rsi < self.oversold and curr_rsi >= self.oversold:
                signal_type = SignalType.BUY
                reason = f"RSI突破超卖线({self.oversold})"
            # 超买卖出
            elif prev_rsi > self.overbought and curr_rsi <= self.overbought:
                signal_type = SignalType.SELL
                reason = f"RSI跌破超买线({self.overbought})"

            if signal_type != SignalType.HOLD:
                signals.append(Signal(
                    ts_code=df.iloc[i].get("ts_code", "UNKNOWN"),
                    signal_type=signal_type,
                    date=df.index[i] if isinstance(df.index[i], date) else date.today(),
                    price=Decimal(str(df.iloc[i]["close"])),
                    reason=reason,
                ))

        return signals