import { useState, useEffect } from 'react'
import { toast } from 'sonner'
import QRCode from 'qrcode.react'
import api from '../utils/api'

interface Visitor {
  id: number
  visitor_name: string
  visitor_phone: string
  visit_purpose: string
  visit_time: string
  expected_leave_time?: string
  status: 'pending' | 'approved' | 'rejected' | 'expired'
  qr_code: string
  access_code: string
  location_permission?: any
  owner_location?: {
    latitude: number
    longitude: number
    address?: string
  }
  created_at: string
  review_note?: string
  owner_info?: {
    username: string
    phone: string
    email: string
  }
}

export default function AdminVisitorReview() {
  const [visitors, setVisitors] = useState<Visitor[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedVisitor, setSelectedVisitor] = useState<Visitor | null>(null)
  const [reviewNote, setReviewNote] = useState('')
  const [processing, setProcessing] = useState(false)

  // 获取待审批访客列表
  const fetchPendingVisitors = async () => {
    try {
      const res = await api.get('/visitor/visitors/pending')
      setVisitors(res.data.visitors || [])
    } catch (error: any) {
      toast.error(error.response?.data?.error || '获取待审批访客列表失败')
    } finally {
      setLoading(false)
    }
  }

  // 审批访客申请
  const handleApprove = async (visitorId: number, action: 'approve' | 'reject') => {
    if (action === 'reject' && !reviewNote.trim()) {
      toast.error('请填写拒绝原因')
      return
    }

    setProcessing(true)
    try {
      const res = await api.post(`/visitor/visitors/${visitorId}/approve`, {
        action,
        review_note: reviewNote
      })
      
      toast.success(res.data.message)
      setSelectedVisitor(null)
      setReviewNote('')
      fetchPendingVisitors()
      
    } catch (error: any) {
      toast.error(error.response?.data?.error || '审批失败')
    } finally {
      setProcessing(false)
    }
  }

  // 获取状态颜色
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending': return 'bg-yellow-100 text-yellow-800'
      case 'approved': return 'bg-green-100 text-green-800'
      case 'rejected': return 'bg-red-100 text-red-800'
      case 'expired': return 'bg-gray-100 text-gray-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  // 获取状态文本
  const getStatusText = (status: string) => {
    switch (status) {
      case 'pending': return '待审批'
      case 'approved': return '已通过'
      case 'rejected': return '已拒绝'
      case 'expired': return '已过期'
      default: return '未知'
    }
  }

  useEffect(() => {
    fetchPendingVisitors()
  }, [])

  if (loading) return <div className="p-4">加载中...</div>

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="sm:flex sm:items-center sm:justify-between mb-6">
        <h1 className="text-2xl font-semibold text-gray-900">访客审批管理</h1>
        <div className="mt-3 sm:mt-0 flex space-x-2">
          <button
            onClick={fetchPendingVisitors}
            className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
          >
            刷新列表
          </button>
        </div>
      </div>

      {/* 统计信息 */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-white p-4 rounded-lg shadow">
          <div className="text-2xl font-bold text-yellow-600">{visitors.length}</div>
          <div className="text-sm text-gray-600">待审批</div>
        </div>
        <div className="bg-white p-4 rounded-lg shadow">
          <div className="text-2xl font-bold text-green-600">
            {visitors.filter(v => v.status === 'approved').length}
          </div>
          <div className="text-sm text-gray-600">已通过</div>
        </div>
        <div className="bg-white p-4 rounded-lg shadow">
          <div className="text-2xl font-bold text-red-600">
            {visitors.filter(v => v.status === 'rejected').length}
          </div>
          <div className="text-sm text-gray-600">已拒绝</div>
        </div>
        <div className="bg-white p-4 rounded-lg shadow">
          <div className="text-2xl font-bold text-gray-600">
            {visitors.filter(v => v.status === 'expired').length}
          </div>
          <div className="text-sm text-gray-600">已过期</div>
        </div>
      </div>

      {/* 访客申请列表 */}
      <div className="bg-white shadow rounded-lg">
        {(!visitors || visitors.length === 0) ? (
          <div className="p-6 text-center text-gray-500">
            <p>暂无待审批的访客申请</p>
            <p className="text-sm mt-2">业主提交的访客申请将显示在这里</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {visitors.map((visitor) => (
              <div key={visitor.id} className="p-6 hover:bg-gray-50">
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-2">
                      <h3 className="text-lg font-medium text-gray-900">{visitor.visitor_name}</h3>
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(visitor.status)}`}>
                        {getStatusText(visitor.status)}
                      </span>
                    </div>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-gray-600 mb-3">
                      <div>
                        <p><span className="font-medium">联系电话：</span>{visitor.visitor_phone}</p>
                        <p><span className="font-medium">来访事由：</span>{visitor.visit_purpose}</p>
                        <p><span className="font-medium">来访时间：</span>{new Date(visitor.visit_time).toLocaleString()}</p>
                      </div>
                      <div>
                        {visitor.expected_leave_time && (
                          <p><span className="font-medium">预计离开：</span>{new Date(visitor.expected_leave_time).toLocaleString()}</p>
                        )}
                        {visitor.owner_location && (
                          <p><span className="font-medium">申请位置：</span>{visitor.owner_location.address || '已获取位置信息'}</p>
                        )}
                        {visitor.owner_info && (
                          <p><span className="font-medium">申请人：</span>{visitor.owner_info.username} ({visitor.owner_info.phone})</p>
                        )}
                        <p><span className="font-medium">申请时间：</span>{new Date(visitor.created_at).toLocaleString()}</p>
                      </div>
                    </div>

                    <div className="flex space-x-2">
                      <button
                        onClick={() => setSelectedVisitor(visitor)}
                        className="text-indigo-600 hover:text-indigo-900 text-sm font-medium"
                      >
                        查看详情
                      </button>
                      <button
                        onClick={() => handleApprove(visitor.id, 'approve')}
                        disabled={processing}
                        className="text-green-600 hover:text-green-900 text-sm font-medium disabled:opacity-50"
                      >
                        通过
                      </button>
                      <button
                        onClick={() => setSelectedVisitor(visitor)}
                        className="text-red-600 hover:text-red-900 text-sm font-medium"
                      >
                        拒绝
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 访客详情和审批模态框 */}
      {selectedVisitor && (
        <div className="fixed inset-0 bg-gray-500 bg-opacity-75 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-screen overflow-y-auto">
            <div className="px-6 py-4 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-medium text-gray-900">访客详情 - 审批</h3>
                <button
                  onClick={() => setSelectedVisitor(null)}
                  className="text-gray-400 hover:text-gray-500"
                >
                  <span className="sr-only">关闭</span>
                  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            </div>
            
            <div className="px-6 py-4">
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <h4 className="text-lg font-medium">{selectedVisitor.visitor_name}</h4>
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(selectedVisitor.status)}`}>
                    {getStatusText(selectedVisitor.status)}
                  </span>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                  <div className="space-y-2">
                    <p><span className="font-medium">联系电话：</span>{selectedVisitor.visitor_phone}</p>
                    <p><span className="font-medium">来访事由：</span>{selectedVisitor.visit_purpose}</p>
                    <p><span className="font-medium">来访时间：</span>{new Date(selectedVisitor.visit_time).toLocaleString()}</p>
                    {selectedVisitor.expected_leave_time && (
                      <p><span className="font-medium">预计离开：</span>{new Date(selectedVisitor.expected_leave_time).toLocaleString()}</p>
                    )}
                  </div>
                  <div className="space-y-2">
                    <p><span className="font-medium">申请时间：</span>{new Date(selectedVisitor.created_at).toLocaleString()}</p>
                    {selectedVisitor.owner_location && (
                      <p><span className="font-medium">申请位置：</span>{selectedVisitor.owner_location.address || '位置已记录'}</p>
                    )}
                    {selectedVisitor.owner_info && (
                      <p><span className="font-medium">申请人：</span>{selectedVisitor.owner_info.username} ({selectedVisitor.owner_info.phone})</p>
                    )}
                    {selectedVisitor.access_code && (
                      <p><span className="font-medium">通行码：</span><span className="font-mono bg-gray-100 px-2 py-1 rounded">{selectedVisitor.access_code}</span></p>
                    )}
                  </div>
                </div>

                {selectedVisitor.review_note && (
                  <div className="p-3 bg-blue-50 rounded">
                    <p className="text-sm"><span className="font-medium">审批备注：</span>{selectedVisitor.review_note}</p>
                  </div>
                )}

                {/* 审批备注输入 */}
                <div className="border-t pt-4">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    审批备注 {selectedVisitor.status === 'pending' ? '(可选)' : '(拒绝时必须填写)'}
                  </label>
                  <textarea
                    value={reviewNote}
                    onChange={(e) => setReviewNote(e.target.value)}
                    rows={3}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                    placeholder="请输入审批备注..."
                  />
                </div>
              </div>
            </div>
            
            <div className="px-6 py-4 border-t border-gray-200 flex justify-end space-x-3">
              <button
                onClick={() => setSelectedVisitor(null)}
                className="px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
              >
                取消
              </button>
              <button
                onClick={() => handleApprove(selectedVisitor.id, 'reject')}
                disabled={processing || !reviewNote.trim()}
                className="px-4 py-2 border border-red-300 rounded-md shadow-sm text-sm font-medium text-red-700 bg-white hover:bg-red-50 disabled:opacity-50"
              >
                拒绝
              </button>
              <button
                onClick={() => handleApprove(selectedVisitor.id, 'approve')}
                disabled={processing}
                className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700 disabled:opacity-50"
              >
                通过
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}