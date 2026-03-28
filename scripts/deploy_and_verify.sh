#!/bin/bash
# -*- coding: utf-8 -*-
"""
部署和验证脚本

用法:
    ./scripts/deploy_and_verify.sh

功能:
    1. 使用 Docker Compose 部署服务
    2. 等待服务启动
    3. 自动打开前端页面
"""

set -e

echo "======================================"
echo "量化系统 - 部署和验证"
echo "======================================"

# 停止现有服务
echo "正在停止现有服务..."
docker-compose down 2>/dev/null || true

# 启动服务
echo "正在启动服务..."
docker-compose up -d

echo ""
echo "等待服务启动..."
sleep 10

# 检查服务状态
echo ""
echo "======================================"
echo "服务状态"
echo "======================================"
docker-compose ps

# 检查后端健康状态
echo ""
echo "检查后端健康状态..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✓ 后端服务正常"
else
    echo "✗ 后端服务异常，请检查日志：docker-compose logs backend"
fi

# 检查前端服务
echo ""
echo "检查前端服务..."
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "✓ 前端服务正常"
else
    echo "✗ 前端服务异常，请检查日志：docker-compose logs frontend"
fi

# 检查任务 API
echo ""
echo "检查任务 API..."
TASK_API=$(curl -s http://localhost:8000/api/tasks 2>/dev/null || echo "[]")
if [ "$TASK_API" != "[]" ]; then
    echo "✓ 任务 API 正常"
else
    echo "✗ 任务 API 异常，请检查日志：docker-compose logs backend"
fi

echo ""
echo "======================================"
echo "访问地址"
echo "======================================"
echo "前端首页：http://localhost:3000"
echo "任务中心：http://localhost:3000/tasks"
echo "股票列表：http://localhost:3000/stocks"
echo "回测中心：http://localhost:3000/backtest"
echo "策略管理：http://localhost:3000/strategies"
echo ""
echo "API 文档：http://localhost:8000/docs"
echo "API 根路径：http://localhost:8000/api"
echo ""
echo "======================================"
echo "任务验证步骤"
echo "======================================"
echo "1. 访问 http://localhost:3000/tasks"
echo "2. 查看任务列表是否显示"
echo "3. 点击任务查看详情"
echo "4. 查看任务统计信息"
echo ""
echo "如需查看日志：docker-compose logs -f"
echo "如需停止服务：docker-compose down"
echo ""
echo "部署完成！"
