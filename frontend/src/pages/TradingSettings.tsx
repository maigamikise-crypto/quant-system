import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { tradingApi } from '@/services/api'
import type { BrokerType, TradingSettings, TradingSettingsRequest } from '@/types'
import clsx from 'clsx'

export default function TradingSettings() {
  const queryClient = useQueryClient()

  // State
  const [brokerType, setBrokerType] = useState('persistent_paper')
  const [accountId, setAccountId] = useState('default_paper_account')
  const [initialCash, setInitialCash] = useState(1000000)
  const [baseUrl, setBaseUrl] = useState('')
  const [apiKey, setApiKey] = useState('')
  const [apiSecret, setApiSecret] = useState('')
  const [commissionRate, setCommissionRate] = useState(0.0003)
  const [stampDutyRate, setStampDutyRate] = useState(0.001)
  const [minCommission, setMinCommission] = useState(5.0)
  const [enableRiskControl, setEnableRiskControl] = useState(true)

  // Fetch broker types
  const { data: brokerTypesData } = useQuery({
    queryKey: ['brokerTypes'],
    queryFn: tradingApi.getBrokerTypes,
  })

  // Fetch current settings
  const { data: settings, isLoading: settingsLoading } = useQuery({
    queryKey: ['tradingSettings'],
    queryFn: tradingApi.getSettings,
  })

  // Fetch connection status
  const { data: connectionStatus, refetch: refetchConnection } = useQuery({
    queryKey: ['connectionStatus'],
    queryFn: tradingApi.getConnectionStatus,
    refetchInterval: 5000,
  })

  // Update settings mutation
  const updateSettingsMutation = useMutation({
    mutationFn: (request: TradingSettingsRequest) => tradingApi.updateSettings(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tradingSettings'] })
      queryClient.invalidateQueries({ queryKey: ['connectionStatus'] })
      alert('设置已保存')
    },
    onError: (error: Error) => {
      alert(`保存失败: ${error.message}`)
    },
  })

  // Connect mutation
  const connectMutation = useMutation({
    mutationFn: tradingApi.connect,
    onSuccess: (data) => {
      refetchConnection()
      alert(data.message)
    },
    onError: (error: Error) => {
      alert(`连接失败: ${error.message}`)
    },
  })

  // Disconnect mutation
  const disconnectMutation = useMutation({
    mutationFn: tradingApi.disconnect,
    onSuccess: () => {
      refetchConnection()
      alert('已断开连接')
    },
  })

  // Load settings into state when data arrives
  useEffect(() => {
    if (settings) {
      setBrokerType(settings.broker_type)
      setAccountId(settings.account_id)
      setInitialCash(settings.initial_cash)
      setBaseUrl(settings.base_url || '')
      setApiKey(settings.api_key || '')
      setCommissionRate(settings.commission_rate)
      setStampDutyRate(settings.stamp_duty_rate)
      setMinCommission(settings.min_commission)
      setEnableRiskControl(settings.enable_risk_control)
    }
  }, [settings])

  // Handle save settings
  const handleSave = () => {
    const request: TradingSettingsRequest = {
      broker_type: brokerType,
      account_id: accountId,
      initial_cash: initialCash,
      base_url: baseUrl || undefined,
      api_key: apiKey || undefined,
      api_secret: apiSecret || undefined,
      commission_rate: commissionRate,
      stamp_duty_rate: stampDutyRate,
      min_commission: minCommission,
      enable_risk_control: enableRiskControl,
    }
    updateSettingsMutation.mutate(request)
  }

  // Get broker type info
  const getBrokerTypeInfo = (type: string): BrokerType | undefined => {
    return brokerTypesData?.brokers.find((b) => b.type === type)
  }

  return (
    <div className="p-4 sm:p-6">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">交易设置</h1>
        <p className="text-gray-600">配置交易券商和参数</p>
      </div>

      {/* Connection Status Card */}
      <div className="card mb-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div
              className={clsx(
                'w-3 h-3 rounded-full',
                connectionStatus?.is_connected ? 'bg-green-500' : 'bg-gray-400'
              )}
            />
            <div>
              <p className="font-medium">
                {connectionStatus?.is_connected ? '已连接' : '未连接'}
              </p>
              <p className="text-sm text-gray-500">
                券商类型: {getBrokerTypeInfo(connectionStatus?.broker_type || '')?.name || connectionStatus?.broker_type}
              </p>
            </div>
          </div>
          <div className="flex gap-2">
            {connectionStatus?.is_connected ? (
              <button
                onClick={() => disconnectMutation.mutate()}
                disabled={disconnectMutation.isPending}
                className="btn btn-secondary text-sm"
              >
                断开连接
              </button>
            ) : (
              <button
                onClick={() => connectMutation.mutate()}
                disabled={connectMutation.isPending}
                className="btn btn-primary text-sm"
              >
                连接
              </button>
            )}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Broker Configuration */}
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">券商配置</h2>

          {settingsLoading ? (
            <div className="animate-pulse space-y-3">
              <div className="h-10 bg-gray-200 rounded"></div>
              <div className="h-10 bg-gray-200 rounded"></div>
            </div>
          ) : (
            <div className="space-y-4">
              {/* Broker Type */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  券商类型
                </label>
                <select
                  value={brokerType}
                  onChange={(e) => setBrokerType(e.target.value)}
                  className="input w-full"
                >
                  {brokerTypesData?.brokers.map((broker) => (
                    <option key={broker.type} value={broker.type}>
                      {broker.name}
                      {broker.requires_connection ? ' (需连接)' : ''}
                    </option>
                  ))}
                </select>
              </div>

              {/* Account ID */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  账户ID
                </label>
                <input
                  type="text"
                  value={accountId}
                  onChange={(e) => setAccountId(e.target.value)}
                  className="input w-full"
                  placeholder="输入账户ID"
                />
              </div>

              {/* Initial Cash (for paper trading) */}
              {(brokerType === 'paper' || brokerType === 'persistent_paper' || brokerType === 'mock') && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    初始资金
                  </label>
                  <input
                    type="number"
                    value={initialCash}
                    onChange={(e) => setInitialCash(Number(e.target.value))}
                    className="input w-full"
                  />
                </div>
              )}

              {/* HTTP Broker Settings */}
              {(brokerType === 'qmt' || brokerType === 'xtquant') && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      API 地址
                    </label>
                    <input
                      type="text"
                      value={baseUrl}
                      onChange={(e) => setBaseUrl(e.target.value)}
                      className="input w-full"
                      placeholder="http://localhost:9000"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      API Key
                    </label>
                    <input
                      type="text"
                      value={apiKey}
                      onChange={(e) => setApiKey(e.target.value)}
                      className="input w-full"
                      placeholder="可选"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      API Secret
                    </label>
                    <input
                      type="password"
                      value={apiSecret}
                      onChange={(e) => setApiSecret(e.target.value)}
                      className="input w-full"
                      placeholder="可选"
                    />
                  </div>
                </>
              )}
            </div>
          )}
        </div>

        {/* Trading Parameters */}
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">交易参数</h2>

          <div className="space-y-4">
            {/* Commission Rate */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                佣金费率
              </label>
              <div className="flex items-center gap-2">
                <input
                  type="number"
                  value={commissionRate}
                  onChange={(e) => setCommissionRate(Number(e.target.value))}
                  step="0.0001"
                  className="input flex-1"
                />
                <span className="text-sm text-gray-500">
                  ({(commissionRate * 10000).toFixed(2)}‱)
                </span>
              </div>
            </div>

            {/* Stamp Duty Rate */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                印花税率 (仅卖出)
              </label>
              <div className="flex items-center gap-2">
                <input
                  type="number"
                  value={stampDutyRate}
                  onChange={(e) => setStampDutyRate(Number(e.target.value))}
                  step="0.0001"
                  className="input flex-1"
                />
                <span className="text-sm text-gray-500">
                  ({(stampDutyRate * 1000).toFixed(1)}‰)
                </span>
              </div>
            </div>

            {/* Min Commission */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                最低佣金 (元)
              </label>
              <input
                type="number"
                value={minCommission}
                onChange={(e) => setMinCommission(Number(e.target.value))}
                step="0.5"
                className="input w-full"
              />
            </div>

            {/* Risk Control */}
            <div className="flex items-center justify-between">
              <label className="text-sm font-medium text-gray-700">
                启用风控
              </label>
              <button
                onClick={() => setEnableRiskControl(!enableRiskControl)}
                className={clsx(
                  'relative inline-flex h-6 w-11 items-center rounded-full transition-colors',
                  enableRiskControl ? 'bg-primary-600' : 'bg-gray-300'
                )}
              >
                <span
                  className={clsx(
                    'inline-block h-4 w-4 transform rounded-full bg-white transition-transform',
                    enableRiskControl ? 'translate-x-6' : 'translate-x-1'
                  )}
                />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Save Button */}
      <div className="mt-6 flex justify-end gap-3">
        <button
          onClick={handleSave}
          disabled={updateSettingsMutation.isPending}
          className={clsx(
            'btn btn-primary',
            updateSettingsMutation.isPending && 'opacity-50 cursor-not-allowed'
          )}
        >
          {updateSettingsMutation.isPending ? '保存中...' : '保存设置'}
        </button>
      </div>

      {/* Info Card */}
      <div className="card mt-6 bg-blue-50 border-blue-200">
        <h3 className="text-sm font-medium text-blue-800 mb-2">券商说明</h3>
        <ul className="text-sm text-blue-700 space-y-1">
          <li><strong>模拟交易（持久化）</strong>: 数据保存到数据库，推荐日常使用</li>
          <li><strong>模拟交易（内存）</strong>: 仅内存模拟，重启后数据丢失</li>
          <li><strong>QMT</strong>: 迅投量化交易终端，需要安装 QMT 客户端</li>
          <li><strong>XtQuant</strong>: 迅投 XtQuant 接口，需要配置 API 地址</li>
        </ul>
        <p className="text-xs text-blue-600 mt-3">
          注意: 实盘交易涉及真实资金，请确保充分测试后再使用
        </p>
      </div>
    </div>
  )
}