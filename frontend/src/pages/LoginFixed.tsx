import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { useAuthStore } from '../stores/authStore'
import axios from 'axios'

export default function Login() {
  const [isLoading, setIsLoading] = useState(false)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const navigate = useNavigate()
  const login = useAuthStore((state) => state.login)
  const logout = useAuthStore((state) => state.logout)

  // 组件加载时彻底清理状态
  useEffect(() => {
    console.log('Login组件加载，开始彻底状态清理...')
    
    // 清理Zustand状态
    logout()
    
    // 清理localStorage和sessionStorage
    localStorage.clear()
    sessionStorage.clear()
    
    // 清理任何可能残留的cookie
    document.cookie.split(";").forEach(function(c) { 
      document.cookie = c.replace(/^ +/, "").replace(/=.*/, "=;expires=" + new Date().toUTCString() + ";path=/"); 
    })
    
    console.log('状态清理完成')
  }, [logout])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (isLoading) return
    
    setIsLoading(true)
    
    // 保存当前输入值
    const currentUsername = username
    const currentPassword = password
    
    try {
      console.log(`开始登录请求，用户名: ${currentUsername}`)
      
      // 创建全新的axios实例，完全避免任何缓存或拦截器干扰
      const loginApi = axios.create({
        baseURL: '/api',
        timeout: 10000,
        headers: {
          'Content-Type': 'application/json',
        }
      })
      
      // 确保请求头干净
      delete loginApi.defaults.headers.common['Authorization']
      
      const res = await loginApi.post('/auth/login', { 
        username: currentUsername, 
        password: currentPassword 
      })
      
      console.log('登录响应成功:', res.data)
      
      if (res.data.access_token && res.data.user) {
        console.log('登录验证成功，准备设置状态')
        
        // 再次确保清理任何残留状态
        logout()
        localStorage.clear()
        sessionStorage.clear()
        
        // 设置新状态
        login(res.data.access_token, res.data.user)
        toast.success(`登录成功！欢迎 ${res.data.user.username}`)
        
        // 使用replace方式跳转，避免历史记录问题
        setTimeout(() => {
          navigate('/', { replace: true })
        }, 100)
      } else {
        console.error('登录响应格式错误:', res.data)
        toast.error('登录响应格式错误')
      }
    } catch (error: any) {
      console.error('登录失败详情:', error)
      
      let errorMsg = '登录失败'
      if (error.response) {
        // 服务器返回的错误
        errorMsg = error.response.data?.error || error.response.data?.message || `服务器错误 (${error.response.status})`
      } else if (error.request) {
        // 请求发出但没有收到响应
        errorMsg = '无法连接到服务器，请检查网络连接'
      } else {
        // 请求配置错误
        errorMsg = error.message || '登录请求配置错误'
      }
      
      toast.error(errorMsg)
      
      // 保持表单数据，方便用户重试
      setUsername(currentUsername)
      setPassword(currentPassword)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="bg-white p-8 rounded-lg shadow-lg w-full max-w-md">
        <h2 className="text-2xl font-bold text-center mb-6 text-gray-800">社区物业管理系统</h2>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">用户名</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
              required
              disabled={isLoading}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">密码</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
              required
              disabled={isLoading}
            />
          </div>
          <div className="flex space-x-2">
            <button
              type="submit"
              disabled={isLoading}
              className="flex-1 bg-indigo-600 text-white py-2 px-4 rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? '登录中...' : '登录'}
            </button>
            <button
              type="button"
              onClick={() => {
                setUsername('')
                setPassword('')
              }}
              className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              disabled={isLoading}
            >
              清空
            </button>
          </div>
        </form>
        
        {/* 测试账号提示 */}
        <div className="mt-6 p-4 bg-gray-50 rounded-md text-sm text-gray-600">
          <p className="font-medium mb-2">测试账号：</p>
          <p>管理员 - admin/admin123</p>
          <p>业主 - zhangsan/123456</p>
        </div>
      </div>
    </div>
  )
}