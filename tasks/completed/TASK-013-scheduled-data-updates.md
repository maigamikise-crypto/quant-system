# Task 013: Scheduled Data Updates

## 任务信息
- **任务 ID**: TASK-013
- **优先级**: medium
- **预计工时**: 2-3 小时
- **创建日期**: 2026-03-22
- **状态**: pending

## 任务描述

为数据更新添加定时调度功能，使系统能够自动在每天收盘后更新数据。当前数据更新需要手动触发，不利于系统的自动化运维。

### 目标
- 集成 APScheduler 定时任务
- 支持每日收盘后自动更新
- 记录更新任务状态到数据库
- 提供前端查看调度状态

## 实现步骤

### 1. 创建调度状态模型

**文件**: `pyquant/data/models.py` (修改)

```python
class DataUpdateLog(Base):
    """数据更新日志"""
    __tablename__ = "data_update_logs"

    id = Column(Integer, primary_key=True)
    task_name = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False)  # running/success/failed
    records_updated = Column(Integer, default=0)
    error_message = Column(String(1000))
    started_at = Column(DateTime, default=datetime.now)
    finished_at = Column(DateTime)
```

### 2. 创建调度服务

**文件**: `backend/services/scheduler_service.py` (新建)

- 初始化 APScheduler
- 添加每日数据更新任务
- 记录任务执行日志
- 提供 API 查询调度状态

### 3. 修改系统路由

**文件**: `backend/routers/system.py` (修改)

- 添加获取调度状态接口
- 添加手动触发调度接口
- 添加启用/禁用调度接口

### 4. 前端 - 数据管理页面

**文件**: `frontend/src/pages/DataManagement.tsx` (新建)

- 显示数据统计
- 显示最近更新记录
- 手动触发更新按钮
- 调度状态显示

## 验收标准

1. 每日定时自动执行数据更新
2. 更新日志记录到数据库
3. 前端可查看更新状态
4. 支持手动触发更新
5. Docker 部署成功

## 前端验证步骤

1. 启动 Docker：`docker-compose up -d --build`
2. 访问 `http://localhost:3000/data`
3. 验证：
   - [ ] 显示数据统计信息
   - [ ] 显示最近更新记录
   - [ ] 手动触发更新成功
   - [ ] 调度状态正确显示

## 相关文件

- `pyquant/data/models.py` (修改)
- `backend/services/scheduler_service.py` (新建)
- `backend/main.py` (修改)
- `backend/routers/system.py` (修改)
- `frontend/src/pages/DataManagement.tsx` (新建)
- `frontend/src/App.tsx` (修改)
- `frontend/src/components/layout/Sidebar.tsx` (修改)