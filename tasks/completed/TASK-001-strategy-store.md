# Task 001: 策略商店 - 策略列表页面增强

## 任务信息
- **任务 ID**: TASK-001
- **优先级**: 高
- **预计工时**: 2-3 小时
- **创建日期**: 2026-03-05
- **状态**: pending
- **相关技能**: `skills.md`

## 任务描述

根据量化项目对比文档，本项目在"策略框架"方面已完成基础功能，但缺少策略展示和管理界面。对比 freqtrade 和 vnpy，本项目需要增加策略商店功能。

### 目标
1. 增强策略列表页面，展示策略详细信息
2. 添加策略分类过滤
3. 添加策略回测入口

## 实现步骤

### 1. 后端 API 支持

修改 `backend/routers/strategies.py`，添加策略分类和详细信息：

```python
@router.get("/strategies/categories")
async def get_strategy_categories():
    """获取策略分类列表"""
    pass

@router.get("/strategies/{strategy_name}")
async def get_strategy_detail(strategy_name: str):
    """获取策略详细信息"""
    pass
```

### 2. 前端策略列表页

修改 `frontend/src/pages/StrategyList.tsx`：
- 按分类展示策略卡片
- 显示策略参数说明
- 添加"立即回测"按钮

### 3. 策略卡片组件

创建 `frontend/src/components/strategy/StrategyCard.tsx`：
- 策略名称和描述
- 策略参数列表
- 分类标签

## 验收标准

1. 后端提供 `/api/strategies/categories` 接口
2. 后端提供 `/api/strategies/{strategy_name}` 接口
3. 前端策略列表按分类展示
4. 每个策略显示详细参数
5. 可以点击"立即回测"跳转到回测页面

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d`
2. 访问 `http://localhost:3000/strategies`
3. 验证功能：
   - [ ] 策略按分类展示（如：趋势跟踪、均值回归等）
   - [ ] 每个策略卡片显示名称、描述、参数
   - [ ] 点击"立即回测"跳转到 `/backtest` 并自动填充策略名称
   - [ ] 页面响应式布局正常

## 技术栈

- 后端：FastAPI
- 前端：React + TypeScript + TailwindCSS
- 其他：clsx

## 相关文件

- `backend/routers/strategies.py`
- `backend/schemas/strategy.py`
- `pyquant/strategy/base.py`
- `pyquant/strategy/examples/`
- `frontend/src/pages/StrategyList.tsx`
- `frontend/src/components/strategy/StrategyCard.tsx` (新建)

## 备注

此任务是策略管理功能的第一步，完成后用户可以在前端浏览和选择策略进行回测。
