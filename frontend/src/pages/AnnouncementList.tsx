import { useEffect, useState } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'
import AnnouncementFormModal from '../components/AnnouncementFormModal'

interface Announcement {
  id: number
  title: string
  content: string
  created_at: string
}

export default function AnnouncementList() {
  const [announcements, setAnnouncements] = useState<Announcement[]>([])
  const [loading, setLoading] = useState(true)
  const [modalOpen, setModalOpen] = useState(false)
  const [user, setUser] = useState<any>(null)

  const fetchAnnouncements = async () => {
    try {
      const res = await api.get('/announcement/announcements')
      setAnnouncements(res.data.announcements || [])
    } catch (error: any) {
      toast.error(error.response?.data?.error || '获取公告列表失败')
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (id: number) => {
    if (!window.confirm('确定删除该公告？')) return
    try {
      await api.delete(`/announcement/announcements/${id}`)
      toast.success('删除成功')
      fetchAnnouncements()
    } catch (error: any) {
      toast.error(error.response?.data?.error || '删除失败')
    }
  }

  useEffect(() => {
    fetchAnnouncements()
    // 从 localStorage 读取当前用户角色
    const u = localStorage.getItem('user')
    if (u) setUser(JSON.parse(u))
  }, [])

  if (loading) return <div className="p-4">加载中...</div>

  if (!announcements || announcements.length === 0) {
    return (
      <div className="p-6">
        <div className="sm:flex sm:items-center sm:justify-between mb-6">
          <h1 className="text-2xl font-semibold text-gray-900">公告通知</h1>
          {user?.role === 'admin' && (
            <button
              onClick={() => setModalOpen(true)}
              className="mt-3 sm:mt-0 inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700"
            >
              发布公告
            </button>
          )}
        </div>
        <div className="bg-white shadow overflow-hidden sm:rounded-md">
          <div className="p-6 text-center text-gray-500">
            <p>暂无公告通知</p>
            <p className="text-sm mt-2">管理员可以发布新公告</p>
          </div>
        </div>
        <AnnouncementFormModal
          open={modalOpen}
          onClose={() => setModalOpen(false)}
          onSuccess={fetchAnnouncements}
        />
      </div>
    )
  }

  const isAdmin = user?.role === 'admin'

  return (
    <div className="p-6">
      <div className="sm:flex sm:items-center sm:justify-between mb-6">
        <h1 className="text-2xl font-semibold text-gray-900">公告通知</h1>
        {isAdmin && (
          <button
            onClick={() => setModalOpen(true)}
            className="mt-3 sm:mt-0 inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700"
          >
            发布公告
          </button>
        )}
      </div>

      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        <ul className="divide-y divide-gray-200">
          {announcements.map((ann) => (
            <li key={ann.id} className="px-6 py-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-900">{ann.title}</p>
                  <p className="text-sm text-gray-600 mt-1">{ann.content}</p>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="text-sm text-gray-500">{ann.created_at}</span>
                  {isAdmin && (
                    <button
                      onClick={() => handleDelete(ann.id)}
                      className="text-red-600 hover:text-red-900 text-sm"
                    >
                      删除
                    </button>
                  )}
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>

      <AnnouncementFormModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        onSuccess={fetchAnnouncements}
      />
    </div>
  )
}