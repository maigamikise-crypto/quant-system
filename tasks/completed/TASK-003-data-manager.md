# Task 003: 数据管理器 - 数据更新状态接口

## 任务信息
- **任务 ID**: TASK-003
- **优先级**: 中
- **预计工时**: 2 小时
- **创建日期**: 2026-03-05
- **状态**: pending

## 任务描述

根据量化项目对比文档，本项目在"数据管理"方面需要增强。对比 vnpy 的数据管理模块，本任务实现数据更新状态查询接口，让用户了解当前数据的覆盖范围。

### 目标
1. 添加数据覆盖范围查询接口
2. 添加数据更新统计接口
3. 前端展示数据统计信息

## 实现步骤

### 1. 后端 API 支持

创建 `backend/routers/data.py`：

```python
@router.get("/data/stats")
async def get_data_stats():
    """获取数据统计信息"""
    pass

@router.get("/data/coverage")
async def get_data_coverage(ts_code: Optional[str] = None):
    """获取数据覆盖范围"""
    pass
```

### 2. 数据服务

创建 `backend/services/data_service.py`：
- 查询数据库中 K 线数据的日期范围
- 统计股票数量
- 统计 K 线数据条数

### 3. 前端展示

在 Dashboard 页面添加数据统计卡片：
- 覆盖股票数量
- K 线数据总量
- 最后更新日期
- 数据日期范围

## 验收标准

1. 后端提供 `/api/data/stats` 接口
2. 后端提供 `/api/data/coverage` 接口
3. 前端 Dashboard 显示数据统计
4. 数据准确反映数据库状态

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d`
2. 访问 `http://localhost:3000/`
3. 验证功能：
   - [ ] 显示股票数量统计
   - [ ] 显示 K 线数据总量
   - [ ] 显示数据日期范围（最早和最新日期）
   - [ ] 显示最后更新时间

## 技术栈

- 后端：FastAPI, SQLAlchemy
- 前端：React + TypeScript
- 数据库：PostgreSQL

## 相关文件

- `backend/routers/data.py` (新建)
- `backend/services/data_service.py` (新建)
- `backend/schemas/data.py` (新建)
- `frontend/src/pages/Dashboard.tsx`
- `pyquant/data/database.py`

## 备注

此任务是数据管理功能的基础，后续可以添加定时更新、数据补全等功能。
