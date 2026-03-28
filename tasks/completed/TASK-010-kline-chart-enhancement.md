# TASK-010: K线图表增强 - TradingView 风格

## 任务信息
- **任务 ID**: TASK-010
- **优先级**: high
- **预计工时**: 3-4 小时
- **创建日期**: 2026-03-20
- **状态**: pending

## 任务描述

增强 K 线图表功能，实现类似 TradingView 的专业级图表体验。添加十字光标跟踪、数据提示框、多指标叠加显示、图表缩放和平移等功能。

### 目标
- 实现十字光标跟踪显示 OHLCV 数据
- 添加数据提示框（Tooltip）显示实时价格信息
- 支持多技术指标叠加显示（MA、BOLL、MACD）
- 优化图表缩放和平移交互
- 添加成交量柱状图

## 实现步骤

### 1. 前端 - 增强图表组件

**文件**: `frontend/src/components/charts/KlineChart.tsx`（修改）

```tsx
// 使用 lightweight-charts 实现增强功能
import {
  createChart,
  CrosshairMode,
  ColorType
} from 'lightweight-charts';

interface KlineChartProps {
  data: CandleData[];
  indicators?: string[]; // ['MA5', 'MA20', 'BOLL']
  showVolume?: boolean;
}

const KlineChart: React.FC<KlineChartProps> = ({ data, indicators, showVolume }) => {
  // 1. 十字光标配置
  // crosshair: {
  //   mode: CrosshairMode.Normal,
  //   vertLine: { width: 1, color: '#758696', style: 2 },
  //   horzLine: { width: 1, color: '#758696', style: 2 }
  // }

  // 2. 数据提示框实现
  // subscribeCrosshairMove 订阅鼠标移动事件
  // 显示 OHLCV 数据

  // 3. 成交量柱状图
  // 创建独立的成交量面板

  // 4. 指标叠加
  // 根据 indicators prop 添加 MA/BOLL 线
};
```

### 2. 前端 - 创建 Tooltip 组件

**文件**: `frontend/src/components/charts/ChartTooltip.tsx`（新建）

```tsx
interface ChartTooltipProps {
  visible: boolean;
  x: number;
  y: number;
  data: {
    time: string;
    open: number;
    high: number;
    low: number;
    close: number;
    volume: number;
    change: number;
    changePercent: number;
  };
}

const ChartTooltip: React.FC<ChartTooltipProps> = ({ visible, x, y, data }) => {
  // 显示格式化的价格数据
  // 红绿颜色编码涨跌
  // 跟随鼠标位置
};
```

### 3. 前端 - 指标线配置

**文件**: `frontend/src/components/charts/IndicatorLines.tsx`（新建）

```tsx
// 指标线配置和渲染
const INDICATOR_CONFIG = {
  MA5: { color: '#1E88E5', lineWidth: 1 },
  MA10: { color: '#43A047', lineWidth: 1 },
  MA20: { color: '#FB8C00', lineWidth: 1 },
  MA60: { color: '#E53935', lineWidth: 1 },
  BOLL_UPPER: { color: '#9C27B0', lineWidth: 1, lineStyle: 2 },
  BOLL_MIDDLE: { color: '#9C27B0', lineWidth: 1 },
  BOLL_LOWER: { color: '#9C27B0', lineWidth: 1, lineStyle: 2 },
};

const IndicatorLines: React.FC = ({ chart, data, indicators }) => {
  // 根据 indicators 动态添加指标线
};
```

### 4. 前端 - 成交量面板

**文件**: `frontend/src/components/charts/VolumePanel.tsx`（新建）

```tsx
const VolumePanel: React.FC = ({ data, height = 80 }) => {
  // 独立的成交量柱状图
  // 红色表示上涨日成交量，绿色表示下跌日
  // 与主图时间轴对齐
};
```

### 5. 前端 - 更新股票详情页

**文件**: `frontend/src/pages/StockDetail.tsx`（修改）

```tsx
// 添加指标选择器
const [selectedIndicators, setSelectedIndicators] = useState(['MA5', 'MA20']);

<IndicatorSelector
  selected={selectedIndicators}
  onChange={setSelectedIndicators}
/>

<KlineChart
  data={klineData}
  indicators={selectedIndicators}
  showVolume={true}
/>
```

### 6. 前端 - 指标选择器组件

**文件**: `frontend/src/components/charts/IndicatorSelector.tsx`（新建）

```tsx
const AVAILABLE_INDICATORS = [
  { id: 'MA5', name: 'MA5', group: '均线' },
  { id: 'MA10', name: 'MA10', group: '均线' },
  { id: 'MA20', name: 'MA20', group: '均线' },
  { id: 'MA60', name: 'MA60', group: '均线' },
  { id: 'BOLL', name: '布林带', group: '通道' },
  { id: 'EMA12', name: 'EMA12', group: '均线' },
  { id: 'EMA26', name: 'EMA26', group: '均线' },
];

const IndicatorSelector: React.FC = ({ selected, onChange }) => {
  // 多选下拉框或 Checkbox 组
};
```

### 7. 后端 - 指标数据接口增强

**文件**: `backend/routers/stocks.py`（修改）

```python
@router.get("/{symbol}/kline-with-indicators")
async def get_kline_with_indicators(
    symbol: str,
    start_date: str = None,
    end_date: str = None,
    indicators: str = "MA5,MA20"  # 逗号分隔的指标列表
):
    """获取 K 线数据和指定指标"""
    # 返回 K 线 + 指标数据
    pass
```

## 验收标准

### 功能验收
- [ ] 十字光标跟随鼠标移动
- [ ] Tooltip 显示完整 OHLCV 数据
- [ ] 成交量柱状图正确显示
- [ ] 至少支持 4 种均线叠加
- [ ] 布林带指标正确显示
- [ ] 指标可动态添加/移除

### UI 验收
- [ ] 十字线颜色和样式专业
- [ ] Tooltip 位置跟随合理，不超出屏幕
- [ ] 成交量柱红绿颜色正确
- [ ] 指标线颜色区分明显
- [ ] 深色/浅色主题适配

### 性能验收
- [ ] 1000+ K 线数据流畅渲染
- [ ] 鼠标移动无卡顿
- [ ] 指标计算 < 500ms

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d --build`
2. 访问 `http://localhost:3000/stocks`
3. 点击某只股票进入详情页
4. 验证：
   - [ ] K 线图显示十字光标
   - [ ] 移动鼠标显示价格 Tooltip
   - [ ] 底部显示成交量柱状图
   - [ ] 可选择添加 MA/EMA/BOLL 指标
   - [ ] 指标线正确叠加在 K 线图上
   - [ ] 缩放和平移操作流畅

## 技术栈

- 前端：React + TypeScript
- 图表库：lightweight-charts v4.x
- 指标计算：后端 pyquant.indicators
- 样式：Tailwind CSS

## 参考资源

- [lightweight-charts 文档](https://tradingview.github.io/lightweight-charts/)
- [TradingView 图表示例](https://www.tradingview.com/chart/)

## 相关文件

### 新建文件
- `frontend/src/components/charts/ChartTooltip.tsx`
- `frontend/src/components/charts/IndicatorLines.tsx`
- `frontend/src/components/charts/VolumePanel.tsx`
- `frontend/src/components/charts/IndicatorSelector.tsx`

### 修改文件
- `frontend/src/components/charts/KlineChart.tsx`
- `frontend/src/pages/StockDetail.tsx`
- `backend/routers/stocks.py`

## 备注

### lightweight-charts 配置示例

```typescript
const chartOptions = {
  layout: {
    background: { type: ColorType.Solid, color: 'white' },
    textColor: '#333',
  },
  grid: {
    vertLines: { color: '#f0f0f0' },
    horzLines: { color: '#f0f0f0' },
  },
  crosshair: {
    mode: CrosshairMode.Normal,
    vertLine: {
      width: 1,
      color: '#758696',
      style: LineStyle.Dashed,
      labelBackgroundColor: '#2962FF',
    },
    horzLine: {
      width: 1,
      color: '#758696',
      style: LineStyle.Dashed,
      labelBackgroundColor: '#2962FF',
    },
  },
  rightPriceScale: {
    borderColor: '#cccccc',
  },
  timeScale: {
    borderColor: '#cccccc',
    timeVisible: true,
    secondsVisible: false,
  },
};
```

### 与其他任务的关系
- 依赖：TASK-004（K线图表基础）
- 后续：TASK-011（画图工具）、TASK-012（实盘交易对接）