# -*- coding: utf-8 -*-
"""
数据库连接模块
"""
from typing import Optional
from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from contextlib import contextmanager

from pyquant.config import get_config

# 声明基类
Base = declarative_base()

# 全局引擎和会话工厂
_engine: Optional[Engine] = None
_session_factory: Optional[sessionmaker] = None


def get_engine() -> Engine:
    """获取数据库引擎"""
    global _engine
    if _engine is None:
        config = get_config()
        db = config.database
        url = f"postgresql://{db.user}:{db.password}@{db.host}:{db.port}/{db.name}"
        _engine = create_engine(
            url,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            echo=False,
        )
    return _engine


def get_session() -> Session:
    """获取数据库会话"""
    global _session_factory
    if _session_factory is None:
        engine = get_engine()
        _session_factory = sessionmaker(bind=engine)
    return _session_factory()


@contextmanager
def session_scope():
    """会话上下文管理器"""
    session = get_session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_database():
    """初始化数据库（创建所有表）"""
    from .models import Base
    engine = get_engine()
    Base.metadata.create_all(engine)
    print("数据库表创建完成")


class Database:
    """数据库操作类"""

    def __init__(self):
        self._session = None

    def get_session(self):
        """获取数据库会话"""
        if self._session is None:
            self._session = get_session()
        return self._session

    def get_daily_data(self, ts_code: str):
        """获取股票日线数据"""
        from .models import DailyKline
        session = self.get_session()
        try:
            query = session.query(DailyKline).filter(DailyKline.ts_code == ts_code).order_by(DailyKline.trade_date)
            data = query.all()
            if not data:
                return None

            # Convert to DataFrame
            import pandas as pd
            df = pd.DataFrame([{
                'ts_code': d.ts_code,
                'trade_date': d.trade_date,
                'open': d.open,
                'high': d.high,
                'low': d.low,
                'close': d.close,
                'pre_close': d.pre_close,
                'change': d.change,
                'pct_chg': d.pct_chg,
                'vol': d.vol,
                'amount': d.amount,
            } for d in data])

            df['trade_date'] = pd.to_datetime(df['trade_date'])
            df.set_index('trade_date', inplace=True)
            df.rename(columns={
                'open': 'open',
                'high': 'high',
                'low': 'low',
                'close': 'close',
                'pre_close': 'pre_close',
                'change': 'change',
                'pct_chg': 'pct_chg',
                'vol': 'volume',
                'amount': 'amount',
            }, inplace=True)

            return df
        except Exception as e:
            print(f"获取股票数据失败: {e}")
            return None
        finally:
            session.close()
            self._session = None