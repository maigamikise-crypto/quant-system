# TASK-008: 因子研究平台 - 多因子 IC/IR 分析框架

## 任务信息
- **任务 ID**: TASK-008
- **优先级**: 中
- **预计工时**: 3-4 小时
- **创建日期**: 2026-03-15
- **状态**: completed

## 任务描述

实现因子研究平台的基础框架，支持多因子 IC/IR 分析、因子相关性计算和单因子回测。这是量化投资中因子挖掘和验证的核心功能。

### 目标
- 构建因子计算引擎（支持常见技术因子和财务因子）
- 实现 IC/IR 分析功能
- 创建因子相关性分析
- 开发因子研究前端页面
- 支持单因子回测验证

## 实现步骤

### 1. 后端 - 创建因子计算模块

**文件**: `pyquant/factors/base.py`（新建）

创建因子基类和常见因子实现：
```python
class Factor(ABC):
    """因子基类"""
    name: str
    description: str

    @abstractmethod
    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """计算因子值"""
        pass

# 常见技术因子
class MomentumFactor(Factor):  # 动量因子
    pass

class VolatilityFactor(Factor):  # 波动率因子
    pass

class VolumeFactor(Factor):  # 成交量因子
    pass
```

### 2. 后端 - 实现 IC/IR 分析引擎

**文件**: `pyquant/factors/ic_analysis.py`（新建）

实现 IC/IR 计算：
```python
class ICAnalyzer:
    """IC 分析器"""

    def calculate_ic(self, factor_values: pd.Series, forward_returns: pd.Series) -> float:
        """计算信息系数 (IC)"""
        pass

    def calculate_ic_series(self, factor_df: pd.DataFrame, returns_df: pd.DataFrame) -> pd.Series:
        """计算 IC 时间序列"""
        pass

    def calculate_ir(self, ic_series: pd.Series) -> float:
        """计算信息比率 (IR) = IC均值 / IC标准差"""
        pass

    def get_ic_stats(self, ic_series: pd.Series) -> dict:
        """获取 IC 统计信息"""
        # IC均值、IC标准差、IR、IC胜率、最大连续胜/败次数
        pass
```

### 3. 后端 - 因子相关性分析

**文件**: `pyquant/factors/correlation.py`（新建）

```python
class FactorCorrelation:
    """因子相关性分析"""

    def correlation_matrix(self, factors_df: pd.DataFrame) -> pd.DataFrame:
        """计算因子相关性矩阵"""
        pass

    def get_high_correlation_pairs(self, threshold: float = 0.7) -> List[Tuple]:
        """获取高相关性因子对"""
        pass
```

### 4. 后端 - 单因子回测

**文件**: `pyquant/factors/backtest.py`（新建）

```python
class SingleFactorBacktest:
    """单因子回测"""

    def run(self, factor: Factor, start_date: str, end_date: str) -> dict:
        """
        运行单因子回测
        - 按因子值分组（如分5组）
        - 计算每组收益
        - 计算多空收益（Top组 - Bottom组）
        """
        pass

    def get_group_returns(self) -> pd.DataFrame:
        """获取分组收益"""
        pass

    def get_long_short_returns(self) -> pd.Series:
        """获取多空对冲收益"""
        pass
```

### 5. 后端 - API 端点

**文件**: `backend/routers/factors.py`（新建）

```python
@router.get("/factors/list")
async def get_factor_list():
    """获取可用因子列表"""
    pass

@router.post("/factors/calculate")
async def calculate_factor(request: FactorCalculateRequest):
    """计算指定因子的值"""
    pass

@router.post("/factors/ic-analysis")
async def ic_analysis(request: ICAnalysisRequest):
    """执行 IC/IR 分析"""
    pass

@router.post("/factors/correlation")
async def factor_correlation(request: CorrelationRequest):
    """计算因子相关性"""
    pass

@router.post("/factors/backtest")
async def factor_backtest(request: FactorBacktestRequest):
    """单因子回测"""
    pass
```

### 6. 后端 - 数据模型

**文件**: `backend/schemas/factors.py`（新建）

```python
class FactorInfo(BaseModel):
    id: str
    name: str
    description: str
    category: str  # technical / fundamental
    params: Dict[str, Any]

class ICAnalysisResult(BaseModel):
    factor_id: str
    ic_mean: float
    ic_std: float
    ir: float
    ic_win_rate: float
    ic_series: List[Dict[str, Any]]  # 时间序列数据
    quantile_returns: Dict[str, List[float]]  # 分位数收益
```

### 7. 前端 - 扩展类型定义

**文件**: `frontend/src/types/index.ts`

```typescript
export interface Factor {
  id: string
  name: string
  description: string
  category: 'technical' | 'fundamental'
  params: Record<string, any>
}

export interface ICAnalysisResult {
  factor_id: string
  ic_mean: number
  ic_std: number
  ir: number
  ic_win_rate: number
  ic_series: Array<{ date: string; ic: number }>
  quantile_returns: Record<string, number[]>
}

export interface FactorCorrelation {
  factor1: string
  factor2: string
  correlation: number
}
```

### 8. 前端 - API 服务

**文件**: `frontend/src/services/api.ts`

```typescript
export const factorApi = {
  getFactorList: async (): Promise<Factor[]> => {...},
  calculateFactor: async (factorId: string, params: any) => {...},
  icAnalysis: async (factorId: string, startDate: string, endDate: string) => {...},
  getCorrelation: async (factorIds: string[]) => {...},
  runBacktest: async (factorId: string, config: any) => {...}
}
```

### 9. 前端 - 因子研究页面

**文件**: `frontend/src/pages/FactorResearch.tsx`（新建）

页面结构：
- 左侧：因子列表（分类展示）
- 中间：IC/IR 分析结果
  - IC 时间序列图表
  - IC 统计指标卡片
  - 分位数收益柱状图
- 右侧：因子相关性热力图

### 10. 前端 - IC 分析图表组件

**文件**: `frontend/src/components/factors/ICChart.tsx`（新建）

使用 lightweight-charts 绘制：
- IC 时间序列折线图
- IC 均值参考线
- 正负 IC 用不同颜色区分

### 11. 前端 - 分位数收益图表

**文件**: `frontend/src/components/factors/QuantileReturnsChart.tsx`（新建）

柱状图展示：
- 5 个分位数的平均收益
- 多空对冲收益曲线

### 12. 前端 - 相关性热力图

**文件**: `frontend/src/components/factors/CorrelationHeatmap.tsx`（新建）

使用 ECharts 或 CSS Grid 实现：
- 因子相关性矩阵热力图
- 颜色深浅表示相关性强弱
- 悬停显示具体数值

### 13. 前端 - 更新路由

**文件**: `frontend/src/App.tsx`
- 添加 `/factors` 路由

**文件**: `frontend/src/components/layout/Layout.tsx`
- 添加"因子研究"导航链接

## 验收标准

### 功能验收
- [ ] 可以查看预定义因子列表（动量、波动率、成交量等）
- [ ] 可以计算指定股票的因子值
- [ ] IC/IR 分析结果正确（IC均值、IR、胜率）
- [ ] 因子相关性计算正确
- [ ] 单因子回测分组收益计算正确

### 数据验收
- [ ] IC 值范围在 [-1, 1] 之间
- [ ] IR 值合理（通常 0.5-2 之间为有效因子）
- [ ] 多空对冲收益计算正确

### UI 验收
- [ ] 因子列表分类清晰
- [ ] IC 时间序列图表可交互
- [ ] 分位数收益柱状图直观
- [ ] 相关性热力图颜色分明

### 性能验收
- [ ] 单因子计算 < 2 秒
- [ ] IC 分析 < 5 秒
- [ ] 页面加载 < 1 秒

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d`
2. 访问 `http://localhost:3000/factors`
3. 验证功能：
   - [ ] 左侧显示因子列表（动量、波动率、成交量等）
   - [ ] 点击某个因子，显示 IC/IR 分析结果
   - [ ] IC 时间序列图表正常显示
   - [ ] IC 统计卡片显示均值、IR、胜率
   - [ ] 分位数收益柱状图显示 5 组收益
   - [ ] 相关性热力图显示因子间相关性
   - [ ] 选择两个因子，可以对比它们的 IC 表现

## 技术栈

- 后端：FastAPI, Pandas, NumPy, SciPy
- 前端：React + TypeScript, lightweight-charts, ECharts
- 数据库：PostgreSQL

## 相关文件

### 后端文件
- `pyquant/factors/base.py` - 新建
- `pyquant/factors/ic_analysis.py` - 新建
- `pyquant/factors/correlation.py` - 新建
- `pyquant/factors/backtest.py` - 新建
- `backend/routers/factors.py` - 新建
- `backend/schemas/factors.py` - 新建

### 前端文件
- `frontend/src/types/index.ts` - 添加类型
- `frontend/src/services/api.ts` - 添加 API
- `frontend/src/pages/FactorResearch.tsx` - 新建
- `frontend/src/components/factors/ICChart.tsx` - 新建
- `frontend/src/components/factors/QuantileReturnsChart.tsx` - 新建
- `frontend/src/components/factors/CorrelationHeatmap.tsx` - 新建
- `frontend/src/App.tsx` - 添加路由
- `frontend/src/components/layout/Layout.tsx` - 添加导航

### 参考文件
- `pyquant/indicators/` - 参考技术指标实现
- `pyquant/backtest/` - 参考回测引擎设计
- 聚宽、米筐(RiceQuant) 因子研究模块设计

## 备注

### IC/IR 概念说明

**IC (Information Coefficient)** - 信息系数
- 定义：因子值与下期收益的相关系数
- 计算：Spearman 秩相关系数
- 意义：IC > 0 表示因子预测方向正确，IC < 0 表示反向预测

**IR (Information Ratio)** - 信息比率
- 定义：IC均值 / IC标准差
- 意义：衡量因子稳定性，IR > 0.5 通常认为有效

### 常见技术因子

| 因子名称 | 说明 | 计算方法 |
|---------|------|----------|
| Momentum | 动量因子 | 过去 N 日收益率 |
| Volatility | 波动率因子 | 过去 N 日收益率标准差 |
| Volume | 成交量因子 | 过去 N 日成交量均值 |
| Turnover | 换手率因子 | 成交量 / 流通股本 |
| RSI | 相对强弱 | RSI 指标值 |
| MACD | 趋势因子 | MACD 柱状图值 |

### 后续扩展

- 支持自定义因子（Python 代码上传）
- 支持多因子合成（加权、机器学习）
- 支持因子正交化（去除行业/市值影响）
