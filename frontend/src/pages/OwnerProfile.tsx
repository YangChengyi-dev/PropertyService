import { useEffect, useState } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'
import OwnerFormModal from '../components/OwnerFormModal'

interface Owner {
  id: number
  real_name: string
  id_card: string
  emergency_contact: string
  emergency_phone: string
  status: string
  reviewed_by_id?: number
  reviewed_at?: string
  review_note?: string
  phone?: string
  email?: string
  unit?: string
  area?: number
  move_in_date?: string
}

export default function OwnerProfile() {
  const [owner, setOwner] = useState<Owner | null>(null)
  const [loading, setLoading] = useState(true)
  const [modalOpen, setModalOpen] = useState(false)

  const fetchOwner = async () => {
    try {
      const res = await api.get('/owner')
      if (res.data.length) setOwner(res.data[0])
    } catch (error: any) {
      toast.error(error.response?.data?.error || '获取资料失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchOwner()
  }, [])

  if (loading) return <div className="p-4">加载中...</div>
  if (!owner) return <div className="p-4">暂无业主资料</div>

  const canEdit = owner.status !== 'approved'

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-semibold text-gray-900 mb-6">我的资料</h1>

      <div className="bg-white shadow rounded-lg p-6 space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700">姓名</label>
          <p className="mt-1 text-sm text-gray-900">{owner.real_name}</p>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">身份证号</label>
          <p className="mt-1 text-sm text-gray-900">{owner.id_card}</p>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">紧急联系人</label>
          <p className="mt-1 text-sm text-gray-900">{owner.emergency_contact}</p>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">紧急电话</label>
          <p className="mt-1 text-sm text-gray-900">{owner.emergency_phone}</p>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">审核状态</label>
          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
            owner.status === 'approved' ? 'bg-green-100 text-green-800' :
            owner.status === 'rejected' ? 'bg-red-100 text-red-800' :
            'bg-yellow-100 text-yellow-800'
          }`}>
            {owner.status === 'pending' ? '待审核' :
             owner.status === 'approved' ? '已通过' : '已驳回'}
          </span>
          {owner.review_note && (
            <p className="mt-1 text-sm text-gray-600">备注：{owner.review_note}</p>
          )}
        </div>

        {canEdit && (
          <div className="flex justify-end">
            <button
              onClick={() => setModalOpen(true)}
              className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
            >
              编辑资料
            </button>
          </div>
        )}
      </div>

      <OwnerFormModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        initialData={owner}
        onSuccess={() => {
          fetchOwner()
          toast.success('资料已更新并提交审核')
        }}
      />
    </div>
  )
}