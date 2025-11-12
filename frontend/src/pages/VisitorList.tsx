import { useEffect, useState } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'

interface Visitor {
  id: number
  name: string
  phone: string
  visit_date: string
  purpose: string
  qr_code: string
  created_at: string
}

export default function VisitorList() {
  const [visitors, setVisitors] = useState<Visitor[]>([])
  const [loading, setLoading] = useState(true)

  const fetchVisitors = async () => {
    try {
      const res = await api.get('/visitor/visitors')
      setVisitors(res.data.visitors || [])
    } catch (error: any) {
      toast.error(error.response?.data?.error || '获取访客列表失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchVisitors()
  }, [])

  if (loading) return <div className="p-4">加载中...</div>

  if (!visitors || visitors.length === 0) {
    return (
      <div className="p-6">
        <h1 className="text-2xl font-semibold text-gray-900 mb-6">访客记录</h1>
        <div className="bg-white shadow overflow-hidden sm:rounded-md">
          <div className="p-6 text-center text-gray-500">
            <p>暂无访客记录</p>
            <p className="text-sm mt-2">点击上方"访客登记"按钮添加新的访客记录</p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold text-gray-900 mb-6">访客记录</h1>

      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        <ul className="divide-y divide-gray-200">
          {visitors.map((v) => (
            <li key={v.id} className="px-6 py-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-900">{v.name}</p>
                  <p className="text-sm text-gray-500">{v.phone}</p>
                  <p className="text-sm text-gray-500">来访日期：{v.visit_date}</p>
                  <p className="text-sm text-gray-500">事由：{v.purpose}</p>
                </div>
                <div className="text-sm text-gray-500">登记时间：{v.created_at}</div>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}