# TASK-007: 实盘交易模块 - Broker 抽象层与模拟交易

## 任务信息
- **任务 ID**: TASK-007
- **优先级**: 高
- **预计工时**: 4-6 小时
- **创建日期**: 2026-03-09
- **状态**: pending

## 任务描述

实现实盘交易模块的基础架构，包括 Broker 抽象层、模拟交易实现和订单管理系统。这是量化系统从回测走向实盘的关键一步。

### 目标
- 完善 Broker 抽象基类
- 实现模拟 Broker（Paper Trading）
- 创建订单管理系统
- 前端交易界面（持仓、订单、资金）
- 支持模拟交易的实时推送

## 实现步骤

### 1. 后端 - 完善 Broker 抽象基类

**文件**: `pyquant/broker/base.py`（已存在，需要完善）

完善抽象基类方法：
- `connect()` - 连接交易接口
- `disconnect()` - 断开连接
- `buy/stock_code, price, volume)` - 买入
- `sell(ts_code, price, volume)` - 卖出
- `cancel_order(order_id)` - 撤单
- `get_position(ts_code)` - 查询持仓
- `get_positions()` - 查询所有持仓
- `get_account()` - 查询资金账户
- `get_orders()` - 查询订单列表

### 2. 后端 - 实现模拟 Broker

**文件**: `pyquant/broker/paper_broker.py`（新建）

创建模拟交易 Broker：
- 模拟订单撮合（基于当前价格）
- 维护虚拟持仓和资金
- 模拟交易延迟和滑点
- 记录交易历史

### 3. 后端 - 创建订单管理模块

**文件**: `pyquant/order/manager.py`（新建）

订单管理功能：
- 订单生命周期管理（待报 -> 已报 -> 成交/撤单/拒绝）
- 订单持久化存储
- 订单状态推送（WebSocket）

### 4. 后端 - API 端点

**文件**: `backend/routers/trading.py`（新建）

创建交易相关 API：
```python
@router.post("/trade/order")
async def place_order(request: OrderRequest):
    """下单"""
    pass

@router.delete("/trade/order/{order_id}")
async def cancel_order(order_id: str):
    """撤单"""
    pass

@router.get("/trade/positions")
async def get_positions():
    """获取持仓"""
    pass

@router.get("/trade/account")
async def get_account():
    """获取账户资金"""
    pass

@router.get("/trade/orders")
async def get_orders(status: Optional[str] = None):
    """获取订单列表"""
    pass
```

### 5. 后端 - WebSocket 实时推送

**文件**: `backend/websocket/trading.py`（新建）

WebSocket 功能：
- 订单状态变更推送
- 持仓变更推送
- 成交推送

### 6. 前端 - 扩展类型定义

**文件**: `frontend/src/types/index.ts`

添加交易相关类型：
```typescript
export interface Order {
  id: string
  ts_code: string
  order_type: 'buy' | 'sell'
  price: number
  volume: number
  status: 'pending' | 'submitted' | 'filled' | 'cancelled' | 'rejected'
  filled_volume: number
  filled_price: number
  created_at: string
  updated_at: string
}

export interface Position {
  ts_code: string
  name: string
  volume: number
  available_volume: number
  avg_cost: number
  current_price: number
  market_value: number
  profit: number
  profit_pct: number
}

export interface Account {
  total_asset: number
  cash: number
  market_value: number
  frozen_cash: number
  available_cash: number
}
```

### 7. 前端 - API 服务

**文件**: `frontend/src/services/api.ts`

添加交易 API：
```typescript
export const tradingApi = {
  placeOrder: async (order: OrderRequest): Promise<Order> => {...}
  cancelOrder: async (orderId: string): Promise<void> => {...}
  getPositions: async (): Promise<Position[]> => {...}
  getAccount: async (): Promise<Account> => {...}
  getOrders: async (status?: string): Promise<Order[]> => {...}
}
```

### 8. 前端 - 交易页面

**文件**: `frontend/src/pages/TradingCenter.tsx`（新建）

创建交易中心页面：
- 账户资金概览
- 持仓列表
- 订单列表（可撤单）
- 快速下单组件

### 9. 前端 - 下单组件

**文件**: `frontend/src/components/trading/OrderForm.tsx`（新建）

下单表单组件：
- 股票代码选择
- 买卖方向切换
- 价格输入（支持限价/市价）
- 数量输入
- 预估金额计算

### 10. 前端 - 更新路由和导航

**文件**: `frontend/src/App.tsx`
- 添加 `/trading` 路由

**文件**: `frontend/src/components/layout/Layout.tsx`
- 添加交易中心导航链接

## 验收标准

1. **功能验收**
   - [ ] 可以下单（买入/卖出）
   - [ ] 可以撤单
   - [ ] 可以查询持仓
   - [ ] 可以查询账户资金
   - [ ] 可以查询订单历史
   - [ ] WebSocket 推送订单状态变更

2. **模拟交易验收**
   - [ ] 模拟 Broker 正常撮合订单
   - [ ] 持仓和资金计算正确
   - [ ] 支持 T+1 规则（A股）
   - [ ] 支持涨跌停限制

3. **UI 验收**
   - [ ] 交易页面布局清晰
   - [ ] 持仓列表显示盈亏（红涨绿跌）
   - [ ] 订单状态有颜色区分
   - [ ] 下单表单有价格/数量校验

4. **性能验收**
   - [ ] 下单响应时间 < 500ms
   - [ ] 持仓查询响应时间 < 200ms
   - [ ] WebSocket 推送延迟 < 100ms

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d`
2. 访问 `http://localhost:3000/trading`
3. 验证功能：
   - [ ] 显示账户资金概览
   - [ ] 输入股票代码，选择买入，输入价格和数量
   - [ ] 点击下单，订单出现在订单列表
   - [ ] 订单状态从"待报"变为"已报"
   - [ ] 持仓列表显示该股票
   - [ ] 资金相应减少
   - [ ] 可以点击撤单

## 技术栈

- 后端：FastAPI, WebSocket, SQLAlchemy
- 前端：React + TypeScript, WebSocket client
- 数据库：PostgreSQL
- 缓存：Redis

## 相关文件

### 后端文件
- `pyquant/broker/base.py` - 完善抽象基类
- `pyquant/broker/paper_broker.py` - 新建
- `pyquant/order/manager.py` - 新建
- `backend/routers/trading.py` - 新建
- `backend/websocket/trading.py` - 新建
- `backend/schemas/trading.py` - 新建

### 前端文件
- `frontend/src/types/index.ts` - 添加类型
- `frontend/src/services/api.ts` - 添加 API
- `frontend/src/pages/TradingCenter.tsx` - 新建
- `frontend/src/components/trading/OrderForm.tsx` - 新建
- `frontend/src/App.tsx` - 添加路由
- `frontend/src/components/layout/Layout.tsx` - 添加导航

### 参考文件
- `pyquant/broker/base.py` - 已有 Broker 抽象
- `freqtrade` 交易模块设计
- `vnpy` CtpGateway 设计

## A股交易规则

### T+1 制度
- 当日买入的股票，下一个交易日才能卖出
- 当日卖出股票获得的资金，当日可用

### 涨跌停限制
- 主板：±10%
- 科创板/创业板：±20%
- ST股票：±5%

### 交易时间
- 上午：9:30 - 11:30
- 下午：13:00 - 15:00
- 集合竞价：9:15 - 9:25

## 备注

- 模拟 Broker 用于测试策略和熟悉系统
- 真实 Broker 实现（对接券商 API）在后续任务中开发
- 考虑添加交易风控（单日最大亏损、持仓上限等）
- 后续支持条件单、止损单等高级订单类型
