"""
单因子回测模块
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd
import numpy as np
from .base import Factor, get_factor


class SingleFactorBacktest:
    """单因子回测"""

    def __init__(self):
        self.results: Optional[Dict[str, Any]] = None
        self.group_returns: Optional[pd.DataFrame] = None
        self.long_short_returns: Optional[pd.Series] = None

    def run(
        self,
        factor: Factor,
        stock_data: Dict[str, pd.DataFrame],
        start_date: str,
        end_date: str,
        quantiles: int = 5,
        rebalance_freq: str = "M"  # D=日, W=周, M=月
    ) -> Dict[str, Any]:
        """
        运行单因子回测

        按因子值将股票分组，计算每组收益和多空对冲收益

        Args:
            factor: 因子实例
            stock_data: 股票数据字典 {ts_code: DataFrame}
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            quantiles: 分组数量（默认 5）
            rebalance_freq: 再平衡频率

        Returns:
            Dict: 回测结果
        """
        # 1. 计算所有股票的因子值
        factor_values = {}
        price_data = {}

        for ts_code, data in stock_data.items():
            # 筛选日期范围
            mask = (data.index >= start_date) & (data.index <= end_date)
            filtered_data = data[mask]

            if len(filtered_data) < 20:  # 最小数据量
                continue

            # 计算因子值
            fv = factor.calculate(filtered_data)
            factor_values[ts_code] = fv

            # 保存价格数据
            price_data[ts_code] = filtered_data['close']

        if not factor_values:
            return {"error": "No valid data for backtest"}

        # 2. 构建因子值和价格的 DataFrame
        factor_df = pd.DataFrame(factor_values)
        price_df = pd.DataFrame(price_data)

        # 3. 计算每日收益
        returns_df = price_df.pct_change()

        # 4. 按日期分组回测
        all_dates = factor_df.index

        group_returns_list = []
        long_short_list = []

        for date in all_dates:
            if date not in returns_df.index:
                continue

            # 获取当日因子值和次日收益
            daily_factors = factor_df.loc[date]
            if date in returns_df.index:
                # 使用当日的因子值预测次日收益
                idx = returns_df.index.get_loc(date)
                if idx < len(returns_df) - 1:
                    next_date = returns_df.index[idx + 1]
                    daily_returns = returns_df.loc[next_date]
                else:
                    continue
            else:
                continue

            # 合并数据
            data = pd.DataFrame({
                'factor': daily_factors,
                'returns': daily_returns
            }).dropna()

            if len(data) < quantiles:
                continue

            # 按因子值分组
            try:
                data['group'] = pd.qcut(
                    data['factor'],
                    quantiles,
                    labels=[f"Q{i+1}" for i in range(quantiles)],
                    duplicates='drop'
                )
            except ValueError:
                continue

            # 计算每组收益
            daily_group_returns = {}
            for group_name in [f"Q{i+1}" for i in range(quantiles)]:
                group_data = data[data['group'] == group_name]
                if len(group_data) > 0:
                    avg_return = group_data['returns'].mean()
                    daily_group_returns[group_name] = avg_return
                else:
                    daily_group_returns[group_name] = 0

            daily_group_returns['date'] = date
            group_returns_list.append(daily_group_returns)

            # 计算多空收益（Top组 - Bottom组）
            top_returns = daily_group_returns.get(f"Q{quantiles}", 0)
            bottom_returns = daily_group_returns.get("Q1", 0)
            long_short = top_returns - bottom_returns

            long_short_list.append({
                'date': date,
                'return': long_short,
                'top_return': top_returns,
                'bottom_return': bottom_returns
            })

        if not group_returns_list:
            return {"error": "No valid backtest results"}

        # 5. 整理结果
        self.group_returns = pd.DataFrame(group_returns_list)
        if 'date' in self.group_returns.columns:
            self.group_returns.set_index('date', inplace=True)

        long_short_df = pd.DataFrame(long_short_list)
        if len(long_short_df) > 0 and 'date' in long_short_df.columns:
            long_short_df.set_index('date', inplace=True)
            self.long_short_returns = long_short_df['return']

        # 6. 计算统计指标
        results = self._calculate_stats(quantiles)
        self.results = results

        return results

    def _calculate_stats(self, quantiles: int) -> Dict[str, Any]:
        """计算回测统计指标"""
        if self.group_returns is None or len(self.group_returns) == 0:
            return {}

        stats = {
            "quantile_count": quantiles,
            "total_days": len(self.group_returns),
            "quantiles": {}
        }

        # 每组统计
        for group_name in [f"Q{i+1}" for i in range(quantiles)]:
            if group_name in self.group_returns.columns:
                returns = self.group_returns[group_name]
                cumulative = (1 + returns).cumprod() - 1

                stats["quantiles"][group_name] = {
                    "total_return": float(cumulative.iloc[-1]) if len(cumulative) > 0 else 0,
                    "annual_return": float(returns.mean() * 252),
                    "annual_volatility": float(returns.std() * np.sqrt(252)),
                    "sharpe_ratio": float(returns.mean() / returns.std() * np.sqrt(252)) if returns.std() > 0 else 0,
                    "max_drawdown": float(self._calculate_max_drawdown(cumulative)),
                    "win_rate": float((returns > 0).sum() / len(returns)) if len(returns) > 0 else 0
                }

        # 多空对冲统计
        if self.long_short_returns is not None and len(self.long_short_returns) > 0:
            ls_returns = self.long_short_returns
            ls_cumulative = (1 + ls_returns).cumprod() - 1

            stats["long_short"] = {
                "total_return": float(ls_cumulative.iloc[-1]) if len(ls_cumulative) > 0 else 0,
                "annual_return": float(ls_returns.mean() * 252),
                "annual_volatility": float(ls_returns.std() * np.sqrt(252)),
                "sharpe_ratio": float(ls_returns.mean() / ls_returns.std() * np.sqrt(252)) if ls_returns.std() > 0 else 0,
                "max_drawdown": float(self._calculate_max_drawdown(ls_cumulative)),
                "win_rate": float((ls_returns > 0).sum() / len(ls_returns)) if len(ls_returns) > 0 else 0
            }

        # 收益曲线数据
        stats["equity_curves"] = self._get_equity_curves(quantiles)

        return stats

    def _calculate_max_drawdown(self, cumulative_returns: pd.Series) -> float:
        """计算最大回撤"""
        if len(cumulative_returns) == 0:
            return 0

        rolling_max = cumulative_returns.expanding().max()
        drawdown = cumulative_returns - rolling_max
        max_drawdown = drawdown.min()
        return max_drawdown

    def _get_equity_curves(self, quantiles: int) -> Dict[str, List[Dict[str, Any]]]:
        """获取收益曲线数据"""
        curves = {}

        # 每组收益曲线
        for group_name in [f"Q{i+1}" for i in range(quantiles)]:
            if group_name in self.group_returns.columns:
                returns = self.group_returns[group_name]
                cumulative = (1 + returns).cumprod() - 1

                curves[group_name] = [
                    {"date": date.strftime("%Y-%m-%d"), "value": float(value)}
                    for date, value in cumulative.items()
                ]

        # 多空收益曲线
        if self.long_short_returns is not None:
            ls_cumulative = (1 + self.long_short_returns).cumprod() - 1
            curves["long_short"] = [
                {"date": date.strftime("%Y-%m-%d"), "value": float(value)}
                for date, value in ls_cumulative.items()
            ]

        return curves

    def get_group_returns(self) -> Optional[pd.DataFrame]:
        """获取分组收益"""
        return self.group_returns

    def get_long_short_returns(self) -> Optional[pd.Series]:
        """获取多空对冲收益"""
        return self.long_short_returns


def run_single_factor_backtest(
    factor_id: str,
    factor_params: Dict[str, Any],
    stock_data: Dict[str, pd.DataFrame],
    start_date: str,
    end_date: str,
    quantiles: int = 5
) -> Dict[str, Any]:
    """
    便捷函数：运行单因子回测

    Args:
        factor_id: 因子 ID
        factor_params: 因子参数
        stock_data: 股票数据
        start_date: 开始日期
        end_date: 结束日期
        quantiles: 分组数

    Returns:
        Dict: 回测结果
    """
    factor = get_factor(factor_id, **factor_params)
    if not factor:
        return {"error": f"Unknown factor: {factor_id}"}

    backtest = SingleFactorBacktest()
    results = backtest.run(
        factor=factor,
        stock_data=stock_data,
        start_date=start_date,
        end_date=end_date,
        quantiles=quantiles
    )

    return results
