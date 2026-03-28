# Quant System Task Skills

## 概述

本项目任务技能系统，用于拆解量化功能开发任务，每次执行一个细化任务。

## 快速使用

### 使用 Claude 技能（推荐）

在 Claude Code 中直接使用 `/quant-task` 或提及 "next task"、"任务拆解" 等关键词，Claude 会自动：
1. 分析已完成任务和对比文档
2. 拆解细化下一个任务
3. 创建任务文件
4. 执行完成后部署验证

### 技能文件位置

技能定义在 `~/.claude/skills/quant-task/SKILL.md`

## 任务系统使用

### 快速开始

1. **查看任务列表**
   - 前端访问：`http://localhost:3000/tasks`
   - API 访问：`curl http://localhost:8000/api/tasks`

2. **执行任务**
   ```bash
   # 查看任务列表
   python3 scripts/task_manager.py

   # 执行指定任务
   ./scripts/run_task.sh TASK-001

   # 部署验证
   ./scripts/deploy_and_verify.sh
   ```

3. **创建新任务**
   - 复制 `tasks/templates/task-template.md`
   - 填写任务详情
   - 放入 `tasks/pending/` 目录

### 任务目录结构

```
tasks/
├── pending/                  # 待处理任务
│   ├── TASK-001-strategy-store.md
│   ├── TASK-002-strategy-params.md
│   └── TASK-003-data-manager.md
├── completed/                # 已完成任务
└── templates/                # 任务模板
```

### 任务 API

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/tasks` | GET | 获取任务列表 |
| `/api/tasks/stats` | GET | 获取任务统计 |
| `/api/tasks/{id}` | GET | 获取任务详情 |
| `/api/tasks/{id}/complete` | POST | 标记任务完成 |

### 前端页面

- 任务中心：`/tasks` - 任务列表和统计
- 任务详情：`/tasks/{id}` - 任务详细信息

## 已完成任务参考

根据 `docs/quant_projects_comparison.md` 对比分析和已完成工作：

### 已完成 ✅

| 模块 | 功能 | 说明 |
|------|------|------|
| 数据采集 | Tushare 接口 | 日 K 线、基础信息 |
| 数据存储 | PostgreSQL | 持久化存储 |
| 技术指标 | 22 个指标 | MA/EMA/MACD/RSI/KDJ/BOLL/ATR/OBV/CCI/WR 等 |
| 策略框架 | 策略基类 | 抽象基类 + 示例策略 |
| 回测引擎 | 事件驱动 | 支持佣金/滑点/印花税 |
| 风控模块 | 仓位控制 | 止损止盈 |
| Web API | FastAPI | RESTful 接口 |
| 前端 UI | React+TS | 基础页面 |
| Broker 抽象 | 模拟/实盘 | PaperBroker/XtBroker/QMTBroker |
| 多策略组合 | 组合回测 | PortfolioBacktester |
| K 线图表 | TradingView 风格 | 十字光标/Tooltip/指标叠加/成交量 |
| 回测报告 | 风险指标分析 | 夏普/索提诺/卡尔玛比率、VaR、月度收益表 |

### 待开发任务池

根据对比文档分析，以下是待开发任务（按优先级排序）：

#### 高优先级

1. **实盘交易对接** - 对接真实券商 API
   - 模拟盘转实盘
   - 订单状态实时推送
   - 交易日志

2. **策略商店/管理** - 策略列表和管理界面
   - 策略分类展示
   - 策略参数配置
   - 策略回测排行榜

3. **回测结果可视化** - 详细回测报告图表
   - 累计收益曲线
   - 回撤曲线
   - 月度收益热力图
   - 持仓分析

#### 中优先级

4. **因子研究平台** - 多因子回测框架
   - 因子 IC/IR 分析
   - 因子相关性
   - 因子加权

5. **K 线图表增强** - TradingView 风格
   - 十字光标
   - 指标叠加
   - 画图工具

6. **数据管理器** - 数据更新和维护
   - 定时更新
   - 数据补全
   - 数据质量检查

#### 低优先级

7. **机器学习集成** - freqAI 类似功能
   - 特征工程
   - 模型训练
   - 预测信号

8. **多市场支持** - 扩展品种
   - ETF 基金
   - 可转债
   - 股指期货

## 任务拆解原则

每个任务应满足：
- 可在一个上下文窗口内完成（约 2-4 小时工作量）
- 有明确的验收标准
- 包含前端可验证的功能
- 有对应的测试用例

## 任务执行流程

### 使用技能自动执行

1. 在 Claude Code 中说 "下一个任务" 或 `/quant-task`
2. Claude 自动分析并拆解任务
3. 执行任务开发
4. 运行 `docker-compose up -d --build` 部署
5. 访问前端页面验证功能
6. 将任务移到 `tasks/completed/`

### 任务完成检查清单

**重要：每个任务完成后必须执行以下步骤：**

1. **重新部署**
   ```bash
   docker-compose up -d --build
   ```

2. **检查服务状态**
   ```bash
   docker-compose ps
   docker-compose logs --tail=50 backend
   ```

3. **前端验证**
   - 访问对应页面验证功能
   - 检查控制台是否有错误

4. **更新任务状态**
   - 将任务文件移到 `tasks/completed/`
   - 更新 `TASKS.md` 任务列表

### 手动执行

1. 读取 `tasks/pending/` 中的任务文件
2. 执行任务开发
3. 将完成的任务移到 `tasks/completed/`
4. Docker 部署验证
5. 更新任务状态

## 前端验证页面

| 功能 | URL |
|------|-----|
| 任务中心 | `http://localhost:3000/tasks` |
| 回测中心 | `http://localhost:3000/backtest` |
| 策略列表 | `http://localhost:3000/strategies` |
| 股票列表 | `http://localhost:3000/stocks` |
| 仪表盘 | `http://localhost:3000/` |
