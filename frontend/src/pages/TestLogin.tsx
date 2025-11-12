import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { useAuthStore } from '../stores/authStore'
import axios from 'axios'

export default function TestLogin() {
  const [testResult, setTestResult] = useState<string>('')
  const [isTesting, setIsTesting] = useState(false)
  const navigate = useNavigate()
  const login = useAuthStore((state) => state.login)
  const logout = useAuthStore((state) => state.logout)

  const testAccounts = [
    { username: 'admin1', password: 'Pass1234!', role: '管理员' },
    { username: 'owner1', password: 'Pass1234!', role: '业主' },
    { username: 'staff1', password: 'Pass1234!', role: '物业人员' }
  ]

  const testLogin = async (username: string, password: string, role: string) => {
    setIsTesting(true)
    setTestResult(`正在测试 ${role} 登录...`)
    
    try {
      // 先清理状态
      logout()
      localStorage.clear()
      sessionStorage.clear()
      
      console.log(`测试 ${role} 登录:`, username)
      
      // 创建新的axios实例
      const loginApi = axios.create({
        baseURL: '/api',
        timeout: 10000,
      })
      
      const res = await loginApi.post('/auth/login', { username, password })
      console.log(`${role} 登录响应:`, res.data)
      
      if (res.data.access_token && res.data.user) {
        // 设置状态
        login(res.data.access_token, res.data.user)
        setTestResult(`${role} 登录成功！正在跳转...`)
        toast.success(`${role} 登录成功`)
        
        setTimeout(() => {
          navigate('/')
        }, 1000)
      } else {
        setTestResult(`${role} 登录失败：响应格式错误`)
        toast.error('登录响应格式错误')
      }
    } catch (error: any) {
      console.error(`${role} 登录失败:`, error)
      const errorMsg = error.response?.data?.error || error.message || '登录失败'
      setTestResult(`${role} 登录失败：${errorMsg}`)
      toast.error(`${role} 登录失败：${errorMsg}`)
    } finally {
      setIsTesting(false)
    }
  }

  const checkCurrentState = () => {
    const token = localStorage.getItem('token')
    const user = localStorage.getItem('user')
    const currentUser = user ? JSON.parse(user) : null
    
    setTestResult(`当前状态：\n` +
      `Token: ${token ? '存在' : '不存在'}\n` +
      `用户: ${currentUser?.username || '无'}\n` +
      `角色: ${currentUser?.role || '无'}\n` +
      `路径: ${window.location.pathname}`
    )
  }

  const clearAllState = () => {
    logout()
    localStorage.clear()
    sessionStorage.clear()
    setTestResult('所有状态已清理')
    toast.success('状态已清理')
  }

  useEffect(() => {
    checkCurrentState()
  }, [])

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-2xl mx-auto">
        <div className="bg-white p-8 rounded-lg shadow-lg">
          <h2 className="text-2xl font-bold text-center mb-6 text-gray-800">登录测试工具</h2>
          
          <div className="space-y-4 mb-6">
            <h3 className="text-lg font-semibold text-gray-700">快速测试账号</h3>
            {testAccounts.map((account, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <span className="font-medium">{account.username}</span>
                  <span className="text-gray-500 ml-2">({account.role})</span>
                </div>
                <button
                  onClick={() => testLogin(account.username, account.password, account.role)}
                  disabled={isTesting}
                  className="bg-indigo-600 text-white px-4 py-2 rounded-md hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  测试登录
                </button>
              </div>
            ))}
          </div>

          <div className="space-y-4 mb-6">
            <h3 className="text-lg font-semibold text-gray-700">调试工具</h3>
            <div className="flex space-x-4">
              <button
                onClick={checkCurrentState}
                className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700"
              >
                检查当前状态
              </button>
              <button
                onClick={clearAllState}
                className="bg-red-600 text-white px-4 py-2 rounded-md hover:bg-red-700"
              >
                清理所有状态
              </button>
            </div>
          </div>

          {testResult && (
            <div className="mt-6 p-4 bg-gray-100 rounded-lg">
              <h4 className="font-semibold mb-2">测试结果：</h4>
              <pre className="text-sm text-gray-700 whitespace-pre-wrap">{testResult}</pre>
            </div>
          )}

          <div className="mt-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
            <h4 className="font-semibold text-yellow-800 mb-2">使用说明：</h4>
            <ul className="text-sm text-yellow-700 space-y-1">
              <li>• 点击"测试登录"按钮测试对应账号</li>
              <li>• 如果登录失败，点击"清理所有状态"后重试</li>
              <li>• 使用"检查当前状态"查看当前登录状态</li>
              <li>• 测试成功后会自动跳转到首页</li>
            </ul>
          </div>

          <div className="mt-6 text-center">
            <button
              onClick={() => navigate('/login')}
              className="text-indigo-600 hover:text-indigo-800 font-medium"
            >
              返回正常登录页面
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}