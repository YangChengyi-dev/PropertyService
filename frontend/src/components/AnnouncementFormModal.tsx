import { useState } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'
import Modal from '../components/Modal'

interface AnnouncementFormModalProps {
  open: boolean
  onClose: () => void
  onSuccess: () => void
}

export default function AnnouncementFormModal({ open, onClose, onSuccess }: AnnouncementFormModalProps) {
  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/announcement/announcements', { title, content, announcement_type: 'general', priority: 1, is_published: true })
      toast.success('公告发布成功')
      onSuccess()
      onClose()
      setTitle('')
      setContent('')
    } catch (error: any) {
      toast.error(error.response?.data?.error || '发布失败')
    }
  }

  return (
    <Modal open={open} onClose={onClose} title="发布新公告">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700">标题</label>
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">内容</label>
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            rows={4}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            required
          />
        </div>
        <div className="flex justify-end space-x-2">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
          >
            取消
          </button>
          <button
            type="submit"
            className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
          >
            发布
          </button>
        </div>
      </form>
    </Modal>
  )
}