import { useState, useEffect } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'
import RepairFormModal from '../components/RepairFormModal'

interface Repair {
  id: number
  title: string
  description: string
  status: string
  created_at: string
  owner_name: string
}

export default function RepairList() {
  const [repairs, setRepairs] = useState<Repair[]>([])
  const [loading, setLoading] = useState(true)
  const [modalOpen, setModalOpen] = useState(false)

  const fetchRepairs = async () => {
    try {
      console.log('[DEBUG] 开始获取报修列表...')
      const res = await api.get('/repair/repairs')
      console.log('[DEBUG] 报修列表响应:', res.data)
      setRepairs(res.data.repairs || [])
    } catch (error: any) {
      console.error('[DEBUG] 获取报修列表失败:', error)
      toast.error(error.response?.data?.error || '获取报修列表失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchRepairs()
  }, [])

  if (loading) return <div className="p-4">加载中...</div>

  if (!repairs || repairs.length === 0) {
    return (
      <div className="p-6">
        <div className="sm:flex sm:items-center sm:justify-between mb-6">
          <h1 className="text-2xl font-semibold text-gray-900">报修服务</h1>
          <button
            onClick={() => setModalOpen(true)}
            className="mt-3 sm:mt-0 inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700"
          >
            新增报修
          </button>
        </div>
        <div className="bg-white shadow overflow-hidden sm:rounded-md">
          <div className="p-6 text-center text-gray-500">
            <p>暂无报修记录</p>
            <p className="text-sm mt-2">点击上方按钮提交新的报修申请</p>
          </div>
        </div>
        <RepairFormModal
          open={modalOpen}
          onClose={() => setModalOpen(false)}
          onSuccess={fetchRepairs}
        />
      </div>
    )
  }

  return (
    <div className="p-6">
      <div className="sm:flex sm:items-center sm:justify-between mb-6">
        <h1 className="text-2xl font-semibold text-gray-900">报修服务</h1>
        <button
          onClick={() => setModalOpen(true)}
          className="mt-3 sm:mt-0 inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700"
        >
          新增报修
        </button>
      </div>

      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        <ul className="divide-y divide-gray-200">
          {repairs.map((repair) => (
            <li key={repair.id} className="px-6 py-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-900">{repair.title}</p>
                  <p className="text-sm text-gray-500">{repair.description}</p>
                  <p className="text-sm text-gray-500">业主：{repair.owner_name}</p>
                </div>
                <div className="text-sm">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    repair.status === 'completed' ? 'bg-green-100 text-green-800' :
                    repair.status === 'in_progress' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {repair.status === 'pending' ? '待处理' :
                     repair.status === 'in_progress' ? '处理中' :
                     '已完成'}
                  </span>
                  <div className="text-gray-500 mt-1">{repair.created_at}</div>
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>

      <RepairFormModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        onSuccess={fetchRepairs}
      />
    </div>
  )
}