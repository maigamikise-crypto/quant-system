# Task 012: Trading Position Persistence

## 任务信息
- **任务 ID**: TASK-012
- **优先级**: high
- **预计工时**: 2-3 小时
- **创建日期**: 2026-03-22
- **状态**: pending

## 任务描述

为模拟交易添加持久化功能，使持仓、订单、成交记录能够在服务重启后保留。当前 PaperBroker 使用内存存储，服务重启后所有数据丢失，无法进行长期模拟测试。

### 目标
- 创建交易数据数据库模型
- 实现 PaperBroker 数据持久化
- 服务重启后自动恢复持仓和订单状态
- 保留交易历史记录

## 实现步骤

### 1. 数据库模型设计

**文件**: `pyquant/data/models.py` (修改)

新增模型:
```python
class TradingAccount(Base):
    """交易账户"""
    __tablename__ = "trading_accounts"

    id = Column(Integer, primary_key=True)
    account_id = Column(String(50), unique=True, nullable=False)
    initial_cash = Column(Numeric(20, 4), nullable=False)
    cash = Column(Numeric(20, 4), nullable=False)
    frozen_cash = Column(Numeric(20, 4), default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class TradingPosition(Base):
    """持仓记录"""
    __tablename__ = "trading_positions"

    id = Column(Integer, primary_key=True)
    account_id = Column(String(50), nullable=False)
    ts_code = Column(String(20), nullable=False)
    shares = Column(Integer, nullable=False)
    available_shares = Column(Integer, nullable=False)
    cost_price = Column(Numeric(10, 4), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        UniqueConstraint('account_id', 'ts_code', name='uix_account_stock'),
    )

class TradingOrder(Base):
    """订单记录"""
    __tablename__ = "trading_orders"

    id = Column(Integer, primary_key=True)
    account_id = Column(String(50), nullable=False)
    order_id = Column(String(50), unique=True, nullable=False)
    ts_code = Column(String(20), nullable=False)
    direction = Column(String(10), nullable=False)
    order_type = Column(String(10), nullable=False)
    price = Column(Numeric(10, 4))
    shares = Column(Integer, nullable=False)
    filled_shares = Column(Integer, default=0)
    filled_price = Column(Numeric(10, 4))
    status = Column(String(20), nullable=False)
    message = Column(String(500))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class TradingTrade(Base):
    """成交记录"""
    __tablename__ = "trading_trades"

    id = Column(Integer, primary_key=True)
    account_id = Column(String(50), nullable=False)
    order_id = Column(String(50), nullable=False)
    ts_code = Column(String(20), nullable=False)
    direction = Column(String(10), nullable=False)
    shares = Column(Integer, nullable=False)
    price = Column(Numeric(10, 4), nullable=False)
    amount = Column(Numeric(20, 4), nullable=False)
    trade_time = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
```

### 2. 创建 PersistentPaperBroker

**文件**: `pyquant/trade/persistent_broker.py` (新建)

继承 PaperBroker，添加数据库持久化:
- 启动时从数据库加载账户、持仓、订单
- 每次操作后保存到数据库
- 支持账户重置

### 3. 修改 trading router

**文件**: `backend/routers/trading.py` (修改)

- 使用 PersistentPaperBroker 替代 PaperBroker
- 添加账户列表接口
- 添加交易历史查询接口

### 4. 数据库迁移

**文件**: `scripts/init_trading_tables.py` (新建)

创建交易相关表

## 验收标准

1. 服务重启后持仓保留
2. 订单历史可查询
3. 成交记录可追溯
4. 账户资金正确恢复
5. Docker 部署成功

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d --build`
2. 访问 `http://localhost:3000/trading`
3. 验证：
   - [ ] 下单后重启容器，持仓仍存在
   - [ ] 订单历史可查看
   - [ ] 成交记录完整

## 相关文件

- `pyquant/data/models.py` (修改)
- `pyquant/trade/persistent_broker.py` (新建)
- `backend/routers/trading.py` (修改)
- `scripts/init_trading_tables.py` (新建)