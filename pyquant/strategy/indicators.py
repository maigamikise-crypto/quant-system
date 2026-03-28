# -*- coding: utf-8 -*-
"""
技术指标计算模块
"""
from typing import Tuple, Dict
import pandas as pd
import numpy as np


def moving_average(data: pd.Series, period: int) -> pd.Series:
    """
    简单移动平均线 (MA)

    Args:
        data: 价格序列
        period: 周期

    Returns:
        MA序列
    """
    return data.rolling(window=period).mean()


def exponential_moving_average(data: pd.Series, period: int) -> pd.Series:
    """
    指数移动平均线 (EMA)

    Args:
        data: 价格序列
        period: 周期

    Returns:
        EMA序列
    """
    return data.ewm(span=period, adjust=False).mean()


def macd(
    data: pd.Series,
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9,
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    MACD指标

    Args:
        data: 价格序列
        fast_period: 快线周期
        slow_period: 慢线周期
        signal_period: 信号线周期

    Returns:
        (DIF, DEA, MACD柱) 元组
    """
    ema_fast = exponential_moving_average(data, fast_period)
    ema_slow = exponential_moving_average(data, slow_period)
    dif = ema_fast - ema_slow
    dea = exponential_moving_average(dif, signal_period)
    macd_hist = (dif - dea) * 2

    return dif, dea, macd_hist


def rsi(data: pd.Series, period: int = 14) -> pd.Series:
    """
    相对强弱指标 (RSI)

    Args:
        data: 价格序列
        period: 周期

    Returns:
        RSI序列
    """
    delta = data.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)

    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    rs = avg_gain / avg_loss
    rsi_value = 100 - (100 / (1 + rs))

    return rsi_value


def kdj(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    n: int = 9,
    m1: int = 3,
    m2: int = 3,
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    KDJ指标

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        n: RSV周期
        m1: K值平滑周期
        m2: D值平滑周期

    Returns:
        (K, D, J) 元组
    """
    low_n = low.rolling(window=n).min()
    high_n = high.rolling(window=n).max()

    rsv = (close - low_n) / (high_n - low_n) * 100
    rsv = rsv.fillna(50)

    k = rsv.ewm(span=m1, adjust=False).mean()
    d = k.ewm(span=m2, adjust=False).mean()
    j = 3 * k - 2 * d

    return k, d, j


def bollinger_bands(
    data: pd.Series,
    period: int = 20,
    std_dev: float = 2.0,
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    布林带指标

    Args:
        data: 价格序列
        period: 周期
        std_dev: 标准差倍数

    Returns:
        (上轨, 中轨, 下轨) 元组
    """
    middle = moving_average(data, period)
    std = data.rolling(window=period).std()

    upper = middle + std_dev * std
    lower = middle - std_dev * std

    return upper, middle, lower


def atr(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14,
) -> pd.Series:
    """
    平均真实波幅 (ATR)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        period: 周期

    Returns:
        ATR序列
    """
    prev_close = close.shift(1)

    tr1 = high - low
    tr2 = abs(high - prev_close)
    tr3 = abs(low - prev_close)

    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr_value = true_range.rolling(window=period).mean()

    return atr_value


def obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    """
    能量潮指标 (OBV)

    Args:
        close: 收盘价序列
        volume: 成交量序列

    Returns:
        OBV序列
    """
    direction = np.where(close > close.shift(1), 1,
                         np.where(close < close.shift(1), -1, 0))
    return (volume * direction).cumsum()


def williams_r(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14,
) -> pd.Series:
    """
    威廉指标 (Williams %R)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        period: 周期

    Returns:
        Williams %R序列
    """
    high_n = high.rolling(window=period).max()
    low_n = low.rolling(window=period).min()

    wr = (high_n - close) / (high_n - low_n) * -100

    return wr


def cci(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 20,
) -> pd.Series:
    """
    顺势指标 (CCI)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        period: 周期

    Returns:
        CCI序列
    """
    tp = (high + low + close) / 3
    ma = tp.rolling(window=period).mean()
    md = tp.rolling(window=period).apply(lambda x: np.abs(x - x.mean()).mean())

    cci_value = (tp - ma) / (0.015 * md)

    return cci_value


# ============= 成交量相关指标 =============

def vma(volume: pd.Series, period: int = 5) -> pd.Series:
    """
    成交量移动平均 (VMA)

    Args:
        volume: 成交量序列
        period: 周期

    Returns:
        VMA 序列
    """
    return volume.rolling(window=period).mean()


def vol_ratio(volume: pd.Series, period: int = 5) -> pd.Series:
    """
    量比指标 (Volume Ratio)

    Args:
        volume: 成交量序列
        period: 比较周期

    Returns:
        量比序列
    """
    ma = volume.rolling(window=period).mean()
    return volume / ma


def obv_ma(obv: pd.Series, period: int = 5) -> pd.Series:
    """
    OBV 移动平均

    Args:
        obv: OBV 序列
        period: 周期

    Returns:
        OBV_MA 序列
    """
    return obv.rolling(window=period).mean()


def mfi(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    volume: pd.Series,
    period: int = 14,
) -> pd.Series:
    """
    资金流量指标 (Money Flow Index)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        volume: 成交量序列
        period: 周期

    Returns:
        MFI 序列
    """
    tp = (high + low + close) / 3
    mfr = tp * volume

    direction = np.where(close > close.shift(1), 1,
                         np.where(close < close.shift(1), -1, 0))
    positive_flow = mfr.where(direction > 0, 0)
    negative_flow = mfr.where(direction < 0, 0)

    positive_mf = positive_flow.rolling(window=period).sum()
    negative_mf = negative_flow.rolling(window=period).sum()

    mf_ratio = positive_mf / negative_mf
    mfi_value = 100 - (100 / (1 + mf_ratio))

    return mfi_value


def vwap(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    volume: pd.Series,
) -> pd.Series:
    """
    成交量加权平均价 (VWAP)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        volume: 成交量序列

    Returns:
        VWAP 序列
    """
    tp = (high + low + close) / 3
    return (tp * volume).cumsum() / volume.cumsum()


def cmf(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    volume: pd.Series,
    period: int = 20,
) -> pd.Series:
    """
    资金流量指标 (Chaikin Money Flow)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        volume: 成交量序列
        period: 周期

    Returns:
        CMF 序列
    """
    clv = ((close - low) - (high - close)) / (high - low)
    clv = clv.replace([np.inf, -np.inf], np.nan).fillna(0)
    money_flow = clv * volume
    return money_flow.rolling(window=period).sum() / volume.rolling(window=period).sum()


# ============= 趋势类指标 =============

def adx(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14,
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    平均趋向指标 (ADX)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        period: 周期

    Returns:
        (ADX, +DI, -DI) 元组
    """
    plus_dm = high.diff()
    minus_dm = low.diff().abs() * -1

    plus_dm = plus_dm.where((plus_dm > 0) & (plus_dm > minus_dm), 0)
    minus_dm = minus_dm.where((minus_dm < 0) & (minus_dm.abs() > plus_dm), 0)
    minus_dm = minus_dm.abs()

    tr1 = high - low
    tr2 = abs(high - close.shift(1))
    tr3 = abs(low - close.shift(1))
    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    tr_smooth = true_range.rolling(window=period).sum()
    plus_di = 100 * (plus_dm.rolling(window=period).sum() / tr_smooth)
    minus_di = 100 * (minus_dm.rolling(window=period).sum() / tr_smooth)

    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
    adx_value = dx.ewm(span=period, adjust=False).mean()

    return adx_value, plus_di, minus_di


def dmi(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14,
) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    动向指标 (Directional Movement Index)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        period: 周期

    Returns:
        (PDI, MDI, ADX, ADXR) 元组
    """
    adx_value, plus_di, minus_di = adx(high, low, close, period)
    adxr = (adx_value + adx_value.shift(period - 2)) / 2
    return plus_di, minus_di, adx_value, adxr


def parabolic_sar(
    high: pd.Series,
    low: pd.Series,
    af_start: float = 0.02,
    af_step: float = 0.02,
    af_max: float = 0.2,
) -> pd.Series:
    """
    抛物线转向指标 (Parabolic SAR)

    Args:
        high: 最高价序列
        low: 最低价序列
        af_start: 起始加速因子
        af_step: 加速因子步长
        af_max: 最大加速因子

    Returns:
        SAR 序列
    """
    sar = []
    trend = 1  # 1=上涨，-1=下跌
    ep = high.iloc[0]
    af = af_start

    for i in range(len(high)):
        if i == 0:
            sar.append(low.iloc[0])
            continue

        prev_sar = sar[-1]
        current_sar = prev_sar + af * (ep - prev_sar)

        if trend == 1:
            if low.iloc[i] < current_sar:
                trend = -1
                current_sar = ep
                ep = low.iloc[i]
                af = af_start
            else:
                if high.iloc[i] > ep:
                    ep = high.iloc[i]
                    af = min(af + af_step, af_max)
        else:
            if high.iloc[i] > current_sar:
                trend = 1
                current_sar = ep
                ep = high.iloc[i]
                af = af_start
            else:
                if low.iloc[i] < ep:
                    ep = low.iloc[i]
                    af = min(af + af_step, af_max)

        sar.append(current_sar)

    return pd.Series(sar, index=high.index)


def aroon(high: pd.Series, low: pd.Series, period: int = 25) -> Tuple[pd.Series, pd.Series]:
    """
    阿隆指标 (Aroon)

    Args:
        high: 最高价序列
        low: 最低价序列
        period: 周期

    Returns:
        (Aroon Up, Aroon Down) 元组
    """
    aroon_up = high.rolling(window=period + 1).apply(
        lambda x: 100 * (period - (period - x.argmax())) / period
    )
    aroon_down = low.rolling(window=period + 1).apply(
        lambda x: 100 * (period - (period - x.argmin())) / period
    )
    return aroon_up, aroon_down


def supertrend(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 10,
    multiplier: float = 3.0,
) -> Tuple[pd.Series, pd.Series]:
    """
    超级趋势指标 (SuperTrend)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        period: ATR 周期
        multiplier: 乘数

    Returns:
        (SuperTrend 值，趋势方向) 元组，1=上涨，-1=下跌
    """
    atr_value = atr(high, low, close, period)
    hl2 = (high + low) / 2

    upper_band = hl2 + multiplier * atr_value
    lower_band = hl2 - multiplier * atr_value

    st = pd.Series(index=close.index)
    trend = pd.Series(index=close.index)

    for i in range(len(close)):
        if i == 0:
            st.iloc[i] = upper_band.iloc[i]
            trend.iloc[i] = 1
            continue

        if close.iloc[i] > st.iloc[i - 1]:
            st.iloc[i] = lower_band.iloc[i]
            trend.iloc[i] = 1
        else:
            st.iloc[i] = upper_band.iloc[i]
            trend.iloc[i] = -1

    return st, trend


def ichimoku(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    tenkan_period: int = 9,
    kijun_period: int = 26,
    senkou_b_period: int = 52,
    displacement: int = 26,
) -> Dict[str, pd.Series]:
    """
    一目均衡表 (Ichimoku Cloud)

    Args:
        high: 最高价序列
        low: 最低价序列
        close: 收盘价序列
        tenkan_period: 转换线周期
        kijun_period: 基准线周期
        senkou_b_period: 先行线 B 周期
        displacement: 位移周期

    Returns:
        包含各条线的字典：tenkan, kijun, senkou_a, senkou_b, chikou
    """
    tenkan = (high.rolling(tenkan_period).max() + low.rolling(tenkan_period).min()) / 2
    kijun = (high.rolling(kijun_period).max() + low.rolling(kijun_period).min()) / 2
    senkou_a = ((tenkan + kijun) / 2).shift(displacement)
    senkou_b = ((high.rolling(senkou_b_period).max() + low.rolling(senkou_b_period).min()) / 2).shift(displacement)
    chikou = close.shift(-displacement)

    return {
        'tenkan': tenkan,
        'kijun': kijun,
        'senkou_a': senkou_a,
        'senkou_b': senkou_b,
        'chikou': chikou,
    }