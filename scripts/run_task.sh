#!/bin/bash
# -*- coding: utf-8 -*-
"""
任务执行脚本

用法:
    ./scripts/run_task.sh <task_id>

示例:
    ./scripts/run_task.sh TASK-001
"""

set -e

TASK_ID=$1

if [ -z "$TASK_ID" ]; then
    echo "用法：$0 <task_id>"
    echo "示例：$0 TASK-001"
    exit 1
fi

# 查找任务文件
TASK_FILE_PENDING="tasks/pending/${TASK_ID}-*.md"
TASK_FILE_COMPLETED="tasks/completed/${TASK_ID}-*.md"

if ls $TASK_FILE_PENDING 1> /dev/null 2>&1; then
    TASK_FILE=$(ls $TASK_FILE_PENDING | head -1)
    echo "找到任务文件：$TASK_FILE"
elif ls $TASK_FILE_COMPLETED 1> /dev/null 2>&1; then
    echo "任务已完成：$TASK_FILE_COMPLETED"
    exit 0
else
    echo "未找到任务文件：$TASK_ID"
    exit 1
fi

# 显示任务信息
echo "======================================"
echo "任务：$TASK_ID"
echo "======================================"
cat $TASK_FILE

# 提示用户确认
echo ""
echo "======================================"
echo "按 Enter 开始执行任务..."
read -p ""

# 提取任务文件中的关键信息
TASK_NAME=$(grep "^# Task" $TASK_FILE | head -1 | sed 's/^# Task [0-9]*: //')
echo "开始执行任务：$TASK_NAME"

# 执行 Claude Code 任务
echo "正在调用 Claude Code 执行任务..."
claude "请执行任务 $TASK_ID: $TASK_NAME

任务详情在文件：$TASK_FILE

请按照任务文件中的'实现步骤'完成开发工作。
完成后请更新任务状态并运行 Docker 部署验证。"

echo ""
echo "任务执行完成！"
echo "请将任务文件移动到 tasks/completed/ 目录"
