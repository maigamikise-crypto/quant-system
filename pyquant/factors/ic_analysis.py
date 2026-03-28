"""
IC/IR 分析模块 - 因子有效性分析
"""
from typing import Dict, List, Tuple, Any, Optional
import pandas as pd
import numpy as np


class ICAnalyzer:
    """IC 分析器 - 分析因子的预测能力"""

    def __init__(self):
        self.ic_series: Optional[pd.Series] = None
        self.ic_stats: Optional[Dict[str, Any]] = None

    def calculate_ic(
        self,
        factor_values: pd.Series,
        forward_returns: pd.Series,
        method: str = "spearman"
    ) -> float:
        """
        计算信息系数 (IC)

        IC 是因子值与下期收益的相关系数，衡量因子的预测能力

        Args:
            factor_values: 因子值序列
            forward_returns: 下期收益序列（前瞻收益）
            method: 相关系数方法，"spearman" 或 "pearson"

        Returns:
            float: IC 值，范围 [-1, 1]
        """
        # 对齐数据
        aligned_data = pd.DataFrame({
            'factor': factor_values,
            'returns': forward_returns
        }).dropna()

        if len(aligned_data) < 3:
            return np.nan

        if method == "spearman":
            # Spearman 秩相关系数（手动计算，无需 scipy）
            ic = self._spearman_correlation(
                aligned_data['factor'].values,
                aligned_data['returns'].values
            )
        else:
            # Pearson 相关系数
            ic = aligned_data['factor'].corr(aligned_data['returns'])

        return ic

    def calculate_ic_series(
        self,
        factor_df: pd.DataFrame,
        returns_df: pd.DataFrame,
        method: str = "spearman"
    ) -> pd.Series:
        """
        计算 IC 时间序列

        Args:
            factor_df: DataFrame，索引为日期，列为股票代码，值为因子值
            returns_df: DataFrame，索引为日期，列为股票代码，值为下期收益
            method: 相关系数方法

        Returns:
            pd.Series: IC 时间序列
        """
        ic_values = []
        dates = []

        # 获取两个 DataFrame 共同的日期
        common_dates = factor_df.index.intersection(returns_df.index)

        for date in common_dates:
            # 获取当日因子值和收益
            factor_values = factor_df.loc[date]
            forward_returns = returns_df.loc[date]

            # 计算当日 IC
            ic = self.calculate_ic(factor_values, forward_returns, method)

            if not np.isnan(ic):
                ic_values.append(ic)
                dates.append(date)

        self.ic_series = pd.Series(ic_values, index=pd.DatetimeIndex(dates))
        return self.ic_series

    def calculate_ir(self, ic_series: Optional[pd.Series] = None) -> float:
        """
        计算信息比率 (IR)

        IR = IC均值 / IC标准差
        衡量因子稳定性，IR > 0.5 通常认为有效

        Args:
            ic_series: IC 时间序列，如果为 None 使用 self.ic_series

        Returns:
            float: IR 值
        """
        series = ic_series if ic_series is not None else self.ic_series

        if series is None or len(series) == 0:
            return np.nan

        ic_mean = series.mean()
        ic_std = series.std()

        if ic_std == 0 or np.isnan(ic_std):
            return np.nan

        ir = ic_mean / ic_std
        return ir

    def get_ic_stats(self, ic_series: Optional[pd.Series] = None) -> Dict[str, Any]:
        """
        获取 IC 统计信息

        Args:
            ic_series: IC 时间序列，如果为 None 使用 self.ic_series

        Returns:
            Dict: IC 统计信息
        """
        series = ic_series if ic_series is not None else self.ic_series

        if series is None or len(series) == 0:
            return {
                "ic_mean": np.nan,
                "ic_std": np.nan,
                "ir": np.nan,
                "ic_win_rate": np.nan,
                "ic_positive_count": 0,
                "ic_negative_count": 0,
                "max_ic": np.nan,
                "min_ic": np.nan,
                "ic_series": []
            }

        # 基本统计
        ic_mean = series.mean()
        ic_std = series.std()
        ir = self.calculate_ir(series)

        # IC 胜率（IC > 0 的比例）
        positive_count = (series > 0).sum()
        negative_count = (series < 0).sum()
        ic_win_rate = positive_count / len(series) if len(series) > 0 else 0

        # 最大连续胜/败次数
        max_consecutive_wins = self._max_consecutive(series > 0)
        max_consecutive_losses = self._max_consecutive(series < 0)

        # 转换为时间序列数据（用于图表）
        ic_series_data = [
            {"date": date.strftime("%Y-%m-%d"), "ic": float(ic)}
            for date, ic in series.items()
            if not np.isnan(ic)
        ]

        stats_dict = {
            "ic_mean": float(ic_mean),
            "ic_std": float(ic_std),
            "ir": float(ir),
            "ic_win_rate": float(ic_win_rate),
            "ic_positive_count": int(positive_count),
            "ic_negative_count": int(negative_count),
            "max_ic": float(series.max()),
            "min_ic": float(series.min()),
            "max_consecutive_wins": int(max_consecutive_wins),
            "max_consecutive_losses": int(max_consecutive_losses),
            "total_periods": len(series),
            "ic_series": ic_series_data
        }

        self.ic_stats = stats_dict
        return stats_dict

    def _spearman_correlation(self, x: np.ndarray, y: np.ndarray) -> float:
        """
        计算 Spearman 秩相关系数

        使用排名计算相关系数
        """
        # 计算排名
        x_rank = pd.Series(x).rank().values
        y_rank = pd.Series(y).rank().values

        # 计算 Pearson 相关系数
        n = len(x_rank)
        if n < 2:
            return np.nan

        mean_x = np.mean(x_rank)
        mean_y = np.mean(y_rank)

        numerator = np.sum((x_rank - mean_x) * (y_rank - mean_y))
        denominator = np.sqrt(np.sum((x_rank - mean_x) ** 2)) * np.sqrt(np.sum((y_rank - mean_y) ** 2))

        if denominator == 0:
            return np.nan

        return numerator / denominator

    def _max_consecutive(self, series: pd.Series) -> int:
        """计算最大连续 True 次数"""
        if len(series) == 0:
            return 0

        # 将布尔序列转为整数
        int_series = series.astype(int)

        # 找到连续的 1
        max_count = 0
        current_count = 0

        for val in int_series:
            if val == 1:
                current_count += 1
                max_count = max(max_count, current_count)
            else:
                current_count = 0

        return max_count

    def calculate_quantile_returns(
        self,
        factor_df: pd.DataFrame,
        returns_df: pd.DataFrame,
        quantiles: int = 5
    ) -> Dict[str, Any]:
        """
        计算分位数收益

        将股票按因子值分为 N 组，计算每组的平均收益

        Args:
            factor_df: 因子值 DataFrame
            returns_df: 收益 DataFrame
            quantiles: 分组数量（默认 5）

        Returns:
            Dict: 分组收益信息
        """
        group_returns = {f"Q{i+1}": [] for i in range(quantiles)}
        long_short_returns = []

        common_dates = factor_df.index.intersection(returns_df.index)

        for date in common_dates:
            factor_values = factor_df.loc[date]
            forward_returns = returns_df.loc[date]

            # 合并数据
            data = pd.DataFrame({
                'factor': factor_values,
                'returns': forward_returns
            }).dropna()

            if len(data) < quantiles:
                continue

            # 按因子值分组
            data['group'] = pd.qcut(data['factor'], quantiles, labels=[f"Q{i+1}" for i in range(quantiles)])

            # 计算每组平均收益
            for group_name in group_returns.keys():
                group_data = data[data['group'] == group_name]
                if len(group_data) > 0:
                    avg_return = group_data['returns'].mean()
                    group_returns[group_name].append({
                        "date": date.strftime("%Y-%m-%d"),
                        "return": float(avg_return)
                    })

            # 计算多空收益（Top组 - Bottom组）
            top_returns = data[data['group'] == f"Q{quantiles}"]['returns'].mean()
            bottom_returns = data[data['group'] == "Q1"]['returns'].mean()
            long_short = top_returns - bottom_returns

            long_short_returns.append({
                "date": date.strftime("%Y-%m-%d"),
                "return": float(long_short)
            })

        # 计算每组累计收益
        quantile_cumulative = {}
        for group_name, returns_list in group_returns.items():
            if len(returns_list) > 0:
                returns = [r["return"] for r in returns_list]
                cumulative = np.cumprod([1 + r for r in returns]) - 1
                quantile_cumulative[group_name] = float(cumulative[-1])
            else:
                quantile_cumulative[group_name] = 0

        # 多空收益统计
        if len(long_short_returns) > 0:
            ls_returns = [r["return"] for r in long_short_returns]
            ls_cumulative = np.cumprod([1 + r for r in ls_returns]) - 1
            ls_cumulative_final = float(ls_cumulative[-1])
            ls_mean = float(np.mean(ls_returns))
            ls_std = float(np.std(ls_returns))
            ls_sharpe = ls_mean / ls_std if ls_std > 0 else 0
        else:
            ls_cumulative_final = 0
            ls_mean = 0
            ls_std = 0
            ls_sharpe = 0

        return {
            "quantile_returns": group_returns,
            "long_short_returns": long_short_returns,
            "quantile_cumulative": quantile_cumulative,
            "long_short_cumulative": ls_cumulative_final,
            "long_short_mean": ls_mean,
            "long_short_std": ls_std,
            "long_short_sharpe": ls_sharpe
        }


def calculate_forward_returns(
    price_df: pd.DataFrame,
    periods: int = 1
) -> pd.DataFrame:
    """
    计算前瞻收益

    Args:
        price_df: 价格 DataFrame，索引为日期，列为股票代码
        periods: 前瞻期数（默认 1，即下一期）

    Returns:
        pd.DataFrame: 前瞻收益
    """
    # 计算收益率
    returns = price_df.pct_change(periods).shift(-periods)
    return returns


def prepare_factor_data(
    stock_data: Dict[str, pd.DataFrame],
    factor_id: str,
    factor_params: Dict[str, Any]
) -> pd.DataFrame:
    """
    准备因子数据

    Args:
        stock_data: 股票数据字典 {ts_code: DataFrame}
        factor_id: 因子 ID
        factor_params: 因子参数

    Returns:
        pd.DataFrame: 因子值 DataFrame
    """
    from .base import get_factor

    factor = get_factor(factor_id, **factor_params)
    if not factor:
        return pd.DataFrame()

    factor_data = {}

    for ts_code, data in stock_data.items():
        factor_values = factor.calculate(data)
        factor_data[ts_code] = factor_values

    # 合并为 DataFrame
    factor_df = pd.DataFrame(factor_data)
    return factor_df
