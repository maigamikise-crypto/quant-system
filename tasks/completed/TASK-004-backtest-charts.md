# Task 001: 回测结果可视化 - 收益曲线和回撤曲线

## 任务信息
- **任务 ID**: TASK-001
- **优先级**: 高
- **预计工时**: 2-3 小时
- **创建日期**: 2026-03-05
- **状态**: pending

## 任务描述

根据量化项目对比文档，本项目在"可视化图表"方面与 vnpy、Lean、freqtrade 等项目有差距。本任务实现回测结果的核心可视化功能。

### 目标
实现回测报告的图表展示，包括：
1. 累计收益曲线（组合价值 vs 基准）
2. 回撤曲线
3. 关键指标卡片

## 实现步骤

### 1. 后端 API 支持

修改 `backend/schemas/backtest.py`，添加图表数据响应 schema：

```python
class ChartPoint(BaseModel):
    date: str
    value: float

class BacktestChartResponse(BaseModel):
    portfolio_values: List[ChartPoint]
    benchmark_values: Optional[List[ChartPoint]]
    drawdown_values: List[ChartPoint]
    metrics: Dict[str, str]
```

修改 `backend/routers/backtest.py`，添加图表数据接口：

```python
@get("/backtest/{backtest_id}/charts")
async def get_backtest_charts(backtest_id: str):
    """获取回测图表数据"""
    pass
```

### 2. 前端图表组件

创建 `frontend/src/components/charts/BacktestCharts.tsx`：
- 累计收益曲线图
- 回撤曲线图
- 支持缩放和平移

### 3. 回测报告页面集成

修改 `frontend/src/pages/BacktestReport.tsx`：
- 添加指标卡片展示（总收益、年化、夏普比率、最大回撤）
- 集成图表组件
- 添加交易记录表格

## 验收标准

1. 后端提供 `/api/backtest/{id}/charts` 接口
2. 前端展示累计收益曲线
3. 前端展示回撤曲线
4. 展示关键指标卡片
5. 图表支持交互（缩放、平移）

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d`
2. 访问 `http://localhost:3000/backtest`
3. 选择一个回测记录
4. 验证是否显示：
   - [ ] 累计收益曲线
   - [ ] 回撤曲线
   - [ ] 总收益、年化收益、夏普比率、最大回撤等指标
   - [ ] 图表可以缩放和拖拽

## 技术栈

- 后端：FastAPI
- 前端：React + TypeScript + lightweight-charts
- 图表库：lightweight-charts（已安装）

## 相关文件

- `backend/schemas/backtest.py`
- `backend/routers/backtest.py`
- `backend/services/backtest_service.py`
- `frontend/src/pages/BacktestReport.tsx`
- `frontend/src/components/charts/BacktestCharts.tsx` (新建)

## 备注

此任务是回测功能完善的必要步骤，完成后用户可以在前端直观看到策略回测的表现。
