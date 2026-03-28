# -*- coding: utf-8 -*-
"""
策略基类定义
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional, List

import pandas as pd


class SignalType(Enum):
    """信号类型"""
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"


@dataclass
class Signal:
    """交易信号"""
    ts_code: str
    signal_type: SignalType
    date: date
    price: Optional[Decimal] = None
    quantity: Optional[int] = None
    confidence: float = 1.0
    reason: str = ""

    def __str__(self) -> str:
        return f"Signal({self.ts_code}, {self.signal_type.value}, {self.date}, price={self.price})"


class BaseStrategy(ABC):
    """
    策略基类

    所有自定义策略都需要继承此类并实现generate_signals方法
    """

    def __init__(self, name: str = "BaseStrategy"):
        """
        初始化策略

        Args:
            name: 策略名称
        """
        self.name = name
        self._data: Optional[pd.DataFrame] = None

    def set_data(self, data: pd.DataFrame) -> "BaseStrategy":
        """
        设置策略数据

        Args:
            data: 包含OHLCV的DataFrame

        Returns:
            self，支持链式调用
        """
        self._data = data.copy()
        return self

    @abstractmethod
    def generate_signals(self, data: Optional[pd.DataFrame] = None) -> List[Signal]:
        """
        生成交易信号

        Args:
            data: 可选的数据，不传则使用已设置的数据

        Returns:
            交易信号列表
        """
        pass

    def get_data(self) -> Optional[pd.DataFrame]:
        """获取当前数据"""
        return self._data

    def validate_data(self, required_columns: List[str] = None) -> bool:
        """
        验证数据是否包含必要的列

        Args:
            required_columns: 必需的列名列表

        Returns:
            是否有效
        """
        if self._data is None or self._data.empty:
            return False

        if required_columns is None:
            required_columns = ["open", "high", "low", "close", "volume"]

        return all(col in self._data.columns for col in required_columns)

    def calculate_returns(self) -> pd.Series:
        """
        计算收益率

        Returns:
            收益率序列
        """
        if self._data is None or "close" not in self._data.columns:
            raise ValueError("数据未设置或不包含close列")

        return self._data["close"].pct_change()

    def calculate_cumulative_returns(self) -> pd.Series:
        """
        计算累计收益率

        Returns:
            累计收益率序列
        """
        returns = self.calculate_returns()
        return (1 + returns).cumprod()