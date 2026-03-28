# -*- coding: utf-8 -*-
"""
数据模块测试
"""
import pytest
from datetime import date, datetime
from decimal import Decimal
import pandas as pd
import numpy as np

# 测试策略模块
from pyquant.strategy.base import BaseStrategy, Signal, SignalType
from pyquant.strategy.indicators import (
    moving_average,
    exponential_moving_average,
    macd,
    rsi,
    kdj,
    bollinger_bands,
)
from pyquant.strategy.examples import MAStrategy, MACDStrategy, RSIStrategy


class TestIndicators:
    """技术指标测试"""

    def test_moving_average(self):
        """测试移动平均"""
        data = pd.Series([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        ma = moving_average(data, 5)

        assert len(ma) == len(data)
        assert pd.isna(ma.iloc[0])  # 前4个是NaN
        assert ma.iloc[5] == 4.0  # (1+2+3+4+5)/5 = 3

    def test_exponential_moving_average(self):
        """测试指数移动平均"""
        data = pd.Series([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        ema = exponential_moving_average(data, 5)

        assert len(ema) == len(data)
        assert not pd.isna(ema.iloc[0])  # EMA从第一个值开始

    def test_macd(self):
        """测试MACD"""
        np.random.seed(42)
        data = pd.Series(np.random.randn(100).cumsum() + 100)
        dif, dea, macd_hist = macd(data)

        assert len(dif) == len(data)
        assert len(dea) == len(data)
        assert len(macd_hist) == len(data)

    def test_rsi(self):
        """测试RSI"""
        data = pd.Series([10, 11, 12, 11, 13, 14, 13, 15, 16, 15,
                          17, 18, 17, 19, 20, 19, 21, 22, 21, 23])
        rsi_value = rsi(data, 14)

        assert len(rsi_value) == len(data)
        # RSI应该在0-100之间
        valid_values = rsi_value.dropna()
        assert all(0 <= v <= 100 for v in valid_values)

    def test_kdj(self):
        """测试KDJ"""
        np.random.seed(42)
        high = pd.Series(np.random.randn(50).cumsum() + 110)
        low = pd.Series(np.random.randn(50).cumsum() + 90)
        close = pd.Series(np.random.randn(50).cumsum() + 100)

        k, d, j = kdj(high, low, close)

        assert len(k) == len(high)
        assert len(d) == len(high)
        assert len(j) == len(high)

    def test_bollinger_bands(self):
        """测试布林带"""
        data = pd.Series(np.random.randn(100).cumsum() + 100)
        upper, middle, lower = bollinger_bands(data, 20)

        assert len(upper) == len(data)
        assert len(middle) == len(data)
        assert len(lower) == len(data)


class TestStrategies:
    """策略测试"""

    @pytest.fixture
    def sample_data(self):
        """生成测试数据"""
        np.random.seed(42)
        dates = pd.date_range(start="2023-01-01", periods=100, freq="D")
        close = pd.Series(np.random.randn(100).cumsum() + 100)

        df = pd.DataFrame({
            "trade_date": dates,
            "ts_code": "000001.SZ",
            "open": close * 0.99,
            "high": close * 1.02,
            "low": close * 0.98,
            "close": close,
            "volume": np.random.randint(1000000, 10000000, 100),
        })
        return df

    def test_ma_strategy(self, sample_data):
        """测试均线策略"""
        strategy = MAStrategy(short_period=5, long_period=20)
        signals = strategy.generate_signals(sample_data)

        assert isinstance(signals, list)
        for signal in signals:
            assert isinstance(signal, Signal)
            assert signal.signal_type in [SignalType.BUY, SignalType.SELL]

    def test_macd_strategy(self, sample_data):
        """测试MACD策略"""
        strategy = MACDStrategy()
        signals = strategy.generate_signals(sample_data)

        assert isinstance(signals, list)
        for signal in signals:
            assert isinstance(signal, Signal)

    def test_rsi_strategy(self, sample_data):
        """测试RSI策略"""
        strategy = RSIStrategy(period=14, oversold=30, overbought=70)
        signals = strategy.generate_signals(sample_data)

        assert isinstance(signals, list)


class TestPortfolio:
    """组合管理测试"""

    def test_buy(self):
        """测试买入"""
        from pyquant.backtest.portfolio import Portfolio

        portfolio = Portfolio(cash=Decimal("100000"))
        portfolio.buy("000001.SZ", 1000, Decimal("10"))

        assert portfolio.cash == Decimal("99000")
        assert "000001.SZ" in portfolio.positions
        assert portfolio.positions["000001.SZ"].shares == 1000

    def test_sell(self):
        """测试卖出"""
        from pyquant.backtest.portfolio import Portfolio

        portfolio = Portfolio(cash=Decimal("100000"))
        portfolio.buy("000001.SZ", 1000, Decimal("10"))
        portfolio.sell("000001.SZ", 500, Decimal("12"))

        assert portfolio.cash == Decimal("99600")
        assert portfolio.positions["000001.SZ"].shares == 500

    def test_position_value(self):
        """测试持仓市值"""
        from pyquant.backtest.portfolio import Portfolio

        portfolio = Portfolio(cash=Decimal("100000"))
        portfolio.buy("000001.SZ", 1000, Decimal("10"))
        portfolio.update_market_value("000001.SZ", Decimal("12"))

        assert portfolio.position_value == Decimal("12000")
        assert portfolio.total_value == Decimal("100000") - Decimal("10000") + Decimal("12000")


class TestRiskManager:
    """风控测试"""

    def test_signal_check(self):
        """测试信号检查"""
        from pyquant.trade.risk import RiskManager, RiskConfig
        from pyquant.strategy.base import Signal, SignalType

        config = RiskConfig(
            max_position_ratio=Decimal("0.95"),
            max_single_position_ratio=Decimal("0.2"),
        )
        risk_manager = RiskManager(config)

        signal = Signal(
            ts_code="000001.SZ",
            signal_type=SignalType.BUY,
            date=date.today(),
            price=Decimal("10"),
            quantity=100,
        )

        passed, reason = risk_manager.check_signal(
            signal=signal,
            portfolio_value=Decimal("100000"),
            positions={},
            available_cash=Decimal("100000"),
        )

        assert passed
        assert reason == "通过"

    def test_stop_loss(self):
        """测试止损检查"""
        from pyquant.trade.risk import RiskManager, RiskConfig

        config = RiskConfig(stop_loss_ratio=Decimal("0.08"))
        risk_manager = RiskManager(config)

        # 触发止损
        assert risk_manager.check_stop_loss("000001.SZ", Decimal("10"), Decimal("9"))

        # 未触发止损
        assert not risk_manager.check_stop_loss("000001.SZ", Decimal("10"), Decimal("9.5"))

    def test_take_profit(self):
        """测试止盈检查"""
        from pyquant.trade.risk import RiskManager, RiskConfig

        config = RiskConfig(take_profit_ratio=Decimal("0.2"))
        risk_manager = RiskManager(config)

        # 触发止盈
        assert risk_manager.check_take_profit("000001.SZ", Decimal("10"), Decimal("12"))

        # 未触发止盈
        assert not risk_manager.check_take_profit("000001.SZ", Decimal("10"), Decimal("11"))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])