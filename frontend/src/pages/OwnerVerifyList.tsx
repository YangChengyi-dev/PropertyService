import { useEffect, useState } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'
import Modal from '../components/Modal'

interface Owner {
  id: number
  real_name: string
  id_card: string
  emergency_contact: string
  emergency_phone: string
  status: string
  user_id: number
  user_name: string
}

export default function OwnerVerifyList() {
  const [owners, setOwners] = useState<Owner[]>([])
  const [loading, setLoading] = useState(true)
  const [noteModal, setNoteModal] = useState<{ open: boolean; id: number | null }>({ open: false, id: null })
  const [note, setNote] = useState('')

  const fetchPending = async () => {
    try {
      const res = await api.get('/owner/pending')
      setOwners(res.data)
    } catch (error: any) {
      toast.error(error.response?.data?.error || '获取待审核列表失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchPending()
  }, [])

  const openNoteModal = (id: number) => {
    setNoteModal({ open: true, id })
    setNote('')
  }

  const closeNoteModal = () => {
    setNoteModal({ open: false, id: null })
    setNote('')
  }

  const handleVerify = async (id: number, action: 'approve' | 'reject', noteText: string = '') => {
    try {
      await api.post(`/owner/${id}/verify`, { action, note: noteText })
      toast.success(action === 'approve' ? '已通过' : '已驳回')
      fetchPending()
      closeNoteModal()
    } catch (error: any) {
      toast.error(error.response?.data?.error || '操作失败')
    }
  }

  if (loading) return <div className="p-4">加载中...</div>

  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold text-gray-900 mb-6">业主资料审核</h1>

      {owners.length === 0 ? (
        <div className="bg-white shadow rounded-lg p-6 text-center text-gray-500">暂无待审核业主</div>
      ) : (
        <div className="bg-white shadow overflow-hidden sm:rounded-md">
          <ul className="divide-y divide-gray-200">
            {owners.map((o) => (
              <li key={o.id} className="px-6 py-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">{o.real_name}</p>
                    <p className="text-sm text-gray-500">身份证：{o.id_card}</p>
                    <p className="text-sm text-gray-500">紧急联系人：{o.emergency_contact} {o.emergency_phone}</p>
                    <p className="text-sm text-gray-500">账号：{o.user_name || '（未绑定）'}</p>
                  </div>
                  <div className="flex items-center space-x-2">
                    <button
                      onClick={() => handleVerify(o.id, 'approve')}
                      className="px-3 py-1 bg-green-600 text-white text-sm rounded hover:bg-green-700"
                    >
                      通过
                    </button>
                    <button
                      onClick={() => openNoteModal(o.id)}
                      className="px-3 py-1 bg-red-600 text-white text-sm rounded hover:bg-red-700"
                    >
                      驳回
                    </button>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* 驳回备注弹窗 */}
      <Modal open={noteModal.open} onClose={closeNoteModal} title="填写驳回原因">
        <div className="space-y-4">
          <textarea
            value={note}
            onChange={(e) => setNote(e.target.value)}
            rows={3}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            placeholder="请输入驳回原因（可选）"
          />
          <div className="flex justify-end space-x-2">
            <button
              onClick={closeNoteModal}
              className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
            >
              取消
            </button>
            <button
              onClick={() => {
                if (noteModal.id) handleVerify(noteModal.id, 'reject', note)
              }}
              className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700"
            >
              确认驳回
            </button>
          </div>
        </div>
      </Modal>
    </div>
  )
}