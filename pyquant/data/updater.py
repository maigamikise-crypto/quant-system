# -*- coding: utf-8 -*-
"""
数据更新器
"""
from datetime import date, datetime, timedelta
from typing import Optional, List
import pandas as pd
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert

from .database import get_engine, session_scope
from .models import StockBasic, DailyKline, AdjFactor, TradeCalendar
from .tushare_client import TushareClient


class DataUpdater:
    """数据更新器，负责定时更新数据库中的数据"""

    def __init__(self, tushare_token: Optional[str] = None):
        """
        初始化数据更新器

        Args:
            tushare_token: Tushare Token
        """
        self.client = TushareClient(tushare_token)
        self.engine = get_engine()

    def update_stock_basic(self, list_status: str = "L") -> int:
        """
        更新股票基础信息

        Args:
            list_status: 上市状态

        Returns:
            更新的记录数
        """
        print(f"开始更新股票基础信息 (list_status={list_status})...")
        df = self.client.get_stock_basic(list_status=list_status)

        if df.empty:
            print("未获取到数据")
            return 0

        # 转换数据类型
        df = df.where(pd.notna(df), None)

        with session_scope() as session:
            # 使用upsert
            for _, row in df.iterrows():
                stmt = insert(StockBasic).values(
                    ts_code=row["ts_code"],
                    symbol=row["symbol"],
                    name=row["name"],
                    area=row["area"],
                    industry=row["industry"],
                    market=row["market"],
                    list_date=self._parse_date(row["list_date"]),
                    delist_date=self._parse_date(row["delist_date"]),
                    is_hs=row["is_hs"],
                )
                stmt = stmt.on_conflict_do_update(
                    index_elements=["ts_code"],
                    set_=dict(
                        symbol=stmt.excluded.symbol,
                        name=stmt.excluded.name,
                        area=stmt.excluded.area,
                        industry=stmt.excluded.industry,
                        market=stmt.excluded.market,
                        list_date=stmt.excluded.list_date,
                        delist_date=stmt.excluded.delist_date,
                        is_hs=stmt.excluded.is_hs,
                        updated_at=datetime.now(),
                    ),
                )
                session.execute(stmt)

        print(f"更新完成，共 {len(df)} 条记录")
        return len(df)

    def update_trade_calendar(
        self,
        exchange: str = "SSE",
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> int:
        """
        更新交易日历

        Args:
            exchange: 交易所
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            更新的记录数
        """
        if start_date is None:
            start_date = date.today() - timedelta(days=365)
        if end_date is None:
            end_date = date.today() + timedelta(days=365)

        print(f"开始更新交易日历 ({exchange} {start_date} - {end_date})...")
        df = self.client.get_trade_calendar(
            exchange=exchange,
            start_date=start_date,
            end_date=end_date,
        )

        if df.empty:
            print("未获取到数据")
            return 0

        with session_scope() as session:
            for _, row in df.iterrows():
                stmt = insert(TradeCalendar).values(
                    exchange=row["exchange"],
                    cal_date=datetime.strptime(row["cal_date"], "%Y%m%d").date(),
                    is_open=int(row["is_open"]),
                    pretrade_date=self._parse_date(row.get("pretrade_date")),
                )
                stmt = stmt.on_conflict_do_update(
                    constraint="uq_cal_exchange_date",
                    set_=dict(
                        is_open=stmt.excluded.is_open,
                        pretrade_date=stmt.excluded.pretrade_date,
                        updated_at=datetime.now(),
                    ),
                )
                session.execute(stmt)

        print(f"更新完成，共 {len(df)} 条记录")
        return len(df)

    def update_daily_kline(
        self,
        ts_code: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        batch_size: int = 50,
    ) -> int:
        """
        更新日K线数据

        Args:
            ts_code: 股票代码，不传则更新全部
            start_date: 开始日期
            end_date: 结束日期
            batch_size: 批量大小

        Returns:
            更新的记录数
        """
        print(f"开始更新日K线数据...")

        if ts_code:
            codes = [ts_code]
        else:
            # 获取所有上市股票
            with session_scope() as session:
                from sqlalchemy import select
                stmt = select(StockBasic.ts_code)
                codes = [row[0] for row in session.execute(stmt)]

        total_count = 0
        for i in range(0, len(codes), batch_size):
            batch = codes[i : i + batch_size]
            for code in batch:
                try:
                    df = self.client.get_daily_kline(
                        ts_code=code,
                        start_date=start_date,
                        end_date=end_date,
                    )
                    if df.empty:
                        continue

                    self._save_kline_data(df)
                    total_count += len(df)
                    print(f"[{i + 1}/{len(codes)}] {code}: 更新 {len(df)} 条记录")
                except Exception as e:
                    print(f"[{i + 1}/{len(codes)}] {code}: 更新失败 - {e}")

        print(f"日K线更新完成，共更新 {total_count} 条记录")
        return total_count

    def update_adj_factor(
        self,
        ts_code: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> int:
        """
        更新复权因子

        Args:
            ts_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            更新的记录数
        """
        print(f"开始更新复权因子...")

        df = self.client.get_adj_factor(
            ts_code=ts_code,
            start_date=start_date,
            end_date=end_date,
        )

        if df.empty:
            print("未获取到数据")
            return 0

        with session_scope() as session:
            for _, row in df.iterrows():
                stmt = insert(AdjFactor).values(
                    ts_code=row["ts_code"],
                    trade_date=datetime.strptime(row["trade_date"], "%Y%m%d").date(),
                    adj_factor=row["adj_factor"],
                )
                stmt = stmt.on_conflict_do_update(
                    constraint="uq_adj_code_date",
                    set_=dict(
                        adj_factor=stmt.excluded.adj_factor,
                        updated_at=datetime.now(),
                    ),
                )
                session.execute(stmt)

        print(f"更新完成，共 {len(df)} 条记录")
        return len(df)

    def _save_kline_data(self, df: pd.DataFrame) -> None:
        """保存K线数据"""
        df = df.where(pd.notna(df), None)

        with session_scope() as session:
            for _, row in df.iterrows():
                stmt = insert(DailyKline).values(
                    ts_code=row["ts_code"],
                    trade_date=datetime.strptime(row["trade_date"], "%Y%m%d").date(),
                    open=row["open"],
                    high=row["high"],
                    low=row["low"],
                    close=row["close"],
                    pre_close=row["pre_close"],
                    volume=row["volume"],
                    amount=row["amount"],
                    pct_chg=row["pct_chg"],
                )
                stmt = stmt.on_conflict_do_update(
                    constraint="uq_kline_code_date",
                    set_=dict(
                        open=stmt.excluded.open,
                        high=stmt.excluded.high,
                        low=stmt.excluded.low,
                        close=stmt.excluded.close,
                        pre_close=stmt.excluded.pre_close,
                        volume=stmt.excluded.volume,
                        amount=stmt.excluded.amount,
                        pct_chg=stmt.excluded.pct_chg,
                        updated_at=datetime.now(),
                    ),
                )
                session.execute(stmt)

    def _parse_date(self, date_str: Optional[str]) -> Optional[date]:
        """解析日期字符串"""
        if not date_str or pd.isna(date_str):
            return None
        try:
            return datetime.strptime(str(date_str), "%Y%m%d").date()
        except ValueError:
            return None

    def daily_update(self) -> dict:
        """
        每日数据更新任务

        Returns:
            更新结果统计
        """
        print(f"\n{'='*50}")
        print(f"开始每日数据更新: {datetime.now()}")
        print(f"{'='*50}\n")

        results = {}

        # 1. 更新交易日历
        results["trade_calendar"] = self.update_trade_calendar()

        # 2. 更新股票基础信息
        results["stock_basic"] = self.update_stock_basic()

        # 3. 更新日K线（最近30天）
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        results["daily_kline"] = self.update_daily_kline(
            start_date=start_date, end_date=end_date
        )

        print(f"\n{'='*50}")
        print(f"每日数据更新完成: {datetime.now()}")
        print(f"更新统计: {results}")
        print(f"{'='*50}\n")

        return results