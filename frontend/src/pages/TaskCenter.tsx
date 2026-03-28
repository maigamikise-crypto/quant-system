import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { tasksApi } from '@/services/api'
import { Badge } from '@/components/common/Badge'
import { Card } from '@/components/common/Card'
import { Button } from '@/components/common/Button'

interface TaskInfo {
  id: string
  name: string
  priority: string
  status: string
  created_date: string
  estimated_hours: string
  description: string
}

interface TaskStats {
  total: number
  pending: number
  completed: number
  completion_rate: number
}

export default function TaskCenter() {
  const [statusFilter, setStatusFilter] = useState<string>('all')

  const { data: tasks, isLoading } = useQuery<TaskInfo[]>({
    queryKey: ['tasks', statusFilter],
    queryFn: () => tasksApi.list(statusFilter),
  })

  const { data: stats } = useQuery<TaskStats>({
    queryKey: ['taskStats'],
    queryFn: () => tasksApi.getStats(),
  })

  const getPriorityBadge = (priority: string) => {
    switch (priority) {
      case '高':
        return <Badge variant="destructive">高优先级</Badge>
      case '中':
        return <Badge variant="warning">中优先级</Badge>
      case '低':
        return <Badge variant="secondary">低优先级</Badge>
      default:
        return <Badge variant="secondary">{priority}</Badge>
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'pending':
        return <Badge variant="secondary">待处理</Badge>
      case 'in_progress':
        return <Badge variant="info">进行中</Badge>
      case 'completed':
        return <Badge variant="success">已完成</Badge>
      default:
        return <Badge variant="secondary">{status}</Badge>
    }
  }

  if (isLoading) {
    return (
      <div className="text-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
        <p className="mt-2 text-gray-500">加载中...</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">任务中心</h1>
          <p className="text-gray-500 mt-1">量化项目开发任务列表</p>
        </div>
        <div className="flex gap-2">
          <Button
            variant={statusFilter === 'all' ? 'default' : 'secondary'}
            onClick={() => setStatusFilter('all')}
          >
            全部
          </Button>
          <Button
            variant={statusFilter === 'pending' ? 'default' : 'secondary'}
            onClick={() => setStatusFilter('pending')}
          >
            待处理
          </Button>
          <Button
            variant={statusFilter === 'completed' ? 'default' : 'secondary'}
            onClick={() => setStatusFilter('completed')}
          >
            已完成
          </Button>
        </div>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard title="总任务数" value={stats.total} />
          <StatCard title="待处理" value={stats.pending} variant="warning" />
          <StatCard title="进行中" value={stats.total - stats.pending - stats.completed} variant="info" />
          <StatCard title="已完成" value={stats.completed} variant="success" />
        </div>
      )}

      {/* Task List */}
      <div className="grid gap-4">
        {tasks?.map((task) => (
          <Card key={task.id} className="p-4">
            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <span className="font-mono text-sm text-gray-500">{task.id}</span>
                  {getPriorityBadge(task.priority)}
                  {getStatusBadge(task.status)}
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-1">
                  {task.name}
                </h3>
                <p className="text-gray-600 text-sm mb-2">
                  {task.description?.slice(0, 200)}
                  {task.description?.length > 200 ? '...' : ''}
                </p>
                <div className="flex flex-wrap items-center gap-4 text-sm text-gray-500">
                  <span>创建日期：{task.created_date}</span>
                  <span>预计工时：{task.estimated_hours}</span>
                </div>
              </div>
              <div className="flex sm:flex-col gap-2">
                <Link to={`/tasks/${task.id}`}>
                  <Button variant="default" size="sm">
                    查看详情
                  </Button>
                </Link>
                {task.status === 'pending' && (
                  <Button variant="success" size="sm">
                    执行任务
                  </Button>
                )}
              </div>
            </div>
          </Card>
        ))}
      </div>

      {tasks?.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          暂无任务
        </div>
      )}
    </div>
  )
}

function StatCard({
  title,
  value,
  variant = 'default',
}: {
  title: string
  value: number | string
  variant?: 'default' | 'success' | 'warning' | 'info' | 'danger'
}) {
  const getVariantClass = () => {
    switch (variant) {
      case 'success':
        return 'text-green-600'
      case 'warning':
        return 'text-yellow-600'
      case 'info':
        return 'text-blue-600'
      case 'danger':
        return 'text-red-600'
      default:
        return 'text-gray-900'
    }
  }

  return (
    <Card className="p-4 text-center">
      <p className="text-sm text-gray-500 mb-1">{title}</p>
      <p className={`text-2xl font-bold ${getVariantClass()}`}>{value}</p>
    </Card>
  )
}
