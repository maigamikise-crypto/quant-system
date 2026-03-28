# -*- coding: utf-8 -*-
"""
Broker 工厂

统一创建不同类型的券商实例
"""
from typing import Dict, Optional, Any
from decimal import Decimal

from .broker import BrokerBase, MockBroker
from .paper_broker import PaperBroker
from .persistent_broker import PersistentPaperBroker
from .http_broker import XtBroker, QMTBroker


class BrokerFactory:
    """
    Broker 工厂类

    用于创建不同类型的券商实例
    """

    # 支持的券商类型
    BROKER_TYPES = {
        "paper": "模拟交易（内存）",
        "persistent_paper": "模拟交易（持久化）",
        "mock": "简单模拟",
        "qmt": "QMT量化终端",
        "xtquant": "迅投XtQuant",
    }

    @staticmethod
    def create(broker_type: str, config: Optional[Dict[str, Any]] = None) -> BrokerBase:
        """
        创建 Broker 实例

        Args:
            broker_type: broker类型
                - "paper": 模拟交易（内存）
                - "persistent_paper": 模拟交易（持久化）
                - "mock": 简单模拟
                - "qmt": QMT量化终端
                - "xtquant": 迅投XtQuant
            config: 配置参数
                - account: 账户ID
                - initial_cash: 初始资金（模拟交易）
                - base_url: API地址（HTTP broker）
                - api_key: API密钥
                - api_secret: API密钥

        Returns:
            BrokerBase 实例

        Raises:
            ValueError: 不支持的broker类型
        """
        config = config or {}

        if broker_type == "paper":
            return PaperBroker(
                account=config.get("account", "paper_account"),
                initial_cash=Decimal(str(config.get("initial_cash", 1000000))),
                data_source=config.get("data_source"),
            )

        elif broker_type == "persistent_paper":
            return PersistentPaperBroker(
                account_id=config.get("account", "default_paper_account"),
                initial_cash=Decimal(str(config.get("initial_cash", 1000000))),
                data_source=config.get("data_source"),
            )

        elif broker_type == "mock":
            return MockBroker(
                initial_cash=Decimal(str(config.get("initial_cash", 1000000)))
            )

        elif broker_type == "qmt":
            return QMTBroker(
                account=config.get("account", ""),
                base_url=config.get("base_url", "http://localhost:9000"),
                api_key=config.get("api_key", ""),
                api_secret=config.get("api_secret", ""),
            )

        elif broker_type == "xtquant":
            return XtBroker(
                account=config.get("account", ""),
                base_url=config.get("base_url", "http://localhost:8888"),
                api_key=config.get("api_key", ""),
                api_secret=config.get("api_secret", ""),
            )

        else:
            raise ValueError(
                f"不支持的 broker 类型: {broker_type}。"
                f"支持的类型: {list(BrokerFactory.BROKER_TYPES.keys())}"
            )

    @staticmethod
    def get_broker_info(broker_type: str) -> Dict[str, Any]:
        """
        获取 broker 类型信息

        Args:
            broker_type: broker类型

        Returns:
            broker信息字典
        """
        info = {
            "type": broker_type,
            "name": BrokerFactory.BROKER_TYPES.get(broker_type, "未知"),
            "requires_connection": broker_type in ["qmt", "xtquant"],
            "config_fields": BrokerFactory._get_config_fields(broker_type),
        }
        return info

    @staticmethod
    def _get_config_fields(broker_type: str) -> list:
        """获取配置字段列表"""
        common_fields = [
            {"name": "account", "type": "string", "required": False, "description": "账户ID"},
        ]

        if broker_type in ["paper", "persistent_paper", "mock"]:
            return common_fields + [
                {"name": "initial_cash", "type": "number", "required": False, "default": 1000000, "description": "初始资金"},
            ]

        elif broker_type in ["qmt", "xtquant"]:
            return common_fields + [
                {"name": "base_url", "type": "string", "required": True, "description": "API地址"},
                {"name": "api_key", "type": "string", "required": False, "description": "API Key"},
                {"name": "api_secret", "type": "string", "required": False, "description": "API Secret"},
            ]

        return common_fields

    @staticmethod
    def list_brokers() -> list:
        """
        列出所有支持的 broker 类型

        Returns:
            broker类型列表
        """
        return [
            {
                "type": k,
                "name": v,
                "requires_connection": k in ["qmt", "xtquant"],
            }
            for k, v in BrokerFactory.BROKER_TYPES.items()
        ]