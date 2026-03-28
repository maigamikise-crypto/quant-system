"""
因子相关性分析模块
"""
from typing import Dict, List, Tuple, Any
import pandas as pd
import numpy as np


class FactorCorrelation:
    """因子相关性分析"""

    def __init__(self):
        self.correlation_matrix: Optional[pd.DataFrame] = None

    def calculate_correlation_matrix(
        self,
        factors_df: pd.DataFrame,
        method: str = "pearson"
    ) -> pd.DataFrame:
        """
        计算因子相关性矩阵

        Args:
            factors_df: DataFrame，列为不同因子，行为日期
            method: 相关系数方法，"pearson" 或 "spearman"

        Returns:
            pd.DataFrame: 相关性矩阵
        """
        if len(factors_df) == 0:
            return pd.DataFrame()

        # 计算相关性矩阵
        corr_matrix = factors_df.corr(method=method)
        self.correlation_matrix = corr_matrix
        return corr_matrix

    def get_high_correlation_pairs(
        self,
        threshold: float = 0.7,
        exclude_self: bool = True
    ) -> List[Dict[str, Any]]:
        """
        获取高相关性因子对

        Args:
            threshold: 相关性阈值（绝对值大于此值）
            exclude_self: 是否排除自身相关性

        Returns:
            List[Dict]: 高相关性因子对列表
        """
        if self.correlation_matrix is None:
            return []

        high_corr_pairs = []

        factors = self.correlation_matrix.columns.tolist()

        for i, factor1 in enumerate(factors):
            for j, factor2 in enumerate(factors):
                if exclude_self and i >= j:
                    continue

                corr = self.correlation_matrix.loc[factor1, factor2]
                abs_corr = abs(corr)

                if abs_corr >= threshold:
                    high_corr_pairs.append({
                        "factor1": factor1,
                        "factor2": factor2,
                        "correlation": float(corr),
                        "abs_correlation": float(abs_corr)
                    })

        # 按相关性绝对值排序
        high_corr_pairs.sort(key=lambda x: x["abs_correlation"], reverse=True)

        return high_corr_pairs

    def get_correlation_heatmap_data(
        self,
        factors: List[str] = None
    ) -> Dict[str, Any]:
        """
        获取相关性热力图数据

        Args:
            factors: 要包含的因子列表，None 表示全部

        Returns:
            Dict: 热力图数据
        """
        if self.correlation_matrix is None:
            return {"factors": [], "matrix": []}

        matrix = self.correlation_matrix

        if factors is not None:
            matrix = matrix.loc[factors, factors]

        factor_names = matrix.columns.tolist()

        # 转换为前端可用的格式
        heatmap_data = []
        for i, factor1 in enumerate(factor_names):
            for j, factor2 in enumerate(factor_names):
                heatmap_data.append({
                    "factor1": factor1,
                    "factor2": factor2,
                    "correlation": float(matrix.loc[factor1, factor2]),
                    "x": j,
                    "y": i
                })

        return {
            "factors": factor_names,
            "matrix": heatmap_data
        }

    def calculate_cross_sectional_correlation(
        self,
        factor1_series: pd.Series,
        factor2_series: pd.Series
    ) -> float:
        """
        计算两个因子在截面上的相关性

        Args:
            factor1_series: 因子 1 的截面数据
            factor2_series: 因子 2 的截面数据

        Returns:
            float: 相关系数
        """
        # 合并数据
        data = pd.DataFrame({
            'factor1': factor1_series,
            'factor2': factor2_series
        }).dropna()

        if len(data) < 3:
            return np.nan

        corr = data['factor1'].corr(data['factor2'])
        return corr

    def calculate_time_series_correlation(
        self,
        factor1_series: pd.Series,
        factor2_series: pd.Series
    ) -> float:
        """
        计算两个因子在时间序列上的相关性

        Args:
            factor1_series: 因子 1 的时间序列
            factor2_series: 因子 2 的时间序列

        Returns:
            float: 相关系数
        """
        # 对齐数据
        aligned_data = pd.DataFrame({
            'factor1': factor1_series,
            'factor2': factor2_series
        }).dropna()

        if len(aligned_data) < 3:
            return np.nan

        corr = aligned_data['factor1'].corr(aligned_data['factor2'])
        return corr

    def get_factor_clustering(
        self,
        n_clusters: int = 3
    ) -> Dict[str, List[str]]:
        """
        对因子进行聚类（基于相关性）

        简化实现，不依赖 sklearn

        Args:
            n_clusters: 聚类数量

        Returns:
            Dict: 聚类结果
        """
        if self.correlation_matrix is None:
            return {}

        # 简单实现：按相关性分组
        factor_names = self.correlation_matrix.columns.tolist()
        clusters: Dict[str, List[str]] = {}

        # 根据相关性阈值分组
        used_factors = set()
        cluster_id = 0

        for i, factor1 in enumerate(factor_names):
            if factor1 in used_factors:
                continue

            cluster_name = f"Cluster_{cluster_id + 1}"
            clusters[cluster_name] = [factor1]
            used_factors.add(factor1)

            for j, factor2 in enumerate(factor_names[i + 1:], i + 1):
                if factor2 in used_factors:
                    continue

                corr = abs(self.correlation_matrix.loc[factor1, factor2])
                if corr >= 0.7:  # 高相关性阈值
                    clusters[cluster_name].append(factor2)
                    used_factors.add(factor2)

            cluster_id += 1

        return clusters


def prepare_multi_factor_data(
    stock_data: Dict[str, pd.DataFrame],
    factor_configs: List[Dict[str, Any]]
) -> pd.DataFrame:
    """
    准备多因子数据

    Args:
        stock_data: 股票数据字典
        factor_configs: 因子配置列表 [{"id": str, "params": dict}]

    Returns:
        pd.DataFrame: 多因子数据
    """
    from .base import get_factor

    all_factor_data = {}

    for config in factor_configs:
        factor_id = config["id"]
        factor_params = config.get("params", {})
        factor_name = config.get("name", factor_id)

        factor = get_factor(factor_id, **factor_params)
        if not factor:
            continue

        # 计算每只股票的因子值
        factor_series_list = []

        for ts_code, data in stock_data.items():
            factor_values = factor.calculate(data)
            factor_series_list.append(factor_values.rename(ts_code))

        # 合并为 DataFrame
        if factor_series_list:
            factor_df = pd.concat(factor_series_list, axis=1).mean(axis=1)
            all_factor_data[factor_name] = factor_df

    if not all_factor_data:
        return pd.DataFrame()

    result = pd.DataFrame(all_factor_data)
    return result
