# Task 002: 双均线策略增强 - 添加参数配置和说明

## 任务信息
- **任务 ID**: TASK-002
- **优先级**: 中
- **预计工时**: 1-2 小时
- **创建日期**: 2026-03-05
- **状态**: pending
- **前置任务**: TASK-001

## 任务描述

现有的双均线策略 (`pyquant/strategy/dual_moving_average.py`) 功能基础，需要增强策略的参数配置和文档说明，使其更易于使用和理解的参数配置。

### 目标
1. 添加短周期和长周期参数配置
2. 添加策略参数元数据描述
3. 添加策略信号生成原因说明

## 实现步骤

### 1. 增强策略类

修改 `pyquant/strategy/dual_moving_average.py`：

```python
@dataclass
class DualMovingAverageConfig:
    """双均线策略配置"""
    short_period: int = 5  # 短周期
    long_period: int = 20  # 长周期
    stop_loss_pct: float = 0.05  # 止损百分比
    take_profit_pct: float = 0.10  # 止盈百分比

class DualMovingAverageStrategy(BaseStrategy):
    def __init__(self, config: Optional[DualMovingAverageConfig] = None):
        self.config = config or DualMovingAverageConfig()

    def get_parameters(self) -> Dict[str, Any]:
        """获取策略参数"""
        return {
            "short_period": {
                "type": "int",
                "default": self.config.short_period,
                "min": 1,
                "max": 60,
                "description": "短周期均线周期"
            },
            # ...
        }
```

### 2. 添加策略元数据

在策略类中添加：
- `name`: 策略名称
- `display_name`: 显示名称
- `description`: 策略描述
- `category`: 策略分类

### 3. 更新示例策略

确保 `pyquant/strategy/examples/` 中的示例策略也遵循相同的模式。

## 验收标准

1. 双均线策略支持参数配置
2. 策略有完整的参数描述
3. 策略有分类和说明文档
4. 前端可以获取并展示策略参数

## 前端验证步骤

1. 访问 `http://localhost:3000/strategies`
2. 找到"双均线策略"
3. 验证功能：
   - [ ] 显示策略名称：双均线策略
   - [ ] 显示策略描述
   - [ ] 显示参数配置：短周期、长周期、止损、止盈
   - [ ] 参数有默认值和取值范围说明

## 技术栈

- Python 3.9+
- Pandas
- Pydantic (可选)

## 相关文件

- `pyquant/strategy/dual_moving_average.py`
- `pyquant/strategy/base.py`
- `pyquant/strategy/examples/`
- `backend/services/strategy_service.py`

## 备注

此任务完成后，策略将更易于配置和理解，为策略商店功能打下基础。
