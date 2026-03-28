# -*- coding: utf-8 -*-
"""
回测绩效指标计算模块

提供专业的风险收益指标计算，包括：
- 收益指标：夏普比率、索提诺比率、卡尔玛比率等
- 风险指标：最大回撤、VaR、CVaR、波动率等
- 交易统计：胜率、盈亏比、持仓时间等
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class PerformanceMetricsResult:
    """绩效指标结果"""
    # 收益指标
    total_return: float = 0.0
    annualized_return: float = 0.0
    benchmark_return: float = 0.0
    alpha: float = 0.0

    # 风险指标
    volatility: float = 0.0
    max_drawdown: float = 0.0
    max_drawdown_duration: int = 0
    var_95: float = 0.0
    cvar_95: float = 0.0

    # 风险调整收益指标
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    calmar_ratio: float = 0.0

    # 交易统计
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    profit_factor: float = 0.0
    avg_profit: float = 0.0
    avg_loss: float = 0.0
    max_profit: float = 0.0
    max_loss: float = 0.0
    avg_holding_days: float = 0.0

    # 月度统计
    monthly_returns: Dict[str, float] = None
    best_month: float = 0.0
    worst_month: float = 0.0
    positive_months: int = 0
    negative_months: int = 0

    def __post_init__(self):
        if self.monthly_returns is None:
            self.monthly_returns = {}


class PerformanceMetricsCalculator:
    """绩效指标计算器"""

    def __init__(self, risk_free_rate: float = 0.03):
        """
        初始化计算器

        Args:
            risk_free_rate: 无风险利率（年化），默认 3%
        """
        self.risk_free_rate = risk_free_rate

    def calculate_all_metrics(
        self,
        daily_values: pd.DataFrame,
        trades: List[Dict[str, Any]],
        initial_cash: float = 1000000.0
    ) -> PerformanceMetricsResult:
        """
        计算所有绩效指标

        Args:
            daily_values: 每日净值 DataFrame，包含 date, total_value 列
            trades: 交易记录列表
            initial_cash: 初始资金

        Returns:
            PerformanceMetricsResult 包含所有指标
        """
        result = PerformanceMetricsResult()

        if daily_values.empty or len(daily_values) < 2:
            return result

        # 计算日收益率
        daily_returns = self._calculate_daily_returns(daily_values)

        # 收益指标
        result.total_return = self._calculate_total_return(daily_values, initial_cash)
        result.annualized_return = self._calculate_annualized_return(daily_returns)

        # 风险指标
        result.volatility = self._calculate_volatility(daily_returns)
        result.max_drawdown, result.max_drawdown_duration = self._calculate_max_drawdown(daily_values)
        result.var_95 = self._calculate_var(daily_returns, confidence=0.95)
        result.cvar_95 = self._calculate_cvar(daily_returns, confidence=0.95)

        # 风险调整收益指标
        result.sharpe_ratio = self._calculate_sharpe_ratio(daily_returns)
        result.sortino_ratio = self._calculate_sortino_ratio(daily_returns)
        result.calmar_ratio = self._calculate_calmar_ratio(result.annualized_return, result.max_drawdown)

        # 交易统计
        trade_stats = self._calculate_trade_stats(trades)
        result.total_trades = trade_stats['total_trades']
        result.winning_trades = trade_stats['winning_trades']
        result.losing_trades = trade_stats['losing_trades']
        result.win_rate = trade_stats['win_rate']
        result.profit_factor = trade_stats['profit_factor']
        result.avg_profit = trade_stats['avg_profit']
        result.avg_loss = trade_stats['avg_loss']
        result.max_profit = trade_stats['max_profit']
        result.max_loss = trade_stats['max_loss']
        result.avg_holding_days = trade_stats['avg_holding_days']

        # 月度统计
        monthly_stats = self._calculate_monthly_stats(daily_values)
        result.monthly_returns = monthly_stats['monthly_returns']
        result.best_month = monthly_stats['best_month']
        result.worst_month = monthly_stats['worst_month']
        result.positive_months = monthly_stats['positive_months']
        result.negative_months = monthly_stats['negative_months']

        return result

    def _calculate_daily_returns(self, daily_values: pd.DataFrame) -> pd.Series:
        """计算日收益率"""
        if 'total_value' not in daily_values.columns:
            return pd.Series()

        values = daily_values['total_value'].astype(float)
        returns = values.pct_change().dropna()
        return returns

    def _calculate_total_return(self, daily_values: pd.DataFrame, initial_cash: float) -> float:
        """计算总收益率"""
        if daily_values.empty or 'total_value' not in daily_values.columns:
            return 0.0

        final_value = float(daily_values['total_value'].iloc[-1])
        return (final_value - initial_cash) / initial_cash if initial_cash > 0 else 0.0

    def _calculate_annualized_return(self, daily_returns: pd.Series) -> float:
        """计算年化收益率"""
        if daily_returns.empty or len(daily_returns) < 2:
            return 0.0

        # 日收益率均值 * 252 交易日
        avg_daily_return = daily_returns.mean()
        return avg_daily_return * 252

    def _calculate_volatility(self, daily_returns: pd.Series) -> float:
        """计算年化波动率"""
        if daily_returns.empty or len(daily_returns) < 2:
            return 0.0

        # 日收益率标准差 * sqrt(252)
        return daily_returns.std() * np.sqrt(252)

    def _calculate_max_drawdown(self, daily_values: pd.DataFrame) -> Tuple[float, int]:
        """
        计算最大回撤和回撤持续时间

        Returns:
            (最大回撤率, 最大回撤持续天数)
        """
        if daily_values.empty or 'total_value' not in daily_values.columns:
            return 0.0, 0

        values = daily_values['total_value'].astype(float).values

        # 计算累计最大值
        running_max = np.maximum.accumulate(values)

        # 计算回撤
        drawdown = (values - running_max) / running_max

        # 最大回撤
        max_drawdown = np.min(drawdown)

        # 计算最大回撤持续时间
        max_dd_duration = 0
        current_dd_duration = 0

        for i in range(len(drawdown)):
            if drawdown[i] < 0:
                current_dd_duration += 1
                max_dd_duration = max(max_dd_duration, current_dd_duration)
            else:
                current_dd_duration = 0

        return max_drawdown, max_dd_duration

    def _calculate_sharpe_ratio(self, daily_returns: pd.Series) -> float:
        """
        计算夏普比率

        Sharpe Ratio = (Rp - Rf) / σp
        其中 Rp 是投资组合收益率，Rf 是无风险利率，σp 是投资组合波动率
        """
        if daily_returns.empty or len(daily_returns) < 2:
            return 0.0

        # 日无风险利率
        daily_risk_free = self.risk_free_rate / 252

        # 超额收益
        excess_returns = daily_returns - daily_risk_free

        # 夏普比率
        if daily_returns.std() == 0:
            return 0.0

        sharpe = excess_returns.mean() / daily_returns.std() * np.sqrt(252)
        return sharpe

    def _calculate_sortino_ratio(self, daily_returns: pd.Series) -> float:
        """
        计算索提诺比率

        Sortino Ratio = (Rp - Rf) / σd
        其中 σd 是下行标准差（只考虑负收益）
        """
        if daily_returns.empty or len(daily_returns) < 2:
            return 0.0

        # 日无风险利率
        daily_risk_free = self.risk_free_rate / 252

        # 超额收益
        excess_returns = daily_returns.mean() - daily_risk_free

        # 下行标准差（只考虑负收益）
        downside_returns = daily_returns[daily_returns < 0]
        if len(downside_returns) == 0:
            return 0.0

        downside_std = downside_returns.std() * np.sqrt(252)

        if downside_std == 0:
            return 0.0

        return excess_returns / downside_std

    def _calculate_calmar_ratio(self, annualized_return: float, max_drawdown: float) -> float:
        """
        计算卡尔玛比率

        Calmar Ratio = 年化收益 / |最大回撤|
        """
        if max_drawdown >= 0 or max_drawdown == 0:
            return 0.0

        return annualized_return / abs(max_drawdown)

    def _calculate_var(self, daily_returns: pd.Series, confidence: float = 0.95) -> float:
        """
        计算风险价值 VaR (Value at Risk)

        VaR 表示在给定置信水平下的最大损失
        """
        if daily_returns.empty or len(daily_returns) < 2:
            return 0.0

        return np.percentile(daily_returns, (1 - confidence) * 100)

    def _calculate_cvar(self, daily_returns: pd.Series, confidence: float = 0.95) -> float:
        """
        计算条件风险价值 CVaR (Conditional Value at Risk) / Expected Shortfall

        CVaR 表示在超过 VaR 阈值的条件下的平均损失
        """
        if daily_returns.empty or len(daily_returns) < 2:
            return 0.0

        var = self._calculate_var(daily_returns, confidence)
        return daily_returns[daily_returns <= var].mean()

    def _calculate_trade_stats(self, trades: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算交易统计指标"""
        if not trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0.0,
                'profit_factor': 0.0,
                'avg_profit': 0.0,
                'avg_loss': 0.0,
                'max_profit': 0.0,
                'max_loss': 0.0,
                'avg_holding_days': 0.0,
            }

        # 只统计卖出交易（有利润数据）
        sell_trades = [t for t in trades if t.get('trade_type') == 'sell' and t.get('profit') is not None]

        if not sell_trades:
            return {
                'total_trades': len(trades),
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0.0,
                'profit_factor': 0.0,
                'avg_profit': 0.0,
                'avg_loss': 0.0,
                'max_profit': 0.0,
                'max_loss': 0.0,
                'avg_holding_days': 0.0,
            }

        profits = [t['profit'] for t in sell_trades]
        winning_trades = [p for p in profits if p > 0]
        losing_trades = [p for p in profits if p <= 0]

        total_profit = sum(winning_trades) if winning_trades else 0
        total_loss = abs(sum(losing_trades)) if losing_trades else 0

        # 盈亏比 = 总盈利 / 总亏损
        profit_factor = total_profit / total_loss if total_loss > 0 else 0

        # 平均盈亏
        avg_profit = sum(winning_trades) / len(winning_trades) if winning_trades else 0
        avg_loss = sum(losing_trades) / len(losing_trades) if losing_trades else 0

        # 最大单笔盈亏
        max_profit = max(winning_trades) if winning_trades else 0
        max_loss = min(losing_trades) if losing_trades else 0

        # 胜率
        win_rate = len(winning_trades) / len(sell_trades) if sell_trades else 0

        # 平均持仓天数（基于交易记录中的持仓时间）
        holding_days = [t.get('holding_days', 0) for t in sell_trades if t.get('holding_days')]
        avg_holding_days = sum(holding_days) / len(holding_days) if holding_days else 0

        return {
            'total_trades': len(trades),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'avg_profit': avg_profit,
            'avg_loss': avg_loss,
            'max_profit': max_profit,
            'max_loss': max_loss,
            'avg_holding_days': avg_holding_days,
        }

    def _calculate_monthly_stats(self, daily_values: pd.DataFrame) -> Dict[str, Any]:
        """计算月度统计"""
        if daily_values.empty or 'total_value' not in daily_values.columns:
            return {
                'monthly_returns': {},
                'best_month': 0.0,
                'worst_month': 0.0,
                'positive_months': 0,
                'negative_months': 0,
            }

        df = daily_values.copy()
        df['date'] = pd.to_datetime(df['date'])
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month

        monthly_returns = {}

        # 按年月分组计算月度收益
        for (year, month), group in df.groupby(['year', 'month']):
            if len(group) >= 2:
                start_value = float(group.iloc[0]['total_value'])
                end_value = float(group.iloc[-1]['total_value'])
                if start_value > 0:
                    monthly_return = (end_value / start_value - 1)
                    key = f"{year}-{month:02d}"
                    monthly_returns[key] = monthly_return

        if not monthly_returns:
            return {
                'monthly_returns': {},
                'best_month': 0.0,
                'worst_month': 0.0,
                'positive_months': 0,
                'negative_months': 0,
            }

        returns_list = list(monthly_returns.values())
        positive_months = sum(1 for r in returns_list if r > 0)
        negative_months = sum(1 for r in returns_list if r < 0)

        return {
            'monthly_returns': monthly_returns,
            'best_month': max(returns_list),
            'worst_month': min(returns_list),
            'positive_months': positive_months,
            'negative_months': negative_months,
        }

    def get_metrics_summary(self, result: PerformanceMetricsResult) -> Dict[str, Any]:
        """
        获取指标摘要（用于前端展示）

        Returns:
            格式化的指标字典
        """
        return {
            # 收益指标
            'returns': {
                'total_return': round(result.total_return * 100, 2),
                'annualized_return': round(result.annualized_return * 100, 2),
                'alpha': round(result.alpha * 100, 2),
            },
            # 风险指标
            'risk': {
                'volatility': round(result.volatility * 100, 2),
                'max_drawdown': round(result.max_drawdown * 100, 2),
                'max_drawdown_duration': result.max_drawdown_duration,
                'var_95': round(result.var_95 * 100, 2),
                'cvar_95': round(result.cvar_95 * 100, 2),
            },
            # 风险调整收益
            'risk_adjusted': {
                'sharpe_ratio': round(result.sharpe_ratio, 2),
                'sortino_ratio': round(result.sortino_ratio, 2),
                'calmar_ratio': round(result.calmar_ratio, 2),
            },
            # 交易统计
            'trades': {
                'total_trades': result.total_trades,
                'winning_trades': result.winning_trades,
                'losing_trades': result.losing_trades,
                'win_rate': round(result.win_rate * 100, 2),
                'profit_factor': round(result.profit_factor, 2),
                'avg_profit': round(result.avg_profit, 2),
                'avg_loss': round(result.avg_loss, 2),
                'max_profit': round(result.max_profit, 2),
                'max_loss': round(result.max_loss, 2),
                'avg_holding_days': round(result.avg_holding_days, 1),
            },
            # 月度统计
            'monthly': {
                'best_month': round(result.best_month * 100, 2),
                'worst_month': round(result.worst_month * 100, 2),
                'positive_months': result.positive_months,
                'negative_months': result.negative_months,
                'monthly_returns': {k: round(v * 100, 2) for k, v in result.monthly_returns.items()},
            }
        }
