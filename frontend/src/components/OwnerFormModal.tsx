import { useState, useEffect } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'
import Modal from '../components/Modal'

interface User {
  id: number
  username: string
  email: string
  phone: string
  has_owner?: boolean
}

interface Owner {
  id?: number
  real_name: string
  id_card: string
  user_id?: number  // 可选，因为可以自动创建用户
  phone: string
  email: string
  unit: string
  area: number
  move_in_date: string
  username?: string  // 新增：用户名（自动创建用户时使用）
  password?: string   // 新增：密码（自动创建用户时使用）
  auto_create_user?: boolean  // 新增：是否自动创建用户
}

interface OwnerFormModalProps {
  open: boolean
  onClose: () => void
  initialData?: Owner
  onSuccess: () => void
}

export default function OwnerFormModal({ open, onClose, initialData, onSuccess }: OwnerFormModalProps) {
  const [form, setForm] = useState<Owner>({
    real_name: '',
    id_card: '',
    phone: '',
    email: '',
    unit: '',
    area: 0,
    move_in_date: '',
    auto_create_user: true,  // 默认自动创建用户
    username: '',
    password: '',
  })
  const [users, setUsers] = useState<User[]>([])

  const [mode, setMode] = useState<'auto' | 'select'>('auto') // 自动创建 vs 选择用户

  // 获取用户列表
  const fetchUsers = async () => {
    try {
      console.log('[DEBUG] 开始获取用户列表')
      const res = await api.get('/auth/users')
      console.log('[DEBUG] 用户列表数据:', res.data)
      setUsers(res.data)
    } catch (error: any) {
      console.error('[DEBUG] 获取用户列表失败:', error)
      if (error.response?.status === 403) {
        console.error('[DEBUG] 权限不足，需要管理员权限')
        toast.error('需要管理员权限才能获取用户列表')
      } else if (error.response?.status === 401) {
        console.error('[DEBUG] 未登录或token过期')
        toast.error('请先登录')
      } else {
        console.error('[DEBUG] 其他错误:', error.response?.data)
      }
    }
  }

  // 当选择用户时，自动填充电话和邮箱
  const handleUserChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const userId = parseInt(e.target.value) || 0
    const selectedUser = users.find(u => u.id === userId)
    
    setForm(prev => ({
      ...prev,
      user_id: userId,
      phone: selectedUser?.phone || '',
      email: selectedUser?.email || ''
    }))
  }

  useEffect(() => {
    if (initialData) {
      setForm(initialData)
      // 如果是编辑模式，默认使用选择用户模式
      setMode('select')
    } else {
      setForm({
        real_name: '',
        id_card: '',
        phone: '',
        email: '',
        unit: '',
        area: 0,
        move_in_date: '',
        auto_create_user: true,
        username: '',
        password: '',
      })
      setMode('auto') // 新增模式默认自动创建用户
    }
    // 获取用户列表
    fetchUsers()
  }, [initialData, open])

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target
    setForm((prev) => ({ 
      ...prev, 
      [name]: name === 'area' ? (value === '' ? 0 : parseFloat(value) || 0) : value 
    }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    // 准备提交数据
    const submitData = {
      ...form,
      area: Number(form.area) || 0,
    }
    
    // 自动创建用户模式
    if (mode === 'auto' && !initialData) {
      submitData.auto_create_user = true
      delete submitData.user_id // 移除user_id，让后端自动创建
    }
    
    console.log('[DEBUG] 提交表单数据:', submitData)
    
    // 验证数据
    if (!form.real_name || !form.id_card || !form.phone || !form.email || !form.unit) {
      toast.error('请填写所有必填字段')
      return
    }
    
    // 如果选择模式且没有选择用户
    if (mode === 'select' && !initialData && (!form.user_id || form.user_id === 0)) {
      toast.error('请选择一个关联用户')
      return
    }
    
    try {
      if (initialData?.id) {
        console.log('[DEBUG] 更新业主:', initialData.id, submitData)
        await api.put(`/owner/${initialData.id}`, submitData)
        toast.success('更新成功')
      } else {
        console.log('[DEBUG] 新增业主:', submitData)
        const response = await api.post('/owner', submitData)
        
        // 如果是自动创建用户模式，显示账号信息
        if (mode === 'auto' && response.data.username) {
          toast.success(`新增成功！用户名: ${response.data.username}, 密码: ${response.data.password || form.phone.slice(-6)}`)
        } else {
          toast.success('新增成功')
        }
      }
      onSuccess()
      onClose()
    } catch (error: any) {
      console.error('[DEBUG] 操作失败:', error)
      console.error('[DEBUG] 错误详情:', error.response?.data)
      toast.error(error.response?.data?.error || '操作失败')
    }
  }

  return (
    <Modal open={open} onClose={onClose} title={initialData ? '编辑业主' : '新增业主'}>
      {/* 调试信息 */}
      <div className="p-4 bg-gray-100 text-xs">
        <div>当前表单数据: {JSON.stringify(form, null, 2)}</div>
        <div>用户列表: {users.length} 个用户</div>
        <div>当前模式: {mode === 'auto' ? '自动创建用户' : '选择已有用户'}</div>
      </div>
      
      {/* 模式切换 */}
      {!initialData && (
        <div className="px-6 pt-4">
          <div className="flex space-x-4 mb-4">
            <button
              type="button"
              onClick={() => setMode('auto')}
              className={`px-4 py-2 rounded-md text-sm font-medium ${
                mode === 'auto'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              自动创建新用户
            </button>
            <button
              type="button"
              onClick={() => setMode('select')}
              className={`px-4 py-2 rounded-md text-sm font-medium ${
                mode === 'select'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              选择已有用户
            </button>
          </div>
        </div>
      )}
      
      <form onSubmit={handleSubmit} className="space-y-4 px-6 pb-6">
        <div>
          <label className="block text-sm font-medium text-gray-700">姓名</label>
          <input
            name="real_name"
            value={form.real_name}
            onChange={handleChange}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">身份证号</label>
          <input
            name="id_card"
            value={form.id_card}
            onChange={handleChange}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            required
          />
        </div>
        
        {/* 自动创建用户模式 */}
        {mode === 'auto' && (
          <>
            <div>
              <label className="block text-sm font-medium text-gray-700">用户名</label>
              <input
                name="username"
                value={form.username || ''}
                onChange={handleChange}
                placeholder="留空则自动生成"
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">密码</label>
              <input
                name="password"
                value={form.password || ''}
                onChange={handleChange}
                placeholder="留空则使用手机号后6位"
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
              />
            </div>
          </>
        )}
        
        {/* 选择已有用户模式 */}
        {mode === 'select' && (
          <div>
            <label className="block text-sm font-medium text-gray-700">关联用户</label>
          <select
            name="user_id"
            value={form.user_id}
            onChange={handleUserChange}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            required
          >
            <option value={0}>请选择用户</option>
            {users.map(user => (
              <option key={user.id} value={user.id} disabled={user.has_owner}>
                {user.username} ({user.email}) {user.has_owner ? '(已有业主信息)' : ''}
              </option>
            ))}
          </select>
          </div>
        )}
        <div>
          <label className="block text-sm font-medium text-gray-700">电话</label>
          <input
            name="phone"
            value={form.phone}
            onChange={handleChange}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">邮箱</label>
          <input
            name="email"
            value={form.email}
            onChange={handleChange}
            type="email"
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">单元房号</label>
          <input
            name="unit"
            value={form.unit}
            onChange={handleChange}
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">面积 (㎡)</label>
          <input
            name="area"
            value={form.area}
            onChange={handleChange}
            type="number"
            min="0"
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">入住日期</label>
          <input
            name="move_in_date"
            value={form.move_in_date}
            onChange={handleChange}
            type="date"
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
            保存
          </button>
        </div>
      </form>
    </Modal>
  )
}