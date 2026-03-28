import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { systemApi, dataApi } from '@/services/api'
import clsx from 'clsx'

export default function DataManagement() {
  const queryClient = useQueryClient()

  // Data stats
  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ['dataStats'],
    queryFn: dataApi.getStats,
  })

  // Scheduler status
  const { data: schedulerStatus, isLoading: schedulerLoading } = useQuery({
    queryKey: ['schedulerStatus'],
    queryFn: systemApi.getSchedulerStatus,
    refetchInterval: 10000,
  })

  // Update logs
  const { data: logsData, isLoading: logsLoading } = useQuery({
    queryKey: ['updateLogs'],
    queryFn: () => systemApi.getUpdateLogs(20),
  })

  // Trigger update mutation
  const updateMutation = useMutation({
    mutationFn: systemApi.triggerDataUpdate,
    onSuccess: () => {
      alert('数据更新完成')
      queryClient.invalidateQueries({ queryKey: ['updateLogs'] })
      queryClient.invalidateQueries({ queryKey: ['schedulerStatus'] })
      queryClient.invalidateQueries({ queryKey: ['dataStats'] })
    },
    onError: (error: any) => {
      alert(`更新失败: ${error.message}`)
    },
  })

  // Start/Stop scheduler mutations
  const startMutation = useMutation({
    mutationFn: systemApi.startScheduler,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['schedulerStatus'] })
    },
  })

  const stopMutation = useMutation({
    mutationFn: systemApi.stopScheduler,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['schedulerStatus'] })
    },
  })

  const formatTime = (timeStr: string | null) => {
    if (!timeStr) return '-'
    return new Date(timeStr).toLocaleString('zh-CN')
  }

  const getStatusBadge = (status: string) => {
    const styles: Record<string, string> = {
      running: 'bg-blue-100 text-blue-800',
      success: 'bg-green-100 text-green-800',
      failed: 'bg-red-100 text-red-800',
    }
    const labels: Record<string, string> = {
      running: '运行中',
      success: '成功',
      failed: '失败',
    }
    return (
      <span className={clsx('px-2 py-1 rounded-full text-xs font-medium', styles[status] || 'bg-gray-100 text-gray-800')}>
        {labels[status] || status}
      </span>
    )
  }

  return (
    <div className="p-4 sm:p-6">
      {/* 页面标题 */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">数据管理</h1>
        <p className="text-gray-600">数据统计、更新调度管理</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 数据统计 */}
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">数据统计</h2>
          {statsLoading ? (
            <div className="animate-pulse space-y-3">
              <div className="h-4 bg-gray-200 rounded w-1/2"></div>
              <div className="h-4 bg-gray-200 rounded w-1/3"></div>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-500">股票总数</p>
                  <p className="text-2xl font-bold">{stats?.stocks?.total?.toLocaleString() || 0}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">K线数据</p>
                  <p className="text-2xl font-bold">{stats?.klines?.total?.toLocaleString() || 0}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">覆盖股票</p>
                  <p className="text-2xl font-bold">{stats?.coverage?.covered_stocks?.toLocaleString() || 0}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">覆盖率</p>
                  <p className="text-2xl font-bold">
                    {((stats?.coverage?.coverage_rate || 0) * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
              {stats?.coverage?.date_range && (
                <div className="pt-4 border-t">
                  <p className="text-sm text-gray-500">
                    数据范围: {stats.coverage.date_range.start} ~ {stats.coverage.date_range.end}
                  </p>
                  <p className="text-sm text-gray-500 mt-1">
                    最后更新: {stats.last_update || '-'}
                  </p>
                </div>
              )}
            </div>
          )}
        </div>

        {/* 调度器状态 */}
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">调度器状态</h2>
          {schedulerLoading ? (
            <div className="animate-pulse space-y-3">
              <div className="h-4 bg-gray-200 rounded w-1/2"></div>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div
                    className={clsx(
                      'w-3 h-3 rounded-full',
                      schedulerStatus?.running ? 'bg-green-500' : 'bg-gray-400'
                    )}
                  />
                  <span className="font-medium">
                    {schedulerStatus?.running ? '运行中' : '已停止'}
                  </span>
                </div>
                <div className="flex gap-2">
                  {schedulerStatus?.running ? (
                    <button
                      onClick={() => stopMutation.mutate()}
                      disabled={stopMutation.isPending}
                      className="btn btn-secondary text-sm"
                    >
                      停止
                    </button>
                  ) : (
                    <button
                      onClick={() => startMutation.mutate()}
                      disabled={startMutation.isPending}
                      className="btn btn-primary text-sm"
                    >
                      启动
                    </button>
                  )}
                </div>
              </div>

              {/* 定时任务列表 */}
              {schedulerStatus?.jobs && schedulerStatus.jobs.length > 0 && (
                <div className="pt-4 border-t">
                  <h3 className="text-sm font-medium text-gray-700 mb-2">定时任务</h3>
                  {schedulerStatus.jobs.map((job) => (
                    <div key={job.id} className="flex justify-between text-sm py-1">
                      <span>{job.name}</span>
                      <span className="text-gray-500">
                        下次执行: {job.next_run_time ? formatTime(job.next_run_time) : '-'}
                      </span>
                    </div>
                  ))}
                </div>
              )}

              {/* 最近更新 */}
              {schedulerStatus?.latest_update && (
                <div className="pt-4 border-t">
                  <h3 className="text-sm font-medium text-gray-700 mb-2">最近更新</h3>
                  <div className="text-sm space-y-1">
                    <div className="flex justify-between">
                      <span className="text-gray-500">状态</span>
                      {getStatusBadge(schedulerStatus.latest_update.status)}
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-500">更新记录</span>
                      <span>{schedulerStatus.latest_update.records_updated?.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-500">执行时间</span>
                      <span>{formatTime(schedulerStatus.latest_update.started_at)}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* 手动更新 */}
      <div className="card mt-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold">手动更新</h2>
            <p className="text-sm text-gray-500 mt-1">立即触发数据更新任务</p>
          </div>
          <button
            onClick={() => updateMutation.mutate()}
            disabled={updateMutation.isPending}
            className={clsx(
              'btn btn-primary',
              updateMutation.isPending && 'opacity-50 cursor-not-allowed'
            )}
          >
            {updateMutation.isPending ? '更新中...' : '立即更新'}
          </button>
        </div>
      </div>

      {/* 更新日志 */}
      <div className="card mt-6">
        <h2 className="text-lg font-semibold mb-4">更新日志</h2>
        {logsLoading ? (
          <div className="animate-pulse space-y-2">
            <div className="h-8 bg-gray-200 rounded"></div>
            <div className="h-8 bg-gray-200 rounded"></div>
          </div>
        ) : logsData?.logs && logsData.logs.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-2">任务</th>
                  <th className="text-left py-2">状态</th>
                  <th className="text-right py-2">更新记录</th>
                  <th className="text-left py-2">开始时间</th>
                  <th className="text-right py-2">耗时</th>
                </tr>
              </thead>
              <tbody>
                {logsData.logs.map((log) => (
                  <tr key={log.id} className="border-b last:border-0">
                    <td className="py-2">{log.task_name}</td>
                    <td className="py-2">{getStatusBadge(log.status)}</td>
                    <td className="text-right py-2">{log.records_updated?.toLocaleString()}</td>
                    <td className="py-2">{formatTime(log.started_at)}</td>
                    <td className="text-right py-2">
                      {log.duration_seconds ? `${log.duration_seconds.toFixed(1)}s` : '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-gray-500 text-center py-8">暂无更新日志</p>
        )}
      </div>
    </div>
  )
}