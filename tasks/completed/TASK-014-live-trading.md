# TASK-014: 实盘交易对接

## 概述

实现真实券商API对接，支持A股实盘/模拟盘交易。基于现有 `Broker` 抽象层，实现具体的券商接口对接。

## 背景

当前系统已完成:
- `PaperBroker` 模拟交易实现
- `Broker` 抽象基类定义 (`pyquant/trade/broker.py`)
- 订单管理、持仓管理基础框架
- 前端交易中心页面

需要实现:
- 真实券商API对接
- 订单状态实时推送
- 交易日志持久化

## 支持的券商接口选项

| 券商/平台 | API | 特点 | 适用场景 |
|-----------|-----|------|----------|
| **QMT** | Python API | 迅投量化交易终端，个人投资者常用 | 个人量化 |
| **XtQuant** | Python API | 国泰君安量化接口，功能完善 | 券商客户 |
| **vnpy gateway** | 统一接口 | 复用vnpy已有gateway | 快速集成 |
| **Tushare Pro** | REST API | 交易接口（需付费） | 简单场景 |

## 实施方案

### 阶段一: QMT对接 (推荐首选)

QMT是国内个人量化最常用的交易接口，文档完善。

**文件结构:**
```
pyquant/trade/
├── broker.py              # 抽象基类 (已有)
├── paper_broker.py        # 模拟交易 (已有)
├── qmt_broker.py          # QMT实现 (新建)
├── xtquant_broker.py      # XtQuant实现 (新建)
└── broker_factory.py      # Broker工厂 (新建)
```

### 阶段二: 统一接口层

复用vnpy的gateway抽象，或自建统一接口。

## 详细任务

### 1. QMT Broker 实现

**文件**: `pyquant/trade/qmt_broker.py`

```python
from typing import Optional, List, Dict
from datetime import datetime
from decimal import Decimal
from .broker import Broker, Order, OrderType, OrderStatus, Position, Account

class QMTBroker(Broker):
    """QMT券商接口实现"""

    def __init__(self, config: Dict):
        """
        初始化QMT接口

        Args:
            config: {
                "account_id": "账户ID",
                "trade_password": "交易密码",
                "min_folder": "QMT客户端mini目录",
            }
        """
        self.account_id = config.get("account_id")
        self.trade_password = config.get("trade_password")
        self.mini_folder = config.get("mini_folder")
        self._xt_trader = None
        self._connected = False

    def connect(self) -> bool:
        """连接QMT交易服务器"""
        pass

    def disconnect(self) -> None:
        """断开连接"""
        pass

    def place_order(self, order: Order) -> str:
        """下单"""
        pass

    def cancel_order(self, order_id: str) -> bool:
        """撤单"""
        pass

    def query_order(self, order_id: str) -> Optional[Order]:
        """查询订单"""
        pass

    def query_orders(self, status: Optional[OrderStatus] = None) -> List[Order]:
        """查询订单列表"""
        pass

    def query_positions(self) -> List[Position]:
        """查询持仓"""
        pass

    def query_account(self) -> Account:
        """查询账户资金"""
        pass

    def subscribe_quotes(self, codes: List[str]) -> None:
        """订阅实时行情"""
        pass

    def get_quote(self, code: str) -> Dict:
        """获取实时行情"""
        pass
```

### 2. Broker Factory

**文件**: `pyquant/trade/broker_factory.py`

```python
from typing import Dict, Optional
from .broker import Broker
from .paper_broker import PaperBroker
from .qmt_broker import QMTBroker

class BrokerFactory:
    """Broker工厂"""

    @staticmethod
    def create(broker_type: str, config: Optional[Dict] = None) -> Broker:
        """
        创建Broker实例

        Args:
            broker_type: broker类型 ("paper", "qmt", "xtquant")
            config: 配置参数

        Returns:
            Broker实例
        """
        if broker_type == "paper":
            return PaperBroker(config or {})
        elif broker_type == "qmt":
            return QMTBroker(config or {})
        elif broker_type == "xtquant":
            # from .xtquant_broker import XtQuantBroker
            # return XtQuantBroker(config or {})
            raise NotImplementedError("XtQuant broker not implemented yet")
        else:
            raise ValueError(f"Unknown broker type: {broker_type}")
```

### 3. 交易配置管理

**文件**: `pyquant/trade/config.py`

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class TradingConfig:
    """交易配置"""
    broker_type: str = "paper"  # paper, qmt, xtquant
    account_id: Optional[str] = None
    trade_password: Optional[str] = None
    mini_folder: Optional[str] = None  # QMT目录

    # 交易参数
    commission_rate: float = 0.0003  # 佣金费率
    stamp_duty_rate: float = 0.001    # 印花税率
    min_commission: float = 5.0       # 最低佣金

    # 风控参数
    max_position_ratio: float = 0.8   # 最大仓位比例
    max_single_trade_ratio: float = 0.2  # 单笔最大比例
    enable_risk_control: bool = True
```

### 4. 交易服务层

**文件**: `backend/services/trading_service.py`

扩展现有交易服务，支持真实券商:

```python
from pyquant.trade.broker_factory import BrokerFactory
from pyquant.trade.config import TradingConfig

class TradingService:
    def __init__(self, config: TradingConfig):
        self.broker = BrokerFactory.create(config.broker_type, {
            "account_id": config.account_id,
            "trade_password": config.trade_password,
            "mini_folder": config.mini_folder,
        })

    def connect(self) -> bool:
        return self.broker.connect()

    def place_order(self, ts_code: str, direction: str, volume: int, price: float) -> str:
        """下单"""
        pass

    # ... 其他方法
```

### 5. 交易日志持久化

**数据库模型**: `pyquant/data/models.py`

```python
class TradeLog(Base):
    """交易日志表"""
    __tablename__ = "trade_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    broker_type: Mapped[str] = mapped_column(String(20))  # paper/qmt/xtquant
    order_id: Mapped[str] = mapped_column(String(50), unique=True)
    ts_code: Mapped[str] = mapped_column(String(20))
    direction: Mapped[str] = mapped_column(String(10))  # buy/sell
    order_type: Mapped[str] = mapped_column(String(10))  # market/limit
    price: Mapped[float] = mapped_column(Float)
    volume: Mapped[int] = mapped_column(Integer)
    filled_volume: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20))
    message: Mapped[Optional[str]] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
```

### 6. API路由扩展

**文件**: `backend/routers/trading.py`

新增接口:
- `POST /api/trade/connect` - 连接券商
- `POST /api/trade/disconnect` - 断开连接
- `GET /api/trade/status` - 连接状态
- `GET /api/trade/logs` - 交易日志

### 7. 前端交易设置页面

**文件**: `frontend/src/pages/TradingSettings.tsx`

- 券商类型选择
- 账户配置
- 连接状态显示
- 交易日志查看

## 验收标准

1. **连接测试**
   - [ ] 能够成功连接QMT客户端
   - [ ] 能够获取账户资金信息
   - [ ] 能够查询当前持仓

2. **交易测试**
   - [ ] 能够成功下单（模拟环境）
   - [ ] 能够查询订单状态
   - [ ] 能够成功撤单

3. **数据持久化**
   - [ ] 交易日志正确保存到数据库
   - [ ] 订单状态变更记录完整

4. **前端验证**
   - [ ] 交易设置页面正常显示
   - [ ] 连接状态实时更新
   - [ ] 交易日志列表正确显示

## 依赖要求

- QMT客户端（迅投量化交易终端）
- QMT Python API (`xtquant` 包)
- 已开通券商交易权限

## 风险提示

1. **资金风险**: 实盘交易涉及真实资金，需充分测试后再使用
2. **API限制**: 券商API可能有调用频率限制
3. **网络风险**: 网络中断可能导致订单状态不一致
4. **合规要求**: 确保交易行为符合监管要求

## 参考文档

- [QMT官方文档](https://dict.thinktrader.net/nativeApi/start_now.html)
- [XtQuant文档](https://dict.thinktrader.net/nativeApi/start_now.html)
- [vnpy gateway](https://github.com/vnpy/vnpy/tree/master/examples/vn_trader/gateway)

## 预计时间

- 核心实现: 4-6小时
- 测试验证: 2-3小时
- 前端集成: 2-3小时

## 优先级

**高** - 这是系统从回测走向实盘的关键功能

---

## 实现总结

### 已完成 ✅

| 模块 | 文件 | 说明 |
|------|------|------|
| Broker Factory | `pyquant/trade/broker_factory.py` | 统一创建不同券商实例 |
| Trading Config | `pyquant/trade/config.py` | 配置管理类 |
| Settings API | `backend/routers/trading.py` | 新增设置、连接、状态API |
| Settings Schema | `backend/schemas/trading.py` | 新增交易设置相关Schema |
| Frontend Types | `frontend/src/types/index.ts` | 新增BrokerType, TradingSettings等类型 |
| Frontend API | `frontend/src/services/api.ts` | 新增设置相关API方法 |
| Settings Page | `frontend/src/pages/TradingSettings.tsx` | 交易设置前端页面 |

### 支持的券商类型

- **paper**: 模拟交易（内存）- 重启后数据丢失
- **persistent_paper**: 模拟交易（持久化）- 推荐日常使用 ✅
- **mock**: 简单模拟 - 测试用
- **qmt**: QMT量化终端 - 需安装客户端
- **xtquant**: 迅投XtQuant - 需配置API地址

### API端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/trade/brokers` | GET | 获取支持的券商类型 |
| `/api/trade/settings` | GET/POST | 获取/更新交易设置 |
| `/api/trade/connect` | POST | 连接券商 |
| `/api/trade/disconnect` | POST | 断开连接 |
| `/api/trade/connection-status` | GET | 获取连接状态 |

### 验证结果

- ✅ Docker构建成功
- ✅ API端点正常响应
- ✅ 支持5种券商类型
- ✅ 模拟交易默认连接成功