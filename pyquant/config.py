# -*- coding: utf-8 -*-
"""
配置管理模块
"""
import os
import yaml
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class DatabaseConfig:
    """数据库配置"""
    host: str = "localhost"
    port: int = 5432
    name: str = "quant"
    user: str = "postgres"
    password: str = ""


@dataclass
class TushareConfig:
    """Tushare配置"""
    token: str = ""


@dataclass
class RedisConfig:
    """Redis配置"""
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: Optional[str] = None


@dataclass
class ScheduleConfig:
    """调度配置"""
    daily_update: str = "18:00"


@dataclass
class Config:
    """主配置类"""
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    tushare: TushareConfig = field(default_factory=TushareConfig)
    redis: RedisConfig = field(default_factory=RedisConfig)
    schedule: ScheduleConfig = field(default_factory=ScheduleConfig)

    @classmethod
    def from_yaml(cls, path: str) -> "Config":
        """从YAML文件加载配置"""
        config_path = Path(path)
        if not config_path.exists():
            # 尝试加载示例配置
            example_path = config_path.parent / "config.example.yaml"
            if example_path.exists():
                config_path = example_path
            else:
                return cls()

        with open(config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        config = cls()

        if "database" in data:
            config.database = DatabaseConfig(**data["database"])
        if "tushare" in data:
            config.tushare = TushareConfig(**data["tushare"])
        if "redis" in data:
            config.redis = RedisConfig(**data["redis"])
        if "schedule" in data:
            config.schedule = ScheduleConfig(**data["schedule"])

        return config

    @classmethod
    def from_env(cls) -> "Config":
        """从环境变量加载配置"""
        config = cls()

        # 数据库配置
        config.database.host = os.getenv("DB_HOST", config.database.host)
        config.database.port = int(os.getenv("DB_PORT", config.database.port))
        config.database.name = os.getenv("DB_NAME", config.database.name)
        config.database.user = os.getenv("DB_USER", config.database.user)
        config.database.password = os.getenv("DB_PASSWORD", config.database.password)

        # Tushare配置
        config.tushare.token = os.getenv("TUSHARE_TOKEN", config.tushare.token)

        # Redis配置
        config.redis.host = os.getenv("REDIS_HOST", config.redis.host)
        config.redis.port = int(os.getenv("REDIS_PORT", config.redis.port))
        config.redis.password = os.getenv("REDIS_PASSWORD", config.redis.password)

        return config


# 全局配置实例
_config: Optional[Config] = None


def get_config() -> Config:
    """获取全局配置实例"""
    global _config
    if _config is None:
        # 优先从环境变量加载，然后尝试配置文件
        config_path = Path(__file__).parent.parent / "config" / "config.yaml"
        if config_path.exists():
            _config = Config.from_yaml(str(config_path))
        else:
            _config = Config.from_env()
    return _config


def set_config(config: Config) -> None:
    """设置全局配置"""
    global _config
    _config = config