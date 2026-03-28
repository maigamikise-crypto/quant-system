# -*- coding: utf-8 -*-
"""
Stock service layer
"""
from datetime import date
from typing import Optional, List, Tuple
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pyquant.data.models import StockBasic, DailyKline
from backend.schemas.stock import StockBasicResponse, KlineResponse


class StockService:
    """股票数据服务"""

    def __init__(self, session: Session):
        self.session = session

    def get_stock_list(
        self,
        page: int = 1,
        page_size: int = 20,
        keyword: Optional[str] = None,
        market: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> Tuple[List[StockBasic], int]:
        """
        获取股票列表

        Args:
            page: 页码
            page_size: 每页数量
            keyword: 搜索关键词
            market: 市场类型
            industry: 行业

        Returns:
            (股票列表, 总数)
        """
        query = select(StockBasic)

        # 搜索条件
        if keyword:
            query = query.where(
                or_(
                    StockBasic.ts_code.ilike(f"%{keyword}%"),
                    StockBasic.name.ilike(f"%{keyword}%"),
                    StockBasic.symbol.ilike(f"%{keyword}%"),
                )
            )

        if market:
            query = query.where(StockBasic.market == market)

        if industry:
            query = query.where(StockBasic.industry == industry)

        # 统计总数
        count_query = select(func.count()).select_from(query.subquery())
        total = self.session.execute(count_query).scalar()

        # 分页
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        result = self.session.execute(query)
        stocks = result.scalars().all()

        return stocks, total

    def get_stock_by_code(self, ts_code: str) -> Optional[StockBasic]:
        """
        根据代码获取股票信息

        Args:
            ts_code: 股票代码

        Returns:
            股票信息
        """
        query = select(StockBasic).where(StockBasic.ts_code == ts_code)
        result = self.session.execute(query)
        return result.scalar_one_or_none()

    def get_kline_data(
        self,
        ts_code: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[DailyKline]:
        """
        获取K线数据

        Args:
            ts_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            K线数据列表
        """
        query = select(DailyKline).where(DailyKline.ts_code == ts_code)

        if start_date:
            query = query.where(DailyKline.trade_date >= start_date)

        if end_date:
            query = query.where(DailyKline.trade_date <= end_date)

        query = query.order_by(DailyKline.trade_date)

        result = self.session.execute(query)
        return result.scalars().all()

    def search_stocks(self, keyword: str, limit: int = 10) -> List[StockBasic]:
        """
        搜索股票

        Args:
            keyword: 搜索关键词
            limit: 返回数量限制

        Returns:
            股票列表
        """
        query = select(StockBasic).where(
            or_(
                StockBasic.ts_code.ilike(f"%{keyword}%"),
                StockBasic.name.ilike(f"%{keyword}%"),
                StockBasic.symbol.ilike(f"%{keyword}%"),
            )
        ).limit(limit)

        result = self.session.execute(query)
        return result.scalars().all()

    def get_market_list(self) -> List[str]:
        """获取市场类型列表"""
        query = select(StockBasic.market).distinct()
        result = self.session.execute(query)
        return [r[0] for r in result.all() if r[0]]

    def get_industry_list(self) -> List[str]:
        """获取行业列表"""
        query = select(StockBasic.industry).distinct()
        result = self.session.execute(query)
        return [r[0] for r in result.all() if r[0]]

    def get_latest_quote(self, ts_code: str) -> Optional[dict]:
        """
        获取股票最新行情（最近的日线数据）

        Args:
            ts_code: 股票代码

        Returns:
            行情数据字典
        """
        from sqlalchemy import desc

        # 获取股票基本信息
        stock = self.get_stock_by_code(ts_code)
        if not stock:
            return None

        # 获取最新的K线数据
        query = select(DailyKline).where(
            DailyKline.ts_code == ts_code
        ).order_by(desc(DailyKline.trade_date)).limit(1)

        result = self.session.execute(query)
        kline = result.scalar_one_or_none()

        if not kline:
            return {
                "ts_code": ts_code,
                "name": stock.name,
                "price": None,
                "change": None,
                "pct_chg": None,
                "volume": None,
                "amount": None,
                "high": None,
                "low": None,
                "open": None,
                "pre_close": None,
                "trade_date": None,
            }

        # 计算涨跌额
        change = None
        if kline.close and kline.pre_close:
            change = kline.close - kline.pre_close

        return {
            "ts_code": ts_code,
            "name": stock.name,
            "price": float(kline.close) if kline.close else None,
            "change": float(change) if change else None,
            "pct_chg": float(kline.pct_chg) if kline.pct_chg else None,
            "volume": float(kline.volume) if kline.volume else None,
            "amount": float(kline.amount) if kline.amount else None,
            "high": float(kline.high) if kline.high else None,
            "low": float(kline.low) if kline.low else None,
            "open": float(kline.open) if kline.open else None,
            "pre_close": float(kline.pre_close) if kline.pre_close else None,
            "trade_date": str(kline.trade_date),
        }

    def get_latest_quotes(self, ts_codes: List[str]) -> List[dict]:
        """
        批量获取多只股票的最新行情

        Args:
            ts_codes: 股票代码列表

        Returns:
            行情数据列表
        """
        results = []
        for ts_code in ts_codes:
            quote = self.get_latest_quote(ts_code)
            if quote:
                results.append(quote)
        return results