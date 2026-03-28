# Task 011: Real-time Price Integration for Paper Trading

## 任务信息
- **任务 ID**: TASK-011
- **优先级**: high
- **预计工时**: 2-3 小时
- **创建日期**: 2026-03-22
- **状态**: pending

## 任务描述

为模拟交易中心集成实时行情接口，使纸面交易更加真实。当前用户需要手动输入价格，体验不佳。集成实时行情后，系统自动获取当前价格，用户可直接使用实时价下单。

### 目标
- 添加实时行情 API 端点
- 在下单表单中显示当前价
- 支持股票搜索自动补全
- 持仓列表自动更新现价

## 实现步骤

### 1. 后端 - 添加实时行情接口

**文件**: `backend/routers/market.py` (新建)

```python
@router.get("/quote/{ts_code}")
async def get_quote(ts_code: str):
    """获取股票实时行情"""
    # 使用 Tushare 获取实时行情或最新日线数据
    # 返回: { ts_code, name, price, change, pct_chg, volume, amount }
```

**文件**: `backend/routers/trading.py` (修改)

- 在下单前自动获取当前价
- PaperBroker 使用实时价格撮合

### 2. 前端 - 股票搜索组件

**文件**: `frontend/src/components/trading/StockSearch.tsx` (新建)

功能:
- 输入股票代码或名称搜索
- 显示搜索结果下拉列表
- 选择后显示当前价
- 支持键盘导航

### 3. 前端 - 集成到 TradingCenter

**文件**: `frontend/src/pages/TradingCenter.tsx` (修改)

- 使用 StockSearch 替代手动输入
- 显示实时价格
- 买入时自动填充当前价

### 4. 前端 - 持仓实时价格

**文件**: `frontend/src/pages/TradingCenter.tsx` (修改)

- 定期获取持仓股票的实时价格
- 更新持仓市值和盈亏

## 验收标准

1. 股票搜索支持代码/名称模糊匹配
2. 选择股票后显示实时价格
3. 下单时可一键使用当前价
4. 持仓列表自动更新市值
5. Docker 部署成功

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d --build`
2. 访问 `http://localhost:3000/trading`
3. 验证：
   - [ ] 输入股票代码/名称可搜索
   - [ ] 选择股票后显示当前价
   - [ ] 可使用实时价下单
   - [ ] 持仓市值实时更新

## 相关文件

- `backend/routers/market.py` (新建)
- `backend/routers/trading.py` (修改)
- `frontend/src/components/trading/StockSearch.tsx` (新建)
- `frontend/src/pages/TradingCenter.tsx` (修改)
- `frontend/src/services/api.ts` (修改)
- `frontend/src/types/index.ts` (修改)