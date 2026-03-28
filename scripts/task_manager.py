# -*- coding: utf-8 -*-
"""
任务管理器

用于管理量化项目的开发任务
"""
import os
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict


@dataclass
class Task:
    """任务数据类"""
    id: str
    name: str
    priority: str  # high/medium/low
    status: str  # pending/in_progress/completed
    created_date: str
    estimated_hours: str
    description: str
    acceptance_criteria: List[str]
    verification_steps: List[str]
    related_files: List[str]


class TaskManager:
    """任务管理器"""

    def __init__(self, base_dir: str = None):
        if base_dir is None:
            base_dir = Path(__file__).parent.parent
        self.base_dir = Path(base_dir)
        self.tasks_dir = self.base_dir / "tasks"
        self.pending_dir = self.tasks_dir / "pending"
        self.completed_dir = self.tasks_dir / "completed"
        self.templates_dir = self.tasks_dir / "templates"

        # 确保目录存在
        self.pending_dir.mkdir(parents=True, exist_ok=True)
        self.completed_dir.mkdir(parents=True, exist_ok=True)
        self.templates_dir.mkdir(parents=True, exist_ok=True)

    def list_tasks(self, status: str = "all") -> List[Dict]:
        """列出所有任务"""
        tasks = []

        if status in ["pending", "all"]:
            for f in self.pending_dir.glob("TASK-*.md"):
                task = self._parse_task_file(f)
                task["status"] = "pending"
                tasks.append(task)

        if status in ["completed", "all"]:
            for f in self.completed_dir.glob("TASK-*.md"):
                task = self._parse_task_file(f)
                task["status"] = "completed"
                tasks.append(task)

        return sorted(tasks, key=lambda x: x["id"])

    def get_task(self, task_id: str) -> Optional[Dict]:
        """获取任务详情"""
        # 先在 pending 中查找
        for f in self.pending_dir.glob(f"{task_id}-*.md"):
            return self._parse_task_file(f)

        # 再在 completed 中查找
        for f in self.completed_dir.glob(f"{task_id}-*.md"):
            return self._parse_task_file(f)

        return None

    def complete_task(self, task_id: str) -> bool:
        """标记任务为完成"""
        task_file = None
        for f in self.pending_dir.glob(f"{task_id}-*.md"):
            task_file = f
            break

        if not task_file:
            return False

        # 移动到 completed 目录
        dest = self.completed_dir / task_file.name
        task_file.rename(dest)
        return True

    def create_task(self, task: Task) -> str:
        """创建新任务"""
        filename = f"{task.id}-{task.name.lower().replace(' ', '-')}.md"
        filepath = self.pending_dir / filename

        content = self._generate_task_content(task)
        filepath.write_text(content, encoding="utf-8")

        return str(filepath)

    def _parse_task_file(self, filepath: Path) -> Dict:
        """解析任务文件"""
        content = filepath.read_text(encoding="utf-8")
        lines = content.split("\n")

        task = {
            "id": "",
            "name": "",
            "priority": "",
            "created_date": "",
            "description": "",
        }

        in_description = False
        description_lines = []

        for line in lines:
            if line.startswith("# Task"):
                task["name"] = line.replace("# Task ", "").split(":")[-1].strip()
            elif "**任务 ID**" in line:
                # 提取冒号后的内容作为ID
                task["id"] = line.split(":")[-1].strip()
            elif "**优先级**" in line:
                task["priority"] = line.split(":")[-1].strip()
            elif "**创建日期**" in line:
                task["created_date"] = line.split(":")[-1].strip()
            elif line.startswith("## 任务描述"):
                in_description = True
            elif in_description and line.startswith("##"):
                in_description = False
                task["description"] = "\n".join(description_lines).strip()
            elif in_description:
                description_lines.append(line)

        return task

    def _generate_task_content(self, task: Task) -> str:
        """生成任务文件内容"""
        return f"""# Task {task.id}: {task.name}

## 任务信息
- **任务 ID**: {task.id}
- **优先级**: {task.priority}
- **预计工时**: {task.estimated_hours}
- **创建日期**: {task.created_date}
- **状态**: pending

## 任务描述

{task.description}

## 验收标准

""" + "\n".join(f"{i+1}. {c}" for i, c in enumerate(task.验收标准)) + f"""

## 前端验证步骤

""" + "\n".join(f"{i+1}. {s}" for i, s in enumerate(task.前端验证步骤)) + f"""

## 相关文件

""" + "\n".join(f"- {f}" for f in task.相关文件) + """
"""

    def get_stats(self) -> Dict:
        """获取任务统计"""
        pending = len(list(self.pending_dir.glob("TASK-*.md")))
        completed = len(list(self.completed_dir.glob("TASK-*.md")))

        return {
            "total": pending + completed,
            "pending": pending,
            "completed": completed,
            "completion_rate": completed / (pending + completed) * 100 if (pending + completed) > 0 else 0,
        }


if __name__ == "__main__":
    manager = TaskManager()

    print("=== 任务统计 ===")
    stats = manager.get_stats()
    print(f"总任务数：{stats['total']}")
    print(f"待处理：{stats['pending']}")
    print(f"已完成：{stats['completed']}")
    print(f"完成率：{stats['completion_rate']:.1f}%")

    print("\n=== 待处理任务 ===")
    tasks = manager.list_tasks(status="pending")
    for task in tasks:
        print(f"  {task['id']}: {task['name']}")
