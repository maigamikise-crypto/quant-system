# -*- coding: utf-8 -*-
"""
Tushare数据源客户端
"""
import time
from datetime import date, datetime, timedelta
from typing import Optional, List
import pandas as pd
import tushare as ts

from pyquant.config import get_config


class TushareClient:
    """Tushare Pro API封装"""

    def __init__(self, token: Optional[str] = None):
        """
        初始化Tushare客户端

        Args:
            token: Tushare Token，不传则从配置读取
        """
        if token:
            self.token = token
        else:
            self.token = get_config().tushare.token

        if not self.token:
            raise ValueError("Tushare Token未配置，请在配置文件或环境变量中设置")

        ts.set_token(self.token)
        self.pro = ts.pro_api()

    def _retry_request(self, func, max_retries: int = 3, delay: float = 1.0, **kwargs):
        """
        带重试的请求

        Args:
            func: 调用的函数
            max_retries: 最大重试次数
            delay: 重试间隔(秒)
            **kwargs: 传递给函数的参数
        """
        last_error = None
        for i in range(max_retries):
            try:
                return func(**kwargs)
            except Exception as e:
                last_error = e
                if i < max_retries - 1:
                    time.sleep(delay * (i + 1))  # 递增延迟
        raise last_error

    def get_stock_basic(self, list_status: str = "L") -> pd.DataFrame:
        """
        获取股票基础信息

        Args:
            list_status: 上市状态 L上市 D退市 P暂停上市

        Returns:
            包含股票基础信息的DataFrame
        """
        df = self._retry_request(
            self.pro.stock_basic,
            exchange="",
            list_status=list_status,
            fields="ts_code,symbol,name,area,industry,market,list_date,delist_date,is_hs",
        )
        return df

    def get_daily_kline(
        self,
        ts_code: Optional[str] = None,
        trade_date: Optional[date] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> pd.DataFrame:
        """
        获取日K线数据

        Args:
            ts_code: 股票代码(如 000001.SZ)，不传则获取全部
            trade_date: 交易日期
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            K线数据DataFrame
        """
        params = {}
        if ts_code:
            params["ts_code"] = ts_code
        if trade_date:
            params["trade_date"] = trade_date.strftime("%Y%m%d")
        if start_date:
            params["start_date"] = start_date.strftime("%Y%m%d")
        if end_date:
            params["end_date"] = end_date.strftime("%Y%m%d")

        df = self._retry_request(
            self.pro.daily,
            **params,
            fields="ts_code,trade_date,open,high,low,close,pre_close,volume,amount,pct_chg",
        )
        return df

    def get_adj_factor(
        self,
        ts_code: Optional[str] = None,
        trade_date: Optional[date] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> pd.DataFrame:
        """
        获取复权因子

        Args:
            ts_code: 股票代码
            trade_date: 交易日期
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            复权因子DataFrame
        """
        params = {}
        if ts_code:
            params["ts_code"] = ts_code
        if trade_date:
            params["trade_date"] = trade_date.strftime("%Y%m%d")
        if start_date:
            params["start_date"] = start_date.strftime("%Y%m%d")
        if end_date:
            params["end_date"] = end_date.strftime("%Y%m%d")

        df = self._retry_request(self.pro.adj_factor, **params)
        return df

    def get_trade_calendar(
        self,
        exchange: str = "SSE",
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> pd.DataFrame:
        """
        获取交易日历

        Args:
            exchange: 交易所 SSE上交所 SZSE深交所
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            交易日历DataFrame
        """
        params = {"exchange": exchange}
        if start_date:
            params["start_date"] = start_date.strftime("%Y%m%d")
        if end_date:
            params["end_date"] = end_date.strftime("%Y%m%d")

        df = self._retry_request(self.pro.trade_cal, **params)
        return df

    def get_last_trade_date(self, exchange: str = "SSE") -> date:
        """
        获取最近的交易日

        Args:
            exchange: 交易所

        Returns:
            最近的交易日期
        """
        today = date.today()
        df = self.get_trade_calendar(
            exchange=exchange,
            start_date=today - timedelta(days=30),
            end_date=today,
        )
        # 筛选交易日且小于等于今天
        trade_dates = df[(df["is_open"] == "1") & (df["cal_date"] <= today.strftime("%Y%m%d"))]
        if trade_dates.empty:
            return today
        return datetime.strptime(trade_dates.iloc[-1]["cal_date"], "%Y%m%d").date()

    def is_trade_date(self, check_date: date, exchange: str = "SSE") -> bool:
        """
        判断是否为交易日

        Args:
            check_date: 待检查日期
            exchange: 交易所

        Returns:
            是否为交易日
        """
        df = self.get_trade_calendar(
            exchange=exchange,
            start_date=check_date,
            end_date=check_date,
        )
        if df.empty:
            return False
        return df.iloc[0]["is_open"] == "1"