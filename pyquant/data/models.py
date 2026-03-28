# -*- coding: utf-8 -*-
"""
数据模型定义 (SQLAlchemy ORM)
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Column, String, Integer, BigInteger, Numeric, Date, DateTime, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class StockBasic(Base):
    """股票基础信息表"""
    __tablename__ = "stock_basic"

    ts_code: Mapped[str] = mapped_column(String(20), primary_key=True, comment="TS代码")
    symbol: Mapped[str] = mapped_column(String(10), nullable=True, comment="股票代码")
    name: Mapped[str] = mapped_column(String(50), nullable=True, comment="股票名称")
    area: Mapped[str] = mapped_column(String(20), nullable=True, comment="地域")
    industry: Mapped[str] = mapped_column(String(50), nullable=True, comment="所属行业")
    market: Mapped[str] = mapped_column(String(10), nullable=True, comment="市场类型")
    list_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True, comment="上市日期")
    delist_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True, comment="退市日期")
    is_hs: Mapped[str] = mapped_column(String(2), nullable=True, comment="是否沪深港通标的")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )


class DailyKline(Base):
    """日K线数据表"""
    __tablename__ = "daily_kline"
    __table_args__ = (
        UniqueConstraint("ts_code", "trade_date", name="uq_kline_code_date"),
        Index("idx_kline_code_date", "ts_code", "trade_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts_code: Mapped[str] = mapped_column(String(20), nullable=False, index=True, comment="TS代码")
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="交易日期")
    open: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 3), nullable=True, comment="开盘价")
    high: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 3), nullable=True, comment="最高价")
    low: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 3), nullable=True, comment="最低价")
    close: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 3), nullable=True, comment="收盘价")
    pre_close: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 3), nullable=True, comment="昨收价")
    volume: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, comment="成交量(手)")
    amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 3), nullable=True, comment="成交额(千元)")
    pct_chg: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 4), nullable=True, comment="涨跌幅(%)")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )


class AdjFactor(Base):
    """复权因子表"""
    __tablename__ = "adj_factor"
    __table_args__ = (
        UniqueConstraint("ts_code", "trade_date", name="uq_adj_code_date"),
        Index("idx_adj_code_date", "ts_code", "trade_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts_code: Mapped[str] = mapped_column(String(20), nullable=False, index=True, comment="TS代码")
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True, comment="交易日期")
    adj_factor: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 10), nullable=True, comment="复权因子")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )


class TradeCalendar(Base):
    """交易日历表"""
    __tablename__ = "trade_calendar"
    __table_args__ = (
        UniqueConstraint("exchange", "cal_date", name="uq_cal_exchange_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    exchange: Mapped[str] = mapped_column(String(10), nullable=False, comment="交易所")
    cal_date: Mapped[date] = mapped_column(Date, nullable=False, comment="日期")
    is_open: Mapped[int] = mapped_column(Integer, nullable=True, comment="是否交易日(0否1是)")
    pretrade_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True, comment="上一交易日")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )


# ============= Trading Models =============

class TradingAccount(Base):
    """交易账户表"""
    __tablename__ = "trading_accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="账户ID")
    initial_cash: Mapped[Decimal] = mapped_column(Numeric(20, 4), nullable=False, comment="初始资金")
    cash: Mapped[Decimal] = mapped_column(Numeric(20, 4), nullable=False, comment="可用现金")
    frozen_cash: Mapped[Decimal] = mapped_column(Numeric(20, 4), default=Decimal("0"), comment="冻结资金")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )


class TradingPosition(Base):
    """持仓记录表"""
    __tablename__ = "trading_positions"
    __table_args__ = (
        UniqueConstraint("account_id", "ts_code", name="uix_position_account_stock"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True, comment="账户ID")
    ts_code: Mapped[str] = mapped_column(String(20), nullable=False, comment="股票代码")
    shares: Mapped[int] = mapped_column(Integer, nullable=False, comment="持仓数量")
    available_shares: Mapped[int] = mapped_column(Integer, nullable=False, comment="可用数量")
    cost_price: Mapped[Decimal] = mapped_column(Numeric(10, 4), nullable=False, comment="成本价")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )


class TradingOrder(Base):
    """订单记录表"""
    __tablename__ = "trading_orders"
    __table_args__ = (
        Index("idx_order_account", "account_id"),
        Index("idx_order_status", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[str] = mapped_column(String(50), nullable=False, comment="账户ID")
    order_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="订单ID")
    ts_code: Mapped[str] = mapped_column(String(20), nullable=False, comment="股票代码")
    direction: Mapped[str] = mapped_column(String(10), nullable=False, comment="买卖方向")
    order_type: Mapped[str] = mapped_column(String(10), nullable=False, comment="订单类型")
    price: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 4), nullable=True, comment="委托价格")
    shares: Mapped[int] = mapped_column(Integer, nullable=False, comment="委托数量")
    filled_shares: Mapped[int] = mapped_column(Integer, default=0, comment="成交数量")
    filled_price: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 4), nullable=True, comment="成交价格")
    status: Mapped[str] = mapped_column(String(20), nullable=False, comment="订单状态")
    message: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="消息")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )


class TradingTrade(Base):
    """成交记录表"""
    __tablename__ = "trading_trades"
    __table_args__ = (
        Index("idx_trade_account", "account_id"),
        Index("idx_trade_time", "trade_time"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[str] = mapped_column(String(50), nullable=False, comment="账户ID")
    order_id: Mapped[str] = mapped_column(String(50), nullable=False, comment="订单ID")
    ts_code: Mapped[str] = mapped_column(String(20), nullable=False, comment="股票代码")
    direction: Mapped[str] = mapped_column(String(10), nullable=False, comment="买卖方向")
    shares: Mapped[int] = mapped_column(Integer, nullable=False, comment="成交数量")
    price: Mapped[Decimal] = mapped_column(Numeric(10, 4), nullable=False, comment="成交价格")
    amount: Mapped[Decimal] = mapped_column(Numeric(20, 4), nullable=False, comment="成交金额")
    trade_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="成交时间")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")


class DataUpdateLog(Base):
    """数据更新日志表"""
    __tablename__ = "data_update_logs"
    __table_args__ = (
        Index("idx_update_log_time", "started_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_name: Mapped[str] = mapped_column(String(50), nullable=False, comment="任务名称")
    status: Mapped[str] = mapped_column(String(20), nullable=False, comment="状态: running/success/failed")
    records_updated: Mapped[int] = mapped_column(Integer, default=0, comment="更新记录数")
    error_message: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True, comment="错误信息")
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="开始时间")
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="结束时间")