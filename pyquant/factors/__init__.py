"""
因子研究模块

提供因子计算、IC/IR 分析、相关性分析和单因子回测功能
"""

from .base import (
    Factor,
    MomentumFactor,
    VolatilityFactor,
    VolumeFactor,
    TurnoverFactor,
    RSIFactor,
    MACDFactor,
    MeanReversionFactor,
    get_factor,
    get_all_factors,
    calculate_factor_for_stocks,
    FACTOR_REGISTRY
)

from .ic_analysis import (
    ICAnalyzer,
    calculate_forward_returns,
    prepare_factor_data
)

from .correlation import (
    FactorCorrelation,
    prepare_multi_factor_data
)

from .backtest import (
    SingleFactorBacktest,
    run_single_factor_backtest
)

__all__ = [
    # 基类
    "Factor",
    # 因子实现
    "MomentumFactor",
    "VolatilityFactor",
    "VolumeFactor",
    "TurnoverFactor",
    "RSIFactor",
    "MACDFactor",
    "MeanReversionFactor",
    # 工具函数
    "get_factor",
    "get_all_factors",
    "calculate_factor_for_stocks",
    "FACTOR_REGISTRY",
    # IC分析
    "ICAnalyzer",
    "calculate_forward_returns",
    "prepare_factor_data",
    # 相关性分析
    "FactorCorrelation",
    "prepare_multi_factor_data",
    # 回测
    "SingleFactorBacktest",
    "run_single_factor_backtest",
]
