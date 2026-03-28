import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { stockApi } from '@/services/api'

export default function StockList() {
  const [page, setPage] = useState(1)
  const [pageSize] = useState(20)
  const [keyword, setKeyword] = useState('')
  const [searchInput, setSearchInput] = useState('')
  const [market, setMarket] = useState<string>('')
  const [industry, setIndustry] = useState<string>('')

  const { data, isLoading } = useQuery({
    queryKey: ['stocks', page, pageSize, keyword, market, industry],
    queryFn: () => stockApi.getList({ page, page_size: pageSize, keyword, market, industry }),
  })

  const { data: markets } = useQuery({
    queryKey: ['markets'],
    queryFn: stockApi.getMarkets,
  })

  const { data: industries } = useQuery({
    queryKey: ['industries'],
    queryFn: stockApi.getIndustries,
  })

  const handleSearch = () => {
    setKeyword(searchInput)
    setPage(1)
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">股票列表</h1>
        <p className="text-gray-500 mt-1">查看所有A股上市公司信息</p>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
          <div className="sm:col-span-2">
            <label className="block text-sm font-medium text-gray-700 mb-1">搜索</label>
            <div className="flex flex-col sm:flex-row gap-2">
              <input
                type="text"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="股票代码/名称"
                className="input flex-1 rounded-lg sm:rounded-r-none"
              />
              <button
                onClick={handleSearch}
                className="btn btn-primary rounded-lg sm:rounded-l-lg sm:rounded-r-none"
              >
                搜索
              </button>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">市场</label>
            <select
              value={market}
              onChange={(e) => {
                setMarket(e.target.value)
                setPage(1)
              }}
              className="input"
            >
              <option value="">全部</option>
              {markets?.markets?.map((m: string) => (
                <option key={m} value={m}>{m}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">行业</label>
            <select
              value={industry}
              onChange={(e) => {
                setIndustry(e.target.value)
                setPage(1)
              }}
              className="input"
            >
              <option value="">全部</option>
              {industries?.industries?.map((i: string) => (
                <option key={i} value={i}>{i}</option>
              ))}
            </select>
          </div>

          <div className="flex items-end">
            <button
              onClick={() => {
                setSearchInput('')
                setKeyword('')
                setMarket('')
                setIndustry('')
                setPage(1)
              }}
              className="btn btn-secondary"
            >
              重置
            </button>
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="card overflow-hidden">
        {isLoading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-2 text-gray-500 text-sm">加载中...</p>
          </div>
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="data-table text-sm">
                <thead>
                  <tr>
                    <th>股票代码</th>
                    <th>股票名称</th>
                    <th>市场</th>
                    <th>行业</th>
                    <th>地域</th>
                    <th>上市日期</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  {data?.items.map((stock) => (
                    <tr key={stock.ts_code}>
                      <td className="font-mono font-medium">{stock.ts_code}</td>
                      <td>{stock.name}</td>
                      <td>
                        <span className="badge badge-info">{stock.market}</span>
                      </td>
                      <td>{stock.industry || '-'}</td>
                      <td>{stock.area || '-'}</td>
                      <td>{stock.list_date || '-'}</td>
                      <td>
                        <Link
                          to={`/stocks/${stock.ts_code}`}
                          className="text-primary-600 hover:text-primary-700"
                        >
                          查看
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {data && data.total_pages > 1 && (
              <div className="flex flex-col sm:flex-row items-center justify-between gap-3 px-4 py-3 border-t">
                <div className="text-sm text-gray-500">
                  共 {data.total} 条记录
                </div>
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => setPage(p => Math.max(1, p - 1))}
                    disabled={page === 1}
                    className="btn btn-secondary disabled:opacity-50 text-sm px-3 py-1.5"
                  >
                    上一页
                  </button>
                  <span className="text-sm text-gray-600">
                    {page} / {data.total_pages}
                  </span>
                  <button
                    onClick={() => setPage(p => Math.min(data.total_pages, p + 1))}
                    disabled={page === data.total_pages}
                    className="btn btn-secondary disabled:opacity-50 text-sm px-3 py-1.5"
                  >
                    下一页
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}