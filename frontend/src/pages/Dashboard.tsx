import { Link } from 'react-router-dom'
import { useAuthStore } from '../stores/authStore'

export default function Dashboard() {
  const { user, logout } = useAuthStore()

  const isAdmin = user?.role === 'admin' || user?.role === 'staff'

  const menu = [
    { name: '我的资料', desc: '查看并编辑个人信息', to: '/owner/profile', show: !isAdmin },
    { name: '业主管理', desc: '管理所有业主信息', to: '/owner', show: isAdmin },
    { name: '业主审核', desc: '审核待确认业主', to: '/owner/verify', show: isAdmin },
    { name: '报修服务', desc: '在线报修、进度跟踪', to: '/repair' },
    { name: '费用管理', desc: '账单查询、在线缴费', to: '/fee' },
    { name: '公告通知', desc: '社区公告、停水停电提醒', to: '/announcement' },
    { name: '访客管理', desc: '访客登记、审批、二维码通行', to: '/visitor/management', show: !isAdmin },
    { name: '访客审批', desc: '审批访客申请', to: '/visitor/review', show: isAdmin },
    { name: '访客记录', desc: '查看访客历史', to: '/visitor' },
    { name: '定位测试', desc: '测试定位功能（调试）', to: '/test/location' },
    { name: '数据统计', desc: '关键指标、趋势分析', to: '/analytics', show: isAdmin },
  ].filter((m) => m.show !== false)

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <h1 className="text-2xl font-bold text-gray-900">社区物业服务管理平台</h1>
            <div className="flex items-center space-x-4">
              <span className="text-gray-700">欢迎，{user?.username}</span>
              <button
                onClick={() => {
                  logout()
                  // 确保完全清理状态
                  localStorage.clear()
                  sessionStorage.clear()
                  window.location.href = '/login'
                }}
                className="bg-red-600 text-white px-4 py-2 rounded-md hover:bg-red-700"
              >
                退出
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {menu.map((item) => (
            <Link
              key={item.name}
              to={item.to}
              className="bg-white p-6 rounded-lg shadow hover:shadow-lg transition-shadow"
            >
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{item.name}</h3>
              <p className="text-gray-600">{item.desc}</p>
            </Link>
          ))}
        </div>
      </main>
    </div>
  )
}