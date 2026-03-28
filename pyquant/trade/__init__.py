# -*- coding: utf-8 -*-
"""
交易模块
"""
from .broker import BrokerBase, Order, OrderType, OrderStatus, AccountInfo, MockBroker
from .paper_broker import PaperBroker
from .persistent_broker import PersistentPaperBroker
from .http_broker import HTTPBrokerBase, XtBroker, QMTBroker
from .broker_factory import BrokerFactory
from .config import TradingConfig, TradingConfigManager, get_config_manager
from .risk import RiskManager, RiskConfig

__all__ = [
    # 基类
    "BrokerBase",
    "HTTPBrokerBase",
    # 订单相关
    "Order",
    "OrderType",
    "OrderStatus",
    "AccountInfo",
    # 券商实现
    "MockBroker",
    "PaperBroker",
    "PersistentPaperBroker",
    "XtBroker",
    "QMTBroker",
    # 工厂
    "BrokerFactory",
    # 配置
    "TradingConfig",
    "TradingConfigManager",
    "get_config_manager",
    # 风控
    "RiskManager",
    "RiskConfig",
]