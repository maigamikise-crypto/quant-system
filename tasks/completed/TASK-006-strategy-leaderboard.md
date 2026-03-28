# TASK-006: 策略回测排行榜

## 任务信息
- **任务 ID**: TASK-006
- **优先级**: 高
- **预计工时**: 3-4 小时
- **创建日期**: 2026-03-09
- **状态**: pending

## 任务描述

实现策略回测排行榜功能，展示各策略的历史回测表现排名，支持多种排序维度，帮助用户直观比较不同策略的效果。

### 目标
- 增强现有的 `/api/strategies/leaderboard` 接口功能
- 创建策略排行榜前端页面
- 支持多种排序维度（总收益、夏普比率、胜率等）
- 添加策略对比功能

## 实现步骤

### 1. 后端 - 扩展排行榜 API

**文件**: `backend/schemas/strategy.py`

扩展现有 `StrategyStats` 和 `StrategyLeaderboardResponse` 模型：
- 添加排序字段枚举（`LeaderboardSortField`）
- 扩展 `StrategyStats` 包含更多指标（夏普比率、最大回撤、胜率等）

**文件**: `backend/routers/strategies.py`

增强 `/api/strategies/leaderboard` 接口：
- 添加排序参数（sort_by: total_return | sharpe_ratio | win_rate | max_drawdown）
- 添加排序方向参数（sort_order: asc | desc）
- 从回测历史中提取更多统计指标
- 计算策略的夏普比率平均值、最大回撤平均值等

### 2. 后端 - 添加排行榜详情 API

**文件**: `backend/routers/strategies.py`

添加新端点 `/api/strategies/leaderboard/detail`：
- 返回每个策略的详细回测历史列表
- 包含每次回测的股票、日期范围、收益率

### 3. 前端 - 创建排行榜页面

**文件**: `frontend/src/pages/StrategyLeaderboard.tsx`（新建）

创建策略排行榜页面：
- 页面标题和说明
- 排序选择器（下拉菜单选择排序维度）
- 策略排名表格/卡片展示
- 每项显示：排名、策略名称、平均收益、最佳收益、回测次数、胜率等

**样式设计**：
- 前三名使用奖牌图标（金/银/铜）
- 正收益显示红色，负收益显示绿色（A股习惯）
- 响应式布局，移动端友好

### 4. 前端 - 添加策略对比组件

**文件**: `frontend/src/components/strategy/StrategyComparison.tsx`（新建）

创建策略对比组件：
- 支持选择2-3个策略进行对比
- 显示对比表格（收益、回撤、胜率等）
- 添加简单的柱状图对比

### 5. 前端 - 更新策略列表页面

**文件**: `frontend/src/pages/StrategyList.tsx`

在策略列表页面添加：
- 排行榜入口按钮/链接
- 显示各策略的回测统计卡片

### 6. 前端 - 添加路由

**文件**: `frontend/src/App.tsx`

添加新路由：
```
/strategies/leaderboard -> StrategyLeaderboard
```

### 7. 前端 - 扩展 API 服务

**文件**: `frontend/src/services/api.ts`

添加排行榜相关 API：
- `getStrategyLeaderboard(sortBy, sortOrder, limit)`
- `getStrategyLeaderboardDetail(strategyName)`

## 验收标准

1. **功能验收**
   - [ ] 排行榜 API 支持多种排序维度
   - [ ] 前端页面显示策略排名列表
   - [ ] 前三名有奖牌标识
   - [ ] 支持点击表头排序
   - [ ] 策略对比功能正常工作
   - [ ] 响应式布局适配移动端

2. **UI 验收**
   - [ ] 排名列表美观清晰
   - [ ] 收益颜色符合A股习惯（红涨绿跌）
   - [ ] 前三名突出显示
   - [ ] 无控制台错误

3. **性能验收**
   - [ ] 页面加载时间 < 2 秒
   - [ ] 排序操作响应流畅

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d`
2. 访问 `http://localhost:3000/strategies`
3. 点击排行榜入口
4. 验证功能：
   - [ ] 显示策略排名列表
   - [ ] 前三名有奖牌图标
   - [ ] 可以切换排序维度
   - [ ] 可以切换排序方向
   - [ ] 响应式布局正常

## 技术栈

- 后端：FastAPI
- 前端：React + TypeScript + Recharts
- 样式：Tailwind CSS

## 相关文件

### 后端文件
- `backend/schemas/strategy.py` - 扩展数据模型
- `backend/routers/strategies.py` - API 端点

### 前端文件
- `frontend/src/types/index.ts` - 类型定义
- `frontend/src/services/api.ts` - API 服务
- `frontend/src/pages/StrategyLeaderboard.tsx` - 新增
- `frontend/src/components/strategy/StrategyComparison.tsx` - 新增
- `frontend/src/pages/StrategyList.tsx` - 更新
- `frontend/src/App.tsx` - 添加路由

### 参考文件
- `backend/services/backtest_service.py` - 回测历史数据
- `frontend/src/pages/BacktestReport.tsx` - 类似布局参考

## 数据模型

### StrategyStats 扩展示例
```typescript
interface StrategyStats {
  strategy_name: string
  display_name: string
  total_backtests: number
  avg_return: number
  best_return: number
  worst_return: number
  avg_sharpe_ratio: number
  avg_max_drawdown: number
  avg_win_rate: number
  last_backtest: string
  rank?: number
}
```

## 界面设计

### 排行榜页面布局
```
┌─────────────────────────────────────────────────┐
│  策略回测排行榜                                    │
│  基于历史回测数据的策略表现排名                      │
├─────────────────────────────────────────────────┤
│  [按收益排序 ▼] [降序 ▼]                         │
├─────────────────────────────────────────────────┤
│  🥇 1. 双均线策略    +25.3%  平均收益  12次回测   │
│  🥈 2. MACD策略      +18.7%  平均收益   8次回测   │
│  🥉 3. RSI策略       +12.1%  平均收益  15次回测   │
│  4.   自定义策略      +5.2%  平均收益   3次回测   │
│  ...                                             │
├─────────────────────────────────────────────────┤
│  [策略对比] 选择2-3个策略进行详细对比             │
└─────────────────────────────────────────────────┘
```

## 备注

- 排行榜数据基于内存中的回测历史（`_backtest_history`）
- 考虑添加时间范围过滤（近1月/3月/1年）
- 后续可以添加策略收藏功能
