# -*- coding: utf-8 -*-
"""
数据管理服务层
"""
from datetime import date, datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple
from sqlalchemy import select, func, and_, desc, asc
from sqlalchemy.orm import Session

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pyquant.data.models import StockBasic, DailyKline, TradeCalendar


class DataService:
    """数据管理服务"""

    def __init__(self, session: Session):
        self.session = session

    def get_data_stats(self) -> Dict[str, Any]:
        """
        获取数据统计信息

        Returns:
            数据统计信息字典
        """
        # 股票统计
        stock_count = self.session.execute(
            select(func.count(StockBasic.ts_code))
        ).scalar() or 0

        market_count = self.session.execute(
            select(func.count(func.distinct(StockBasic.market)))
        ).scalar() or 0

        industry_count = self.session.execute(
            select(func.count(func.distinct(StockBasic.industry)))
        ).scalar() or 0

        # K线数据统计
        kline_count = self.session.execute(
            select(func.count(DailyKline.id))
        ).scalar() or 0

        # 数据日期范围
        first_kline = self.session.execute(
            select(DailyKline).order_by(asc(DailyKline.trade_date)).limit(1)
        ).scalar_one_or_none()

        last_kline = self.session.execute(
            select(DailyKline).order_by(desc(DailyKline.trade_date)).limit(1)
        ).scalar_one_or_none()

        # 有K线数据的股票数量
        covered_stocks = self.session.execute(
            select(func.count(func.distinct(DailyKline.ts_code)))
        ).scalar() or 0

        # 最后更新时间
        last_update = None
        if last_kline:
            last_update = last_kline.updated_at.isoformat() if last_kline.updated_at else None

        return {
            "stocks": {
                "total": stock_count,
                "markets": market_count,
                "industries": industry_count,
            },
            "klines": {
                "total": kline_count,
                "avg_per_stock": round(kline_count / stock_count, 2) if stock_count > 0 else 0,
            },
            "coverage": {
                "covered_stocks": covered_stocks,
                "coverage_rate": round(covered_stocks / stock_count, 4) if stock_count > 0 else 0,
                "date_range": {
                    "start": str(first_kline.trade_date) if first_kline else None,
                    "end": str(last_kline.trade_date) if last_kline else None,
                } if first_kline and last_kline else None,
            },
            "last_update": last_update,
        }

    def get_data_coverage(
        self,
        ts_code: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """
        获取数据覆盖范围

        Args:
            ts_code: 股票代码（可选，为None时返回所有股票）
            page: 页码
            page_size: 每页数量

        Returns:
            数据覆盖信息字典
        """
        # 总股票数量
        total_stocks = self.session.execute(
            select(func.count(StockBasic.ts_code))
        ).scalar() or 0

        # 有K线数据的股票数量
        covered_stocks = self.session.execute(
            select(func.count(func.distinct(DailyKline.ts_code)))
        ).scalar() or 0

        # 数据日期范围
        first_kline = self.session.execute(
            select(DailyKline).order_by(asc(DailyKline.trade_date)).limit(1)
        ).scalar_one_or_none()

        last_kline = self.session.execute(
            select(DailyKline).order_by(desc(DailyKline.trade_date)).limit(1)
        ).scalar_one_or_none()

        date_range = None
        if first_kline and last_kline:
            date_range = {
                "start": str(first_kline.trade_date),
                "end": str(last_kline.trade_date),
            }

        # 获取股票覆盖详情
        stocks_coverage = []

        if ts_code:
            # 查询特定股票
            stock = self.session.execute(
                select(StockBasic).where(StockBasic.ts_code == ts_code)
            ).scalar_one_or_none()

            if stock:
                coverage = self._get_stock_coverage_detail(stock, date_range)
                stocks_coverage.append(coverage)
        else:
            # 分页查询所有股票
            offset = (page - 1) * page_size
            stocks = self.session.execute(
                select(StockBasic).offset(offset).limit(page_size)
            ).scalars().all()

            for stock in stocks:
                coverage = self._get_stock_coverage_detail(stock, date_range)
                stocks_coverage.append(coverage)

        return {
            "total_stocks": total_stocks,
            "covered_stocks": covered_stocks,
            "coverage_rate": round(covered_stocks / total_stocks, 4) if total_stocks > 0 else 0,
            "date_range": date_range,
            "stocks": stocks_coverage,
        }

    def _get_stock_coverage_detail(
        self,
        stock: StockBasic,
        global_date_range: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        获取单只股票的数据覆盖详情

        Args:
            stock: 股票对象
            global_date_range: 全局数据日期范围

        Returns:
            股票覆盖详情字典
        """
        # 查询该股票的K线统计
        kline_count = self.session.execute(
            select(func.count(DailyKline.id)).where(DailyKline.ts_code == stock.ts_code)
        ).scalar() or 0

        # 该股票的日期范围
        first_date = self.session.execute(
            select(DailyKline.trade_date)
            .where(DailyKline.ts_code == stock.ts_code)
            .order_by(asc(DailyKline.trade_date))
            .limit(1)
        ).scalar_one_or_none()

        last_date = self.session.execute(
            select(DailyKline.trade_date)
            .where(DailyKline.ts_code == stock.ts_code)
            .order_by(desc(DailyKline.trade_date))
            .limit(1)
        ).scalar_one_or_none()

        # 计算数据完整度
        data_completeness = 0.0
        if global_date_range and first_date and last_date:
            try:
                global_start = datetime.strptime(global_date_range["start"], "%Y-%m-%d").date()
                global_end = datetime.strptime(global_date_range["end"], "%Y-%m-%d").date()

                # 计算全局日期范围内的交易日数量（简化计算，实际应该查询交易日历）
                global_days = (global_end - global_start).days + 1
                if global_days > 0:
                    # 使用K线数量占预期交易日数量的比例作为完整度
                    # 这里简化处理，假设每年约250个交易日
                    expected_trading_days = int(global_days * 250 / 365)
                    data_completeness = round(min(kline_count / expected_trading_days, 1.0), 4)
            except (ValueError, KeyError):
                pass

        return {
            "ts_code": stock.ts_code,
            "name": stock.name,
            "kline_count": kline_count,
            "first_date": str(first_date) if first_date else None,
            "last_date": str(last_date) if last_date else None,
            "data_completeness": data_completeness,
        }

    def get_update_status(self) -> Dict[str, Any]:
        """
        获取数据更新状态

        Returns:
            更新状态信息字典
        """
        # 获取最新的K线更新时间
        last_kline = self.session.execute(
            select(DailyKline).order_by(desc(DailyKline.updated_at)).limit(1)
        ).scalar_one_or_none()

        last_update = last_kline.updated_at if last_kline else None

        return {
            "is_updating": False,  # 当前实现中没有实时更新状态跟踪
            "last_update_start": last_update.isoformat() if last_update else None,
            "last_update_end": last_update.isoformat() if last_update else None,
            "last_update_status": "completed",
            "update_progress": 100.0,
        }
