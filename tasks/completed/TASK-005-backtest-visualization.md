# TASK-005: 回测结果可视化 - 详细回测报告

## 任务信息
- **任务 ID**: TASK-005
- **优先级**: 高
- **预计工时**: 3-4 小时
- **创建日期**: 2026-03-09
- **状态**: pending

## 任务描述

增强回测结果的可视化展示，提供专业的回测报告图表，包括累计收益曲线、回撤曲线、月度收益热力图、持仓分析等，帮助用户更直观地评估策略表现。

### 目标
- 添加多种专业回测分析图表
- 提供持仓和交易明细的统计分析
- 增加月度/年度收益分布展示
- 优化回测报告页面的整体布局

## 实现步骤

### 1. 后端 - 扩展回测报告数据

**文件**: `backend/schemas/backtest.py`

添加新的数据模型：
- `MonthlyReturnResponse` - 月度收益数据
- `YearlyStatsResponse` - 年度统计数据
- `PositionAnalysisResponse` - 持仓分析数据
- `TradeStatsResponse` - 交易统计分析
- 扩展 `BacktestReportResponse` 包含新数据

**文件**: `backend/services/backtest_service.py`

在 `format_report_response` 方法中添加数据处理：
- 计算月度收益率（按年月分组）
- 计算年度统计（年化收益、最大回撤等）
- 统计持仓时间分布
- 分析盈亏交易特征（平均盈利/亏损、盈亏比等）
- 计算持仓换手率

### 2. 后端 - 添加回测详情 API

**文件**: `backend/routers/backtest.py`

确保 `/api/backtest/{record_id}` 端点返回完整数据：
- 验证端点正常工作
- 返回包含 daily_values 和 trades 的完整报告

### 3. 前端 - 创建新图表组件

**文件**: `frontend/src/components/charts/MonthlyReturnsHeatmap.tsx`

创建月度收益热力图：
- 使用表格形式展示 12 个月 x 多行年份
- 单元格颜色根据收益正负显示（红/绿）
- 添加颜色深浅表示收益幅度
- 显示每行年均值和每列月均值

**文件**: `frontend/src/components/charts/TradeDistributionChart.tsx`

创建交易分布图表：
- 盈亏交易分布饼图
- 收益率分布直方图
- 按交易类型统计

**文件**: `frontend/src/components/charts/PositionTimeChart.tsx`

创建持仓时间分析图：
- 持仓时长分布柱状图
- 持仓时间与收益率关系散点图

### 4. 前端 - 扩展类型定义

**文件**: `frontend/src/types/index.ts`

添加新类型：
- `MonthlyReturn` - 月度收益
- `TradeStats` - 交易统计
- `PositionStats` - 持仓统计
- 扩展 `BacktestReport` 类型

### 5. 前端 - 重构回测报告页面

**文件**: `frontend/src/pages/BacktestReport.tsx`

重构布局为专业的回测报告样式：
- 顶部：关键指标卡片（已有）
- 左侧主区域：
  - 累计收益曲线（已有，优化显示）
  - 回撤曲线（已有，优化显示）
  - 月度收益热力图（新增）
- 右侧边栏：
  - 交易统计数据（新增）
  - 持仓分析（新增）
  - 年度表现（新增）
- 底部：交易记录表格（已有）

添加响应式布局，确保移动端友好。

### 6. 前端 - 添加图表组件导出

**文件**: `frontend/src/components/charts/index.ts`

导出新增图表组件：
- `MonthlyReturnsHeatmap`
- `TradeDistributionChart`
- `PositionTimeChart`

## 验收标准

1. **功能验收**
   - [ ] 月度收益热力图正确显示各月收益
   - [ ] 热力图颜色按收益幅度深浅变化
   - [ ] 交易统计显示盈亏交易数量和平均盈亏
   - [ ] 持仓分析显示平均持仓时间和换手率
   - [ ] 年度统计显示各年收益和回撤
   - [ ] 所有图表数据与回测结果一致

2. **UI 验收**
   - [ ] 回测报告页面布局专业美观
   - [ ] 响应式布局适配移动端
   - [ ] 图表颜色协调，符合A股习惯（红涨绿跌）
   - [ ] 无控制台错误和警告

3. **性能验收**
   - [ ] 页面加载时间 < 2 秒
   - [ ] 图表渲染流畅，无卡顿
   - [ ] 大数据量（1年+）也能正常显示

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d`
2. 访问 `http://localhost:3000/backtest`
3. 选择股票（如 000001.SZ）和策略（双均线策略）
4. 设置回测日期范围（建议至少3个月）
5. 点击"开始回测"
6. 回测完成后查看报告页面

验证功能：
- [ ] 累计收益曲线显示正确
- [ ] 回撤曲线显示正确
- [ ] 月度收益热力图显示12个月数据
- [ ] 交易统计卡片显示盈亏交易数
- [ ] 持仓分析显示平均持仓天数
- [ ] 交易记录表格显示完整记录

## 技术栈

- 后端：FastAPI + Pandas
- 前端：React + TypeScript + Recharts
- 样式：Tailwind CSS

## 相关文件

### 后端文件
- `backend/schemas/backtest.py` - 添加新数据模型
- `backend/services/backtest_service.py` - 数据处理逻辑
- `backend/routers/backtest.py` - API 端点

### 前端文件
- `frontend/src/types/index.ts` - 类型定义
- `frontend/src/services/api.ts` - API 服务（如有需要）
- `frontend/src/components/charts/MonthlyReturnsHeatmap.tsx` - 新增
- `frontend/src/components/charts/TradeDistributionChart.tsx` - 新增
- `frontend/src/components/charts/PositionTimeChart.tsx` - 新增
- `frontend/src/components/charts/index.ts` - 更新导出
- `frontend/src/pages/BacktestReport.tsx` - 重构

### 已有图表组件（参考）
- `frontend/src/components/charts/ReturnChart.tsx`
- `frontend/src/components/charts/DrawdownChart.tsx`
- `frontend/src/components/charts/KlineChart.tsx`

## 参考设计

### 月度收益热力图布局
```
        Jan   Feb   Mar   ...   Dec   年均
2024    +5%   -2%   +3%   ...   +1%   +1.8%
2023    +2%   +4%   -1%   ...   +3%   +2.1%
月均值   +3.5% +1%   +1%   ...   +2%   +1.95%
```

### 回测报告页面布局
```
┌─────────────────────────────────────────────────┐
│  总收益    年化收益   最大回撤   夏普比率   胜率  │
├──────────────────┬──────────────────────────────┤
│                  │      交易统计                 │
│  累计收益曲线     ├──────────────────────────────┤
│                  │      持仓分析                 │
├──────────────────┼──────────────────────────────┤
│                  │      年度表现                 │
│  回撤曲线         ├──────────────────────────────┤
│                  │      月度热力图               │
├──────────────────┴──────────────────────────────┤
│              月度收益热力图                      │
├─────────────────────────────────────────────────┤
│              交易记录表格                        │
└─────────────────────────────────────────────────┘
```

## 备注

- 保持与现有代码风格一致
- 热力图颜色使用中国A股习惯：红色表示上涨，绿色表示下跌
- 确保空数据或零交易情况下的页面正常显示
- 考虑后续扩展：添加与基准指数的对比曲线
