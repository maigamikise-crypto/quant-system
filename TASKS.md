# 量化项目任务技能系统

## 概述

本系统用于管理量化项目的开发任务，基于 `docs/quant_projects_comparison.md` 对比分析文档，拆解出可执行的细化任务。

## 目录结构

```
quant-system/
├── skills.md                     # 技能文档（任务参考指南）
├── tasks/
│   ├── pending/                  # 待处理任务
│   ├── completed/                # 已完成任务
│   │   ├── TASK-001-strategy-store.md
│   │   ├── TASK-002-strategy-params.md
│   │   ├── TASK-003-data-manager.md
│   │   ├── TASK-004-backtest-charts.md
│   │   └── TASK-005-backtest-visualization.md
│   └── templates/                # 任务模板
│       └── task-template.md
├── scripts/
│   ├── run_task.sh               # 任务执行脚本
│   └── task_manager.py           # 任务管理工具
└── docs/
    ├── quant_projects_comparison.md  # 对比分析文档
    └── implementations/              # 实现报告
```

## 快速开始

### 1. 查看任务列表

访问前端任务中心：
```
http://localhost:3000/tasks
```

### 2. 执行任务

```bash
# 查看任务列表
python3 scripts/task_manager.py

# 执行指定任务
./scripts/run_task.sh TASK-001
```

### 3. 创建新任务

基于 `tasks/templates/task-template.md` 创建新任务文件。

## 任务列表

### 待处理任务

暂无待处理任务

### 已完成任务

| 任务 ID | 名称 | 完成日期 |
|--------|------|----------|
| TASK-001 | 策略商店 - 策略列表页面增强 | 2026-03-05 |
| TASK-004 | 回测图表优化 | 2026-03-06 |
| TASK-002 | 双均线策略增强 - 添加参数配置 | 2026-03-08 |
| TASK-003 | 数据管理器 - 数据更新状态接口 | 2026-03-09 |
| TASK-005 | 回测结果可视化 - 详细回测报告 | 2026-03-09 |
| TASK-006 | 策略回测排行榜 | 2026-03-09 |
| TASK-007 | 实盘交易模块 - Broker 抽象层与模拟交易 | 2026-03-09 |
| TASK-008 | 因子研究平台 - 多因子 IC/IR 分析框架 | 2026-03-15 |
| TASK-009 | 回测报告 - 风险指标与收益分析 | 2026-03-20 |
| TASK-010 | K线图表增强 - TradingView 风格 | 2026-03-20 |

## 任务执行流程

1. **读取任务**：从 `tasks/pending/` 中获取任务详情
2. **执行开发**：按任务文件中的"实现步骤"进行开发
3. **Docker 部署**：运行 `docker-compose up -d` 部署
4. **前端验证**：访问指定 URL 验证功能
5. **标记完成**：将任务移到 `tasks/completed/`

## 前端验证

每个任务都有详细的验证步骤，通常包括：

1. 启动 Docker：`docker-compose up -d`
2. 访问指定页面（如 `http://localhost:3000/tasks`）
3. 检查功能是否正常工作

## API 端点

任务系统提供以下 API 端点：

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/tasks` | GET | 获取任务列表 |
| `/api/tasks/stats` | GET | 获取任务统计 |
| `/api/tasks/{id}` | GET | 获取任务详情 |
| `/api/tasks/{id}/complete` | POST | 标记任务完成 |
| `/api/tasks/{id}/run` | POST | 执行任务 |

数据管理提供以下 API 端点：

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/data/stats` | GET | 获取数据统计信息 |
| `/api/data/coverage` | GET | 获取数据覆盖范围 |
| `/api/data/update-status` | GET | 获取数据更新状态 |

交易提供以下 API 端点：

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/trade/order` | POST | 下单 |
| `/api/trade/order/{id}` | DELETE | 撤单 |
| `/api/trade/order/{id}` | GET | 查询订单 |
| `/api/trade/orders` | GET | 获取订单列表 |
| `/api/trade/positions` | GET | 获取持仓 |
| `/api/trade/account` | GET | 获取账户资金 |
| `/api/trade/trades` | GET | 获取当日成交 |

## 技能参考

参考 `skills.md` 了解：
- 已完成的功能模块
- 待开发的任务池
- 项目技术架构

## 对比分析

基于 `docs/quant_projects_comparison.md`，我们的差异化定位：

| 维度 | 本项目定位 |
|------|-----------|
| 目标用户 | A 股个人量化投资者 |
| 核心价值 | 开箱即用的 A 股量化系统 |
| 技术特色 | 现代 Web 技术栈，前后端分离 |
| 市场定位 | A 股专用，轻量级，易部署 |

## 开发规范

### 任务命名
- 格式：`TASK-XXX-description.md`
- 描述使用短横线分隔的小写英文

### 任务粒度
- 每个任务应该在 2-4 小时内完成
- 任务应该有明确的验收标准
- 任务应该包含前端可验证的功能

### 任务文档
每个任务文件应包含：
- 任务信息（ID、优先级、工时）
- 任务描述和目标
- 实现步骤
- 验收标准
- 前端验证步骤
- 相关文件列表

## 故障排除

### 任务 API 无法访问
确保后端服务正常运行：
```bash
docker-compose logs backend
```

### 前端页面不显示任务
检查 API 连接和 CORS 设置。

### Docker 部署失败
```bash
docker-compose down
docker-compose up -d
```

## 更新日志

- 2026-03-09: 完成 TASK-007
  - 添加模拟交易功能
  - Broker 抽象层和 PaperBroker 实现
  - 交易 API 和前端交易页面
- 2026-03-09: 完成 TASK-006
  - 策略回测排行榜
  - 多维度排序和策略对比功能
- 2026-03-09: 完成 TASK-005
  - 添加回测结果可视化功能
  - 月度收益热力图组件
  - 交易统计和持仓分析面板
  - 重构回测报告页面布局
- 2026-03-09: 完成 TASK-003
  - 添加数据管理 API (`/api/data/*`)
  - 前端 Dashboard 显示数据覆盖率
  - 实现数据覆盖范围查询
- 2026-03-05: 创建任务技能系统
  - 添加任务管理后端 API
  - 添加任务中心前端页面
  - 创建 3 个初始任务
