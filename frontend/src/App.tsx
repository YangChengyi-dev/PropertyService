import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './stores/authStore'
import Layout from './components/Layout'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import OwnerList from './pages/OwnerList'
import OwnerProfile from './pages/OwnerProfile'
import OwnerVerifyList from './pages/OwnerVerifyList'
import RepairList from './pages/RepairList'
import FeeList from './pages/FeeList'
import AnnouncementList from './pages/AnnouncementList'
import VisitorForm from './pages/VisitorForm'
import VisitorList from './pages/VisitorList'
import VisitorManagement from './pages/VisitorManagement'
import AdminVisitorReview from './pages/AdminVisitorReview'
import Analytics from './pages/Analytics'
import TestLocation from './pages/TestLocation'

function App() {
  const token = useAuthStore((state) => state.token)
  const user = useAuthStore((state) => state.user)

  const isAdmin = user?.role === 'admin' || user?.role === 'staff'

  console.log('App组件渲染，用户状态:', {
    token: token ? '存在' : '不存在',
    user: user,
    isAdmin: isAdmin,
    currentPath: window.location.pathname
  })

  return (
    <Layout>
      <Routes>
        <Route path="/login" element={token ? <Navigate to="/" /> : <Login />} />
        <Route path="/" element={token ? <Dashboard /> : <Navigate to="/login" />} />
        {/* 业主自己资料页 */}
        <Route path="/owner/profile" element={token ? <OwnerProfile /> : <Navigate to="/login" />} />
        {/* 管理员列表与审核 */}
        <Route path="/owner" element={token && isAdmin ? <OwnerList /> : <Navigate to="/" />} />
        <Route path="/owner/verify" element={token && isAdmin ? <OwnerVerifyList /> : <Navigate to="/" />} />
        <Route path="/repair" element={token ? <RepairList /> : <Navigate to="/login" />} />
        <Route path="/fee" element={token ? <FeeList /> : <Navigate to="/login" />} />
        <Route path="/announcement" element={token ? <AnnouncementList /> : <Navigate to="/login" />} />
        <Route path="/visitor/register" element={token ? <VisitorForm /> : <Navigate to="/login" />} />
        <Route path="/visitor" element={token ? <VisitorList /> : <Navigate to="/login" />} />
        <Route path="/visitor/management" element={token ? <VisitorManagement /> : <Navigate to="/login" />} />
        <Route path="/visitor/review" element={token && isAdmin ? <AdminVisitorReview /> : <Navigate to="/" />} />
        <Route path="/test/location" element={<TestLocation />} />
        <Route path="/analytics" element={token && isAdmin ? <Analytics /> : <Navigate to="/" />} />
      </Routes>
    </Layout>
  )
}

export default App