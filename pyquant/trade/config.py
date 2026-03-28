# -*- coding: utf-8 -*-
"""
交易配置管理
"""
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from decimal import Decimal
from datetime import datetime
import json
import os


@dataclass
class TradingConfig:
    """
    交易配置

    用于管理券商连接和交易参数
    """
    # 券商配置
    broker_type: str = "persistent_paper"  # paper, persistent_paper, mock, qmt, xtquant
    account_id: str = "default_paper_account"
    initial_cash: Decimal = Decimal("1000000")

    # HTTP Broker 配置
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    api_secret: Optional[str] = None

    # 交易参数
    commission_rate: float = 0.0003  # 佣金费率 (万三)
    stamp_duty_rate: float = 0.001    # 印花税率 (千一，仅卖出)
    min_commission: float = 5.0       # 最低佣金

    # 风控参数
    max_position_ratio: float = 0.8       # 最大仓位比例
    max_single_trade_ratio: float = 0.2   # 单笔最大比例
    enable_risk_control: bool = True

    # 时间戳
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "broker_type": self.broker_type,
            "account_id": self.account_id,
            "initial_cash": float(self.initial_cash),
            "base_url": self.base_url,
            "api_key": self.api_key,
            "api_secret": "***" if self.api_secret else None,  # 隐藏敏感信息
            "commission_rate": self.commission_rate,
            "stamp_duty_rate": self.stamp_duty_rate,
            "min_commission": self.min_commission,
            "max_position_ratio": self.max_position_ratio,
            "max_single_trade_ratio": self.max_single_trade_ratio,
            "enable_risk_control": self.enable_risk_control,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TradingConfig":
        """从字典创建"""
        return cls(
            broker_type=data.get("broker_type", "persistent_paper"),
            account_id=data.get("account_id", "default_paper_account"),
            initial_cash=Decimal(str(data.get("initial_cash", 1000000))),
            base_url=data.get("base_url"),
            api_key=data.get("api_key"),
            api_secret=data.get("api_secret"),
            commission_rate=data.get("commission_rate", 0.0003),
            stamp_duty_rate=data.get("stamp_duty_rate", 0.001),
            min_commission=data.get("min_commission", 5.0),
            max_position_ratio=data.get("max_position_ratio", 0.8),
            max_single_trade_ratio=data.get("max_single_trade_ratio", 0.2),
            enable_risk_control=data.get("enable_risk_control", True),
        )

    def get_broker_config(self) -> Dict[str, Any]:
        """获取 Broker 创建配置"""
        return {
            "account": self.account_id,
            "initial_cash": self.initial_cash,
            "base_url": self.base_url,
            "api_key": self.api_key,
            "api_secret": self.api_secret,
        }


class TradingConfigManager:
    """
    交易配置管理器

    支持从环境变量或配置文件加载配置
    """

    DEFAULT_CONFIG_FILE = "trading_config.json"

    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or self.DEFAULT_CONFIG_FILE
        self._config: Optional[TradingConfig] = None

    def load(self) -> TradingConfig:
        """加载配置"""
        # 优先从环境变量加载
        env_config = self._load_from_env()
        if env_config:
            self._config = env_config
            return self._config

        # 其次从配置文件加载
        file_config = self._load_from_file()
        if file_config:
            self._config = file_config
            return self._config

        # 返回默认配置
        self._config = TradingConfig()
        return self._config

    def save(self, config: TradingConfig) -> None:
        """保存配置"""
        config.updated_at = datetime.now()
        self._config = config
        self._save_to_file(config)

    def get(self) -> TradingConfig:
        """获取当前配置"""
        if self._config is None:
            return self.load()
        return self._config

    def _load_from_env(self) -> Optional[TradingConfig]:
        """从环境变量加载"""
        broker_type = os.getenv("BROKER_TYPE")
        if not broker_type:
            return None

        return TradingConfig(
            broker_type=broker_type,
            account_id=os.getenv("BROKER_ACCOUNT", "default"),
            initial_cash=Decimal(os.getenv("INITIAL_CASH", "1000000")),
            base_url=os.getenv("BROKER_BASE_URL"),
            api_key=os.getenv("BROKER_API_KEY"),
            api_secret=os.getenv("BROKER_API_SECRET"),
            commission_rate=float(os.getenv("COMMISSION_RATE", "0.0003")),
            stamp_duty_rate=float(os.getenv("STAMP_DUTY_RATE", "0.001")),
            min_commission=float(os.getenv("MIN_COMMISSION", "5.0")),
        )

    def _load_from_file(self) -> Optional[TradingConfig]:
        """从配置文件加载"""
        if not os.path.exists(self.config_file):
            return None

        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return TradingConfig.from_dict(data)
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return None

    def _save_to_file(self, config: TradingConfig) -> None:
        """保存到配置文件"""
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(config.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置文件失败: {e}")


# 全局配置管理器实例
_config_manager: Optional[TradingConfigManager] = None


def get_config_manager() -> TradingConfigManager:
    """获取配置管理器实例"""
    global _config_manager
    if _config_manager is None:
        _config_manager = TradingConfigManager()
    return _config_manager