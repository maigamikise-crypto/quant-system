# pyquant - A股量化交易系统

一个完整的A股量化交易系统，支持数据采集、策略回测、信号生成和实盘交易。

## 功能特性

- **数据采集**: 基于Tushare Pro的A股数据采集
- **策略框架**: 灵活的策略基类和丰富的技术指标
- **回测引擎**: 事件驱动回测，支持佣金、滑点模拟
- **风控模块**: 仓位控制、止损止盈、风险监控
- **交易接口**: 券商接口抽象，支持实盘对接

## 项目结构

```
quant-system/
├── pyquant/                    # Python核心包
│   ├── config.py               # 配置管理
│   ├── data/                   # 数据模块
│   ├── strategy/               # 策略模块
│   ├── backtest/               # 回测模块
│   └── trade/                  # 交易模块
├── scripts/                    # 脚本
├── config/                     # 配置
├── tests/                      # 测试
├── pyproject.toml
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```bash
cd quant-system
pip install -r requirements.txt
```

或使用 Poetry:

```bash
poetry install
```

### 2. 配置

复制配置文件并修改:

```bash
cp config/config.example.yaml config/config.yaml
```

编辑 `config/config.yaml`:

```yaml
database:
  host: localhost
  port: 5432
  name: quant
  user: postgres
  password: your_password  # 修改为实际密码

tushare:
  token: your_tushare_token  # 修改为实际Token
```

或通过环境变量配置:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=quant
export DB_USER=postgres
export DB_PASSWORD=your_password
export TUSHARE_TOKEN=your_token
```

### 3. 初始化数据库

确保 PostgreSQL 已安装并运行:

```bash
python scripts/init_db.py
```

### 4. 更新数据

```bash
# 更新全部数据
python scripts/update_data.py

# 仅更新股票基础信息
python scripts/update_data.py --task basic

# 更新指定股票K线
python scripts/update_data.py --task kline --code 000001.SZ
```

### 5. 运行测试

```bash
pytest tests/
```

## 使用示例

### 策略开发

```python
from pyquant.strategy.base import BaseStrategy, Signal, SignalType
from pyquant.strategy.indicators import moving_average

class MyStrategy(BaseStrategy):
    def generate_signals(self, data=None):
        if data is not None:
            self.set_data(data)

        df = self._data.copy()
        df["ma5"] = moving_average(df["close"], 5)
        df["ma20"] = moving_average(df["close"], 20)

        signals = []
        for i in range(1, len(df)):
            # 金叉买入
            if df.iloc[i]["ma5"] > df.iloc[i]["ma20"]:
                signals.append(Signal(
                    ts_code=df.iloc[i]["ts_code"],
                    signal_type=SignalType.BUY,
                    date=df.iloc[i]["trade_date"],
                ))
        return signals
```

### 回测

```python
from pyquant.strategy.examples import MAStrategy
from pyquant.backtest import BacktestEngine, BacktestConfig
import pandas as pd

# 准备数据
data = pd.read_csv("your_data.csv")

# 创建策略和引擎
strategy = MAStrategy(short_period=5, long_period=20)
engine = BacktestEngine(strategy)

# 运行回测
report = engine.run(data)

# 打印报告
report.print_summary()
```

## 技术指标

支持的技术指标:

- **MA**: 简单移动平均线
- **EMA**: 指数移动平均线
- **MACD**: 指数平滑异同移动平均线
- **RSI**: 相对强弱指标
- **KDJ**: 随机指标
- **BOLL**: 布林带
- **ATR**: 平均真实波幅
- **OBV**: 能量潮
- **WR**: 威廉指标
- **CCI**: 顺势指标

## 数据库表

| 表名 | 说明 |
|------|------|
| stock_basic | 股票基础信息 |
| daily_kline | 日K线数据 |
| adj_factor | 复权因子 |
| trade_calendar | 交易日历 |

## 环境要求

- Python 3.9+
- PostgreSQL 12+
- Redis (可选)

## License

MIT