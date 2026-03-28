# -*- coding: utf-8 -*-
"""
任务管理 API
"""
from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel
import subprocess
from pathlib import Path

router = APIRouter(prefix="/tasks", tags=["tasks"])

# 任务目录
TASKS_DIR = Path(__file__).parent.parent.parent / "tasks"


class TaskInfo(BaseModel):
    """任务信息"""
    id: str
    name: str
    priority: str
    status: str
    created_date: str
    estimated_hours: str
    description: str = ""


class TaskDetail(TaskInfo):
    """任务详情"""
    acceptance_criteria: List[str] = []
    verification_steps: List[str] = []
    related_files: List[str] = []


class TaskStats(BaseModel):
    """任务统计"""
    total: int
    pending: int
    completed: int
    completion_rate: float


@router.get("", response_model=List[TaskInfo])
async def list_tasks(status: Optional[str] = "all"):
    """获取任务列表"""
    from scripts.task_manager import TaskManager
    manager = TaskManager()
    tasks = manager.list_tasks(status)
    return tasks


@router.get("/stats", response_model=TaskStats)
async def get_task_stats():
    """获取任务统计"""
    from scripts.task_manager import TaskManager
    manager = TaskManager()
    stats = manager.get_stats()
    return TaskStats(**stats)


@router.get("/{task_id}", response_model=TaskDetail)
async def get_task(task_id: str):
    """获取任务详情"""
    from scripts.task_manager import TaskManager
    manager = TaskManager()
    task = manager.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    # 解析任务文件的详细内容
    task_file = None
    for f in (TASKS_DIR / "pending").glob(f"{task_id}-*.md"):
        task_file = f
        break
    if not task_file:
        for f in (TASKS_DIR / "completed").glob(f"{task_id}-*.md"):
            task_file = f
            break

    if not task_file:
        raise HTTPException(status_code=404, detail="任务文件不存在")

    content = task_file.read_text(encoding="utf-8")

    # 解析验收标准
    acceptance_criteria = []
    verification_steps = []
    related_files = []

    section = None
    for line in content.split("\n"):
        if "## 验收标准" in line:
            section = "acceptance"
        elif "## 前端验证步骤" in line:
            section = "verification"
        elif "## 相关文件" in line:
            section = "files"
        elif line.startswith("## "):
            section = None
        elif section == "acceptance" and line.strip().startswith(tuple("123456789")):
            acceptance_criteria.append(line.strip()[2:].strip())
        elif section == "verification" and line.strip().startswith(tuple("123456789-[]")):
            verification_steps.append(line.strip()[2:].strip() if line.strip().startswith("- [") else line.strip())
        elif section == "files" and line.strip().startswith("-"):
            related_files.append(line.strip()[1:].strip())

    return TaskDetail(
        id=task["id"],
        name=task["name"],
        priority=task["priority"],
        status=task["status"],
        created_date=task["created_date"],
        estimated_hours=task.get("estimated_hours", ""),
        description=task.get("description", ""),
        acceptance_criteria=acceptance_criteria,
        verification_steps=verification_steps,
        related_files=related_files,
    )


@router.post("/{task_id}/complete")
async def complete_task(task_id: str):
    """标记任务为完成"""
    from scripts.task_manager import TaskManager
    manager = TaskManager()

    if not manager.complete_task(task_id):
        raise HTTPException(status_code=404, detail="任务不存在")

    return {"message": f"任务 {task_id} 已完成"}


@router.post("/{task_id}/run")
async def run_task(task_id: str):
    """执行任务"""
    # 这里可以集成 Claude Code 自动执行
    return {
        "message": f"任务 {task_id} 已提交执行",
        "task_id": task_id,
    }
