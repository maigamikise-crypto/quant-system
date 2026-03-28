# -*- coding: utf-8 -*-
"""
数据更新调度服务

使用 APScheduler 实现定时数据更新
"""
from datetime import datetime
from typing import Optional, List, Dict
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.pool import ThreadPoolExecutor
from sqlalchemy import select, desc

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pyquant.data.database import get_engine, get_session
from pyquant.data.models import DataUpdateLog
from pyquant.data.updater import DataUpdater


class SchedulerService:
    """数据更新调度服务"""

    _instance: Optional['SchedulerService'] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self.scheduler: Optional[BackgroundScheduler] = None
        self._running = False
        self._initialized = True

    def start(self) -> None:
        """启动调度器"""
        if self._running:
            return

        # 配置调度器 - 使用内存存储避免序列化问题
        executors = {
            'default': ThreadPoolExecutor(1)
        }

        self.scheduler = BackgroundScheduler(
            executors=executors,
            timezone='Asia/Shanghai'
        )

        # 添加每日数据更新任务 (收盘后 17:00)
        self.scheduler.add_job(
            self.run_daily_update,
            CronTrigger(hour=17, minute=0),
            id='daily_data_update',
            name='每日数据更新',
            replace_existing=True
        )

        self.scheduler.start()
        self._running = True
        print(f"调度器已启动: {datetime.now()}")

    def stop(self) -> None:
        """停止调度器"""
        if self.scheduler and self._running:
            self.scheduler.shutdown()
            self._running = False
            print(f"调度器已停止: {datetime.now()}")

    def is_running(self) -> bool:
        """检查调度器状态"""
        return self._running

    def get_jobs(self) -> List[Dict]:
        """获取所有调度任务"""
        if not self.scheduler:
            return []

        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run_time": str(job.next_run_time) if job.next_run_time else None,
                "trigger": str(job.trigger),
            })
        return jobs

    def run_daily_update(self) -> Dict:
        """
        执行每日数据更新

        Returns:
            更新结果
        """
        log_id = None
        session = None

        try:
            # 创建更新日志
            session = get_session()
            log = DataUpdateLog(
                task_name="daily_data_update",
                status="running",
                started_at=datetime.now()
            )
            session.add(log)
            session.commit()
            log_id = log.id

            # 执行更新
            updater = DataUpdater()
            results = updater.daily_update()

            # 计算总更新记录数
            total_records = sum(v for v in results.values() if isinstance(v, int))

            # 更新日志状态
            log.status = "success"
            log.records_updated = total_records
            log.finished_at = datetime.now()
            session.commit()

            return {
                "success": True,
                "log_id": log_id,
                "records_updated": total_records,
                "details": results
            }

        except Exception as e:
            error_msg = str(e)
            print(f"数据更新失败: {error_msg}")

            # 更新日志状态为失败
            if session and log_id:
                try:
                    log = session.get(DataUpdateLog, log_id)
                    if log:
                        log.status = "failed"
                        log.error_message = error_msg[:2000]
                        log.finished_at = datetime.now()
                        session.commit()
                except Exception:
                    pass

            return {
                "success": False,
                "log_id": log_id,
                "error": error_msg
            }

        finally:
            if session:
                session.close()

    def trigger_update(self) -> Dict:
        """
        手动触发更新

        Returns:
            更新结果
        """
        return self.run_daily_update()

    def get_update_logs(
        self,
        limit: int = 20,
        status: Optional[str] = None
    ) -> List[Dict]:
        """
        获取更新日志

        Args:
            limit: 返回数量限制
            status: 状态过滤

        Returns:
            日志列表
        """
        session = get_session()
        try:
            query = select(DataUpdateLog).order_by(desc(DataUpdateLog.started_at))

            if status:
                query = query.where(DataUpdateLog.status == status)

            query = query.limit(limit)
            logs = session.execute(query).scalars().all()

            return [
                {
                    "id": log.id,
                    "task_name": log.task_name,
                    "status": log.status,
                    "records_updated": log.records_updated,
                    "error_message": log.error_message,
                    "started_at": str(log.started_at) if log.started_at else None,
                    "finished_at": str(log.finished_at) if log.finished_at else None,
                    "duration_seconds": (
                        (log.finished_at - log.started_at).total_seconds()
                        if log.finished_at and log.started_at else None
                    )
                }
                for log in logs
            ]
        finally:
            session.close()

    def get_latest_log(self) -> Optional[Dict]:
        """获取最近的更新日志"""
        logs = self.get_update_logs(limit=1)
        return logs[0] if logs else None


# 全局调度服务实例
_scheduler_service: Optional[SchedulerService] = None


def get_scheduler() -> SchedulerService:
    """获取调度服务实例"""
    global _scheduler_service
    if _scheduler_service is None:
        _scheduler_service = SchedulerService()
    return _scheduler_service