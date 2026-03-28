# TASK-009: 回测报告 - 风险指标与收益分析

## 任务信息
- **任务 ID**: TASK-009
- **优先级**: high
- **预计工时**: 2-3 小时
- **创建日期**: 2026-03-20
- **状态**: pending

## 任务描述

增强回测报告页面，添加专业的风险收益指标分析。参考 freqtrade 和 vnpy 的回测报告，提供完整的绩效评估指标，包括收益率分析、风险指标、交易统计等。

### 目标
- 添加专业风险收益指标计算（夏普比率、索提诺比率、最大回撤等）
- 实现月度/年度收益统计表格
- 添加交易分布分析（盈亏分布、持仓时间分布）
- 创建风险指标仪表盘

## 实现步骤

### 1. 后端 - 扩展回测结果指标计算

**文件**: `pyquant/backtest/metrics.py`（新建）

```python
class PerformanceMetrics:
    """绩效指标计算器"""

    def calculate_sharpe_ratio(returns, risk_free_rate=0.03):
        """计算夏普比率"""
        pass

    def calculate_sortino_ratio(returns, risk_free_rate=0.03):
        """计算索提诺比率"""
        pass

    def calculate_calmar_ratio(returns, max_drawdown):
        """计算卡尔玛比率"""
        pass

    def calculate_max_drawdown_duration(equity_curve):
        """计算最大回撤持续时间"""
        pass

    def calculate_var(returns, confidence=0.95):
        """计算风险价值 VaR"""
        pass

    def calculate_cvar(returns, confidence=0.95):
        """计算条件风险价值 CVaR"""
        pass

    def calculate_win_loss_metrics(trades):
        """计算盈亏指标"""
        # 胜率、盈亏比、平均盈亏、最大单笔盈亏
        pass

    def get_monthly_returns_matrix(returns):
        """获取月度收益矩阵（用于热力图）"""
        pass
```

### 2. 后端 - 扩展回测报告 Schema

**文件**: `backend/schemas/backtest.py`（修改）

添加新的指标字段：
```python
class BacktestMetrics(BaseModel):
    """回测绩效指标"""
    # 收益指标
    total_return: float
    annualized_return: float
    benchmark_return: float
    alpha: float

    # 风险指标
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    max_drawdown: float
    max_drawdown_duration: int  # 天数
    volatility: float
    var_95: float
    cvar_95: float

    # 交易统计
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    profit_factor: float
    avg_profit: float
    avg_loss: float
    max_profit: float
    max_loss: float
    avg_holding_days: float

    # 月度统计
    monthly_returns: Dict[str, float]  # {"2024-01": 0.05}
    best_month: float
    worst_month: float
    positive_months: int
    negative_months: int
```

### 3. 后端 - 更新回测服务

**文件**: `backend/services/backtest_service.py`（修改）

在 `run_backtest` 方法中集成新的指标计算：
```python
from pyquant.backtest.metrics import PerformanceMetrics

def run_backtest(...):
    # ... 原有回测逻辑

    # 计算扩展指标
    metrics_calculator = PerformanceMetrics()
    extended_metrics = {
        "sharpe_ratio": metrics_calculator.calculate_sharpe_ratio(returns),
        "sortino_ratio": metrics_calculator.calculate_sortino_ratio(returns),
        # ... 其他指标
    }

    return {
        **base_result,
        "metrics": extended_metrics
    }
```

### 4. 前端 - 风险指标卡片组件

**文件**: `frontend/src/components/backtest/RiskMetricsCards.tsx`（新建）

```tsx
// 显示关键风险指标的卡片组
// - 夏普比率、索提诺比率、最大回撤、波动率
// - 使用颜色编码：优秀(绿)、良好(黄)、危险(红)
```

### 5. 前端 - 月度收益表格组件

**文件**: `frontend/src/components/backtest/MonthlyReturnsTable.tsx`（新建）

```tsx
// 年度 x 月份的收益矩阵表格
// 类似 Yahoo Finance 的月度收益展示
// 每格根据收益正负显示红绿色
```

### 6. 前端 - 交易分布图表

**文件**: `frontend/src/components/backtest/TradeDistributionChart.tsx`（新建）

```tsx
// 使用 Recharts 绘制：
// - 盈亏分布直方图
// - 持仓时间分布
// - 连续盈亏次数统计
```

### 7. 前端 - 扩展回测报告页面

**文件**: `frontend/src/pages/BacktestReport.tsx`（修改）

添加新的展示区域：
```tsx
// 1. 风险指标仪表盘（顶部卡片组）
// 2. 月度收益热力图（已存在，增强样式）
// 3. 月度收益表格（新增）
// 4. 交易分布分析（新增）
// 5. 详细指标列表（新增折叠面板）
```

### 8. 前端 - 更新类型定义

**文件**: `frontend/src/types/index.ts`（修改）

```typescript
export interface BacktestMetrics {
  total_return: number
  annualized_return: number
  sharpe_ratio: number
  sortino_ratio: number
  calmar_ratio: number
  max_drawdown: number
  max_drawdown_duration: number
  volatility: number
  var_95: number
  cvar_95: number
  win_rate: number
  profit_factor: number
  avg_profit: number
  avg_loss: number
  monthly_returns: Record<string, number>
  best_month: number
  worst_month: number
}
```

## 验收标准

### 功能验收
- [ ] 后端计算所有指定的风险收益指标
- [ ] 夏普比率、索提诺比率计算准确
- [ ] 最大回撤持续时间计算正确
- [ ] 月度收益矩阵数据完整
- [ ] 交易分布统计正确

### 数据验收
- [ ] 夏普比率值合理（通常 0-3 之间）
- [ ] 所有百分比数据格式化为 2 位小数
- [ ] 空值/异常值有合理处理

### UI 验收
- [ ] 风险指标卡片颜色编码正确
- [ ] 月度收益表格红绿显示正确
- [ ] 交易分布图表可交互
- [ ] 响应式布局正常

### 性能验收
- [ ] 指标计算 < 1 秒
- [ ] 页面加载 < 2 秒

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d --build`
2. 访问 `http://localhost:3000/backtest`
3. 运行一个回测（如双均线策略）
4. 验证：
   - [ ] 回测结果页面显示风险指标卡片（夏普比率、最大回撤等）
   - [ ] 月度收益表格正确显示各月收益
   - [ ] 交易分布图表展示盈亏分布
   - [ ] 详细指标列表可展开/折叠
   - [ ] 指标数值合理，无 NaN 或 Infinity

## 技术栈

- 后端：FastAPI, NumPy, Pandas
- 前端：React + TypeScript, Recharts, Tailwind CSS
- 计算公式参考：
  - 夏普比率: (Rp - Rf) / σp
  - 索提诺比率: (Rp - Rf) / σd (下行标准差)
  - 卡尔玛比率: 年化收益 / 最大回撤

## 相关文件

### 后端文件
- `pyquant/backtest/metrics.py` - 新建
- `backend/schemas/backtest.py` - 修改
- `backend/services/backtest_service.py` - 修改

### 前端文件
- `frontend/src/components/backtest/RiskMetricsCards.tsx` - 新建
- `frontend/src/components/backtest/MonthlyReturnsTable.tsx` - 新建
- `frontend/src/components/backtest/TradeDistributionChart.tsx` - 新建
- `frontend/src/pages/BacktestReport.tsx` - 修改
- `frontend/src/types/index.ts` - 修改

### 参考文件
- `tasks/completed/TASK-005-backtest-visualization.md` - 参考已有实现
- `pyquant/indicators/` - 参考指标计算模式

## 备注

### 指标阈值参考

| 指标 | 优秀 | 良好 | 一般 | 较差 |
|------|------|------|------|------|
| 夏普比率 | >2 | 1-2 | 0-1 | <0 |
| 索提诺比率 | >2 | 1-2 | 0-1 | <0 |
| 最大回撤 | <10% | 10-20% | 20-30% | >30% |
| 胜率 | >60% | 50-60% | 40-50% | <40% |
| 盈亏比 | >2 | 1.5-2 | 1-1.5 | <1 |

### 与其他任务的关系

- 依赖：TASK-005（回测可视化基础框架）
- 后续：TASK-010（K线图表 TradingView 风格）
