import { useState, useEffect } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'
import OwnerFormModal from '../components/OwnerFormModal'
import OwnerAvatarModal from '../components/OwnerAvatarModal'

interface Owner {
  id: number
  real_name: string
  id_card: string
  phone: string
  email: string
  unit: string
  area: number
  move_in_date: string
  avatar_url?: string
  username?: string
  user_id?: number
}

export default function OwnerList() {
  const [owners, setOwners] = useState<Owner[]>([])
  const [loading, setLoading] = useState(true)
  const [modalOpen, setModalOpen] = useState(false)
  const [avatarModalOpen, setAvatarModalOpen] = useState(false)
  const [editing, setEditing] = useState<Owner | undefined>()
  const [uploadingId, setUploadingId] = useState<number | null>(null)

  const fetchOwners = async () => {
    try {
      console.log('[DEBUG] 开始获取业主列表')
      const res = await api.get('/owner')
      console.log('[DEBUG] 获取业主列表成功:', res.data)
      setOwners(res.data)
    } catch (error: any) {
      console.error('[DEBUG] 获取业主列表失败:', error)
      console.error('[DEBUG] 错误详情:', error.response?.data)
      toast.error(error.response?.data?.error || '获取业主列表失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchOwners()
  }, [])

  const handleAdd = () => {
    setEditing(undefined)
    setModalOpen(true)
  }

  const handleEdit = (owner: Owner) => {
    setEditing(owner)
    setModalOpen(true)
  }

  const handleDelete = async (id: number) => {
    if (!window.confirm('确定删除该业主？')) return
    try {
      await api.delete(`/owner/${id}`)
      toast.success('删除成功')
      fetchOwners()
    } catch (error: any) {
      toast.error(error.response?.data?.error || '删除失败')
    }
  }

  const handleUploadAvatar = (id: number) => {
    setUploadingId(id)
    setAvatarModalOpen(true)
  }

  if (loading) return <div className="p-4">加载中...</div>

  return (
    <div className="p-6">
      <div className="sm:flex sm:items-center sm:justify-between mb-6">
        <h1 className="text-2xl font-semibold text-gray-900">业主管理</h1>
        <button
          onClick={handleAdd}
          className="mt-3 sm:mt-0 inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700"
        >
          新增业主
        </button>
      </div>

      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        <ul className="divide-y divide-gray-200">
          {owners.map((owner) => (
            <li key={owner.id} className="px-6 py-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <img
                    src={owner.avatar_url || `https://ui-avatars.com/api/?name=${owner.real_name || owner.username || 'UN'}&background=random`}
                    alt="avatar"
                    className="h-10 w-10 rounded-full object-cover cursor-pointer"
                    onClick={() => handleUploadAvatar(owner.id)}
                  />
                  <div>
                    <p className="text-sm font-medium text-gray-900">{owner.real_name || owner.username || '未知用户'}</p>
                    <p className="text-sm text-gray-500">{owner.phone} · {owner.email}</p>
                    {owner.unit && (
                      <p className="text-sm text-gray-500">{owner.unit} · {owner.area}㎡</p>
                    )}
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="text-sm text-gray-500">{owner.move_in_date}</span>
                  <button
                    onClick={() => handleEdit(owner)}
                    className="text-indigo-600 hover:text-indigo-900 text-sm"
                  >
                    编辑
                  </button>
                  <button
                    onClick={() => handleDelete(owner.id)}
                    className="text-red-600 hover:text-red-900 text-sm"
                  >
                    删除
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>

      <OwnerFormModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        initialData={editing}
        onSuccess={fetchOwners}
      />
      <OwnerAvatarModal
        open={avatarModalOpen}
        onClose={() => setAvatarModalOpen(false)}
        ownerId={uploadingId!}
        onSuccess={fetchOwners}
      />
    </div>
  )
}