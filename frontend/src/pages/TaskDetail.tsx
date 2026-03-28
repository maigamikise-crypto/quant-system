import { useParams } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { tasksApi } from '@/services/api'
import { Card } from '@/components/common/Card'
import { Button } from '@/components/common/Button'
import { Badge } from '@/components/common/Badge'

export default function TaskDetail() {
  const { id } = useParams<{ id: string }>()

  const { data: task, isLoading } = useQuery({
    queryKey: ['taskDetail', id],
    queryFn: () => tasksApi.getDetail(id!),
    enabled: !!id,
  })

  const completeMutation = useMutation({
    mutationFn: (taskId: string) => tasksApi.complete(taskId),
    onSuccess: () => {
      alert('任务已标记为完成')
    },
  })

  const runMutation = useMutation({
    mutationFn: (taskId: string) => tasksApi.run(taskId),
    onSuccess: () => {
      alert('任务已提交执行')
    },
  })

  if (isLoading) {
    return (
      <div className="text-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
        <p className="mt-2 text-gray-500">加载中...</p>
      </div>
    )
  }

  if (!task) {
    return (
      <div className="text-center py-12 text-gray-500">
        未找到任务
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <span className="font-mono text-sm text-gray-500">{task.id}</span>
            <Badge variant={task.priority === '高' ? 'destructive' : task.priority === '中' ? 'warning' : 'secondary'}>
              {task.priority}优先级
            </Badge>
            <Badge variant={task.status === 'completed' ? 'success' : 'secondary'}>
              {task.status === 'completed' ? '已完成' : '待处理'}
            </Badge>
          </div>
          <h1 className="text-2xl font-bold text-gray-900">{task.name}</h1>
        </div>
        <div className="flex gap-2">
          {task.status !== 'completed' && (
            <>
              <Button
                variant="success"
                onClick={() => runMutation.mutate(task.id)}
              >
                执行任务
              </Button>
              <Button
                variant="default"
                onClick={() => completeMutation.mutate(task.id)}
              >
                标记完成
              </Button>
            </>
          )}
        </div>
      </div>

      {/* Task Info */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <InfoCard label="创建日期" value={task.created_date} />
        <InfoCard label="预计工时" value={task.estimated_hours} />
        <InfoCard label="状态" value={task.status} />
        <InfoCard label="优先级" value={task.priority} />
      </div>

      {/* Description */}
      <Card className="p-4">
        <h3 className="text-lg font-semibold mb-3">任务描述</h3>
        <p className="text-gray-600 whitespace-pre-wrap">{task.description}</p>
      </Card>

      {/* Acceptance Criteria */}
      {task.acceptance_criteria && task.acceptance_criteria.length > 0 && (
        <Card className="p-4">
          <h3 className="text-lg font-semibold mb-3">验收标准</h3>
          <ul className="space-y-2">
            {task.acceptance_criteria.map((criteria: string, index: number) => (
              <li key={index} className="flex items-start gap-2">
                <span className="flex-shrink-0 w-6 h-6 rounded-full bg-indigo-100 text-indigo-600 text-xs font-medium flex items-center justify-center">
                  {index + 1}
                </span>
                <span className="text-gray-600">{criteria}</span>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {/* Verification Steps */}
      {task.verification_steps && task.verification_steps.length > 0 && (
        <Card className="p-4">
          <h3 className="text-lg font-semibold mb-3">前端验证步骤</h3>
          <ol className="space-y-2 list-decimal list-inside">
            {task.verification_steps.map((step: string, index: number) => (
              <li key={index} className="text-gray-600">{step}</li>
            ))}
          </ol>
        </Card>
      )}

      {/* Related Files */}
      {task.related_files && task.related_files.length > 0 && (
        <Card className="p-4">
          <h3 className="text-lg font-semibold mb-3">相关文件</h3>
          <ul className="space-y-1">
            {task.related_files.map((file: string, index: number) => (
              <li key={index} className="text-sm font-mono text-gray-600">
                {file}
              </li>
            ))}
          </ul>
        </Card>
      )}
    </div>
  )
}

function InfoCard({ label, value }: { label: string; value: string }) {
  return (
    <Card className="p-4 text-center">
      <p className="text-sm text-gray-500 mb-1">{label}</p>
      <p className="text-lg font-semibold text-gray-900">{value}</p>
    </Card>
  )
}
