"""
因子计算模块 - 支持常见技术因子和财务因子
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np


class Factor(ABC):
    """因子基类"""

    id: str = ""
    name: str = ""
    description: str = ""
    category: str = "technical"  # technical / fundamental
    params: Dict[str, Any] = {}

    @abstractmethod
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        计算因子值

        Args:
            data: DataFrame 包含股票数据，列包括：
                  - open, high, low, close, volume
                  - 以及可能的其他指标

        Returns:
            pd.Series: 因子值序列
        """
        pass

    def get_info(self) -> Dict[str, Any]:
        """获取因子信息"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "params": self.params
        }


class MomentumFactor(Factor):
    """动量因子 - 过去 N 日收益率"""

    id = "momentum"
    name = "动量因子"
    description = "过去 N 日收益率，衡量价格动量"
    category = "technical"
    params = {
        "period": {
            "name": "计算周期",
            "type": "int",
            "default": 20,
            "min": 5,
            "max": 252,
            "description": "计算动量的交易日数量"
        }
    }

    def __init__(self, period: int = 20):
        self.period = period

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """计算动量因子"""
        if len(data) < self.period + 1:
            return pd.Series(index=data.index, dtype=float)

        # 计算收益率: (当前价格 - N日前价格) / N日前价格
        momentum = (data['close'] - data['close'].shift(self.period)) / data['close'].shift(self.period)
        return momentum


class VolatilityFactor(Factor):
    """波动率因子 - 过去 N 日收益率标准差"""

    id = "volatility"
    name = "波动率因子"
    description = "过去 N 日收益率标准差，衡量价格波动风险"
    category = "technical"
    params = {
        "period": {
            "name": "计算周期",
            "type": "int",
            "default": 20,
            "min": 5,
            "max": 252,
            "description": "计算波动率的交易日数量"
        }
    }

    def __init__(self, period: int = 20):
        self.period = period

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """计算波动率因子"""
        if len(data) < self.period + 1:
            return pd.Series(index=data.index, dtype=float)

        # 计算日收益率
        returns = data['close'].pct_change()
        # 计算滚动标准差
        volatility = returns.rolling(window=self.period).std()
        return volatility


class VolumeFactor(Factor):
    """成交量因子 - 过去 N 日成交量均值"""

    id = "volume"
    name = "成交量因子"
    description = "过去 N 日成交量均值，衡量交易活跃度"
    category = "technical"
    params = {
        "period": {
            "name": "计算周期",
            "type": "int",
            "default": 20,
            "min": 5,
            "max": 252,
            "description": "计算成交量的交易日数量"
        }
    }

    def __init__(self, period: int = 20):
        self.period = period

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """计算成交量因子"""
        if len(data) < self.period:
            return pd.Series(index=data.index, dtype=float)

        # 计算成交量均线
        volume_ma = data['volume'].rolling(window=self.period).mean()
        # 标准化: 当日成交量 / 均值
        volume_factor = data['volume'] / volume_ma
        return volume_factor


class TurnoverFactor(Factor):
    """换手率因子 - 成交量 / 流通股本"""

    id = "turnover"
    name = "换手率因子"
    description = "换手率，衡量股票流动性"
    category = "technical"
    params = {
        "period": {
            "name": "计算周期",
            "type": "int",
            "default": 20,
            "min": 5,
            "max": 252,
            "description": "计算换手率的交易日数量"
        }
    }

    def __init__(self, period: int = 20):
        self.period = period

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """计算换手率因子"""
        if len(data) < self.period:
            return pd.Series(index=data.index, dtype=float)

        # 如果数据中有 turnover 列，直接使用
        if 'turnover' in data.columns:
            return data['turnover'].rolling(window=self.period).mean()

        # 否则用成交量近似（假设流通股本固定）
        turnover = data['volume'].rolling(window=self.period).mean()
        return turnover


class RSIFactor(Factor):
    """RSI 因子 - 相对强弱指标"""

    id = "rsi"
    name = "RSI 因子"
    description = "相对强弱指标，衡量超买超卖"
    category = "technical"
    params = {
        "period": {
            "name": "计算周期",
            "type": "int",
            "default": 14,
            "min": 6,
            "max": 30,
            "description": "RSI 计算周期"
        }
    }

    def __init__(self, period: int = 14):
        self.period = period

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """计算 RSI 因子"""
        if len(data) < self.period + 1:
            return pd.Series(index=data.index, dtype=float)

        # 计算价格变动
        delta = data['close'].diff()

        # 分离上涨和下跌
        gain = (delta.where(delta > 0, 0)).rolling(window=self.period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.period).mean()

        # 计算 RS 和 RSI
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        return rsi


class MACDFactor(Factor):
    """MACD 因子 - 趋势跟踪指标"""

    id = "macd"
    name = "MACD 因子"
    description = "MACD 柱状图值，衡量趋势强度"
    category = "technical"
    params = {
        "fast": {
            "name": "快线周期",
            "type": "int",
            "default": 12,
            "min": 5,
            "max": 30,
            "description": "快速 EMA 周期"
        },
        "slow": {
            "name": "慢线周期",
            "type": "int",
            "default": 26,
            "min": 10,
            "max": 60,
            "description": "慢速 EMA 周期"
        },
        "signal": {
            "name": "信号线周期",
            "type": "int",
            "default": 9,
            "min": 5,
            "max": 20,
            "description": "信号线 EMA 周期"
        }
    }

    def __init__(self, fast: int = 12, slow: int = 26, signal: int = 9):
        self.fast = fast
        self.slow = slow
        self.signal = signal

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """计算 MACD 因子"""
        if len(data) < self.slow + self.signal:
            return pd.Series(index=data.index, dtype=float)

        # 计算 EMA
        ema_fast = data['close'].ewm(span=self.fast, adjust=False).mean()
        ema_slow = data['close'].ewm(span=self.slow, adjust=False).mean()

        # 计算 MACD 线和信号线
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=self.signal, adjust=False).mean()

        # 返回 MACD 柱状图
        macd_histogram = macd_line - signal_line
        return macd_histogram


class MeanReversionFactor(Factor):
    """均值回归因子 - 价格偏离均线的程度"""

    id = "mean_reversion"
    name = "均值回归因子"
    description = "价格偏离均线的标准化距离，衡量回归潜力"
    category = "technical"
    params = {
        "period": {
            "name": "计算周期",
            "type": "int",
            "default": 20,
            "min": 5,
            "max": 252,
            "description": "均线周期"
        }
    }

    def __init__(self, period: int = 20):
        self.period = period

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """计算均值回归因子"""
        if len(data) < self.period:
            return pd.Series(index=data.index, dtype=float)

        # 计算均线
        ma = data['close'].rolling(window=self.period).mean()
        # 计算标准差
        std = data['close'].rolling(window=self.period).std()

        # 标准化偏离: (价格 - 均线) / 标准差
        z_score = (data['close'] - ma) / std
        return z_score


# 因子注册表
FACTOR_REGISTRY: Dict[str, type] = {
    "momentum": MomentumFactor,
    "volatility": VolatilityFactor,
    "volume": VolumeFactor,
    "turnover": TurnoverFactor,
    "rsi": RSIFactor,
    "macd": MACDFactor,
    "mean_reversion": MeanReversionFactor,
}


def get_factor(factor_id: str, **params) -> Optional[Factor]:
    """
    根据 ID 获取因子实例

    Args:
        factor_id: 因子 ID
        **params: 因子参数

    Returns:
        Factor 实例或 None
    """
    factor_class = FACTOR_REGISTRY.get(factor_id)
    if factor_class:
        return factor_class(**params)
    return None


def get_all_factors() -> List[Dict[str, Any]]:
    """获取所有可用因子的信息"""
    factors = []
    for factor_id, factor_class in FACTOR_REGISTRY.items():
        # 创建实例获取信息
        instance = factor_class()
        factors.append(instance.get_info())
    return factors


def calculate_factor_for_stocks(factor_id: str, stock_data: Dict[str, pd.DataFrame], **params) -> Dict[str, pd.Series]:
    """
    为多只股票计算因子值

    Args:
        factor_id: 因子 ID
        stock_data: 股票数据字典 {ts_code: DataFrame}
        **params: 因子参数

    Returns:
        因子值字典 {ts_code: Series}
    """
    factor = get_factor(factor_id, **params)
    if not factor:
        return {}

    results = {}
    for ts_code, data in stock_data.items():
        results[ts_code] = factor.calculate(data)

    return results
