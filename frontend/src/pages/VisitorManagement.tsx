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
}

export default function VisitorManagement() {
  const [visitors, setVisitors] = useState<Visitor[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [selectedVisitor, setSelectedVisitor] = useState<Visitor | null>(null)
  
  // 表单状态
  const [formData, setFormData] = useState({
    visitor_name: '',
    visitor_phone: '',
    visit_purpose: '',
    visit_date: '',
    visit_time: '',
    expected_duration: '2', // 默认2小时
    manual_address: '' // 手动输入地址
  })
  
  const [currentLocation, setCurrentLocation] = useState<{
    latitude: number
    longitude: number
    address?: string
  } | null>(null)
  const [locationLoading, setLocationLoading] = useState(false)

  // 获取访客列表
  const fetchVisitors = async () => {
    try {
      const res = await api.get('/visitor/visitors')
      setVisitors(res.data.visitors || [])
    } catch (error: any) {
      toast.error(error.response?.data?.error || '获取访客列表失败')
    } finally {
      setLoading(false)
    }
  }

  // 使用手动输入的地址
  const useManualAddress = () => {
    if (!formData.manual_address.trim()) {
      toast.error('请输入地址信息')
      return
    }
    
    // 为手动地址生成一个合理的默认坐标（北京区域）
    const defaultCoords = {
      latitude: 39.9042 + (Math.random() - 0.5) * 0.1, // 添加一些随机性
      longitude: 116.4074 + (Math.random() - 0.5) * 0.1
    }
    
    setCurrentLocation({
      ...defaultCoords,
      address: `手动位置: ${formData.manual_address}`
    })
    
    toast.success('已使用手动输入的位置')
  }

  // 获取当前位置
  const getCurrentLocation = async () => {
    console.log('检查浏览器定位支持...')
    console.log('navigator.geolocation:', navigator.geolocation)
    console.log('window.location.protocol:', window.location.protocol)
    console.log('navigator.permissions:', navigator.permissions)
    
    if (!navigator.geolocation) {
      toast.error('您的浏览器不支持定位功能')
      console.log('浏览器不支持定位，尝试IP定位...')
      useIPLocation()
      return
    }

    // 先检查权限状态
    const permissionStatus = await checkLocationPermission()
    console.log('当前位置权限状态:', permissionStatus)
    
    if (permissionStatus === 'denied') {
      toast.error('位置访问权限已被拒绝，将使用IP定位')
      console.log('权限被拒绝，使用IP定位...')
      useIPLocation()
      return
    }

    setLocationLoading(true)
    console.log('开始获取位置...')
    
    // 首先尝试快速获取位置（低精度）
    const getQuickLocation = () => {
      console.log('尝试快速获取位置（低精度）')
      navigator.geolocation.getCurrentPosition(
        (position) => {
          console.log('快速获取位置成功:', position)
          const { latitude, longitude, accuracy } = position.coords
          const address = `位置: ${latitude.toFixed(6)}, ${longitude.toFixed(6)} (精度: ${accuracy.toFixed(0)}米)`
          
          setCurrentLocation({
            latitude,
            longitude,
            address
          })
          
          toast.success(`位置获取成功 (精度: ${accuracy.toFixed(0)}米)`)
          setLocationLoading(false)
        },
        (error) => {
          console.log('快速获取位置失败:', error.code, error.message)
          // 如果快速获取失败，尝试高精度获取
          getHighAccuracyLocation()
        },
        {
          enableHighAccuracy: false, // 先尝试低精度，更快
          timeout: 5000, // 5秒超时
          maximumAge: 300000
        }
      )
    }
    
    // 高精度获取位置
    const getHighAccuracyLocation = () => {
      console.log('尝试高精度获取位置')
      navigator.geolocation.getCurrentPosition(
        (position) => {
          console.log('高精度获取位置成功:', position)
          const { latitude, longitude, accuracy } = position.coords
          const address = `高精度位置: ${latitude.toFixed(6)}, ${longitude.toFixed(6)} (精度: ${accuracy.toFixed(0)}米)`
          
          setCurrentLocation({
            latitude,
            longitude,
            address
          })
          
          toast.success(`高精度位置获取成功 (精度: ${accuracy.toFixed(0)}米)`)
          setLocationLoading(false)
        },
        (error) => {
          console.log('高精度获取位置失败:', error.code, error.message)
          setLocationLoading(false)
          let errorMsg = '获取位置失败'
          let showFallback = false
          
          switch (error.code) {
            case error.PERMISSION_DENIED:
              errorMsg = '您拒绝了位置访问权限，请允许位置访问以获取更准确的定位'
              console.log('权限被拒绝')
              showFallback = true
              break
            case error.POSITION_UNAVAILABLE:
              errorMsg = '位置信息不可用，请检查设备设置'
              console.log('位置不可用')
              showFallback = true
              break
            case error.TIMEOUT:
              errorMsg = '获取位置超时，将尝试其他定位方式'
              console.log('获取超时')
              showFallback = true
              break
          }
          
          toast.error(errorMsg)
          
          // 自动尝试IP定位作为备选
          if (showFallback) {
            setTimeout(() => {
              toast.info('正在尝试IP定位...')
              useIPLocation()
            }, 1000)
          }
        },
        {
          enableHighAccuracy: true,
          timeout: 15000, // 增加到15秒
          maximumAge: 300000
        }
      )
    }
    
    // 开始获取位置
    getQuickLocation()
  }
  
  // 检查位置权限
  const checkLocationPermission = async () => {
    if ('permissions' in navigator) {
      try {
        const result = await navigator.permissions.query({ name: 'geolocation' })
        console.log('位置权限状态:', result.state)
        return result.state
      } catch (error) {
        console.log('无法检查位置权限:', error)
        return 'unknown'
      }
    }
    return 'unknown'
  }
  
  // 使用IP定位作为最后备选
  const useIPLocation = async () => {
    const ipServices = [
      'https://ipapi.co/json/',
      'https://ipwho.is/',
      'https://freegeoip.app/json/',
      'https://get.geojs.io/v1/ip/geo.json'
    ]
    
    for (const service of ipServices) {
      try {
        setLocationLoading(true)
        console.log(`尝试IP定位服务: ${service}`)
        
        const response = await fetch(service)
        const data = await response.json()
        
        console.log('IP定位结果:', data)
        
        let latitude, longitude, city, region
        
        // 处理不同服务的响应格式
        if (service.includes('ipapi.co')) {
          latitude = data.latitude
          longitude = data.longitude
          city = data.city
          region = data.region
        } else if (service.includes('ipwho.is')) {
          latitude = data.latitude
          longitude = data.longitude
          city = data.city
          region = data.region
        } else if (service.includes('freegeoip')) {
          latitude = data.latitude
          longitude = data.longitude
          city = data.city
          region = data.region_name
        } else if (service.includes('geojs')) {
          latitude = parseFloat(data.latitude)
          longitude = parseFloat(data.longitude)
          city = data.city
          region = data.region
        }
        
        if (latitude && longitude) {
          setCurrentLocation({
            latitude,
            longitude,
            address: `IP定位: ${city || '未知城市'}, ${region || '未知地区'}`
          })
          toast.success(`IP定位成功: ${city || '未知城市'}`)
          setLocationLoading(false)
          return
        } else {
          throw new Error('IP定位数据不完整')
        }
      } catch (error) {
        console.log(`IP定位服务 ${service} 失败:`, error)
        continue // 尝试下一个服务
      }
    }
    
    // 所有IP服务都失败，使用最终fallback
    console.log('所有IP定位服务都失败，使用默认位置')
    setCurrentLocation({
      latitude: 39.9042,
      longitude: 116.4074,
      address: '默认位置：北京市朝阳区'
    })
    toast.info('使用默认位置：北京市朝阳区')
    setLocationLoading(false)
  }

  // 提交访客申请
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!currentLocation) {
      toast.error('请先获取当前位置')
      return
    }

    if (!formData.visitor_name || !formData.visitor_phone || !formData.visit_purpose || !formData.visit_date || !formData.visit_time) {
      toast.error('请填写完整信息')
      return
    }

    try {
      const visitDateTime = `${formData.visit_date} ${formData.visit_time}:00`
      const expectedLeaveTime = new Date(`${formData.visit_date} ${formData.visit_time}:00`)
      expectedLeaveTime.setHours(expectedLeaveTime.getHours() + parseInt(formData.expected_duration))

      const submitData = {
        visitor_name: formData.visitor_name,
        visitor_phone: formData.visitor_phone,
        visit_purpose: formData.visit_purpose,
        visit_time: visitDateTime,
        expected_leave_time: expectedLeaveTime.toISOString().slice(0, 19).replace('T', ' '),
        owner_location: currentLocation
      }

      const res = await api.post('/visitor/visitors', submitData)
      
      toast.success('访客申请提交成功，等待管理员审批')
      setShowForm(false)
      
      // 重置表单
      setFormData({
        visitor_name: '',
        visitor_phone: '',
        visit_purpose: '',
        visit_date: '',
        visit_time: '',
        expected_duration: '2',
        manual_address: ''
      })
      setCurrentLocation(null)
      
      // 刷新列表
      fetchVisitors()
      
    } catch (error: any) {
      toast.error(error.response?.data?.error || '提交失败')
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
    fetchVisitors()
  }, [])

  if (loading) return <div className="p-4">加载中...</div>

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="sm:flex sm:items-center sm:justify-between mb-6">
        <h1 className="text-2xl font-semibold text-gray-900">访客管理</h1>
        <div className="mt-3 sm:mt-0 flex space-x-2">
          <button
            onClick={() => setShowForm(true)}
            className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700"
          >
            新建访客申请
          </button>
          <button
            onClick={fetchVisitors}
            className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
          >
            刷新列表
          </button>
        </div>
      </div>

      {/* 访客申请列表 */}
      <div className="bg-white shadow rounded-lg">
        {(!visitors || visitors.length === 0) ? (
          <div className="p-6 text-center text-gray-500">
            <p>暂无访客申请记录</p>
            <p className="text-sm mt-2">点击上方"新建访客申请"按钮开始</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {visitors.map((visitor) => (
              <div key={visitor.id} className="p-6 hover:bg-gray-50">
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      <h3 className="text-lg font-medium text-gray-900">{visitor.visitor_name}</h3>
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(visitor.status)}`}>
                        {getStatusText(visitor.status)}
                      </span>
                    </div>
                    <div className="mt-2 grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-gray-600">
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
                        <p><span className="font-medium">申请时间：</span>{new Date(visitor.created_at).toLocaleString()}</p>
                      </div>
                    </div>
                    {visitor.review_note && (
                      <div className="mt-2 p-2 bg-blue-50 rounded text-sm">
                        <span className="font-medium">审批备注：</span>{visitor.review_note}
                      </div>
                    )}
                  </div>
                  <div className="ml-6 flex flex-col items-center space-y-2">
                    {visitor.status === 'approved' && visitor.qr_code && (
                      <>
                        <QRCode value={visitor.qr_code} size={120} />
                        <p className="text-xs text-gray-500">访客二维码</p>
                        <p className="text-xs text-gray-400">通行码: {visitor.access_code}</p>
                      </>
                    )}
                    <button
                      onClick={() => setSelectedVisitor(visitor)}
                      className="text-indigo-600 hover:text-indigo-900 text-sm font-medium"
                    >
                      查看详情
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 新建访客申请模态框 */}
      {showForm && (
        <div className="fixed inset-0 bg-gray-500 bg-opacity-75 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-screen overflow-y-auto">
            <div className="px-6 py-4 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-medium text-gray-900">新建访客申请</h3>
                <button
                  onClick={() => setShowForm(false)}
                  className="text-gray-400 hover:text-gray-500"
                >
                  <span className="sr-only">关闭</span>
                  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            </div>
            
            <form onSubmit={handleSubmit} className="px-6 py-4 space-y-4">
              {/* 位置获取 */}
              <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
                <div className="flex items-center justify-between mb-3">
                  <div>
                    <h4 className="text-sm font-medium text-blue-900">位置信息</h4>
                    <p className="text-sm text-blue-700 mt-1">
                      {currentLocation 
                        ? `已获取位置: ${currentLocation.address || '坐标已记录'}`
                        : '需要获取您的当前位置以提交申请'
                      }
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={getCurrentLocation}
                    disabled={locationLoading}
                    className="inline-flex items-center px-3 py-1.5 border border-blue-300 rounded text-sm font-medium text-blue-700 bg-white hover:bg-blue-50 disabled:opacity-50"
                  >
                    {locationLoading ? (
                      <>
                        <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-blue-700" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                        获取中...
                      </>
                    ) : (
                      '获取位置'
                    )}
                  </button>
                </div>
                
                {/* 手动输入地址选项 */}
                {!currentLocation && (
                  <div className="mt-3 pt-3 border-t border-blue-200">
                    <p className="text-xs text-blue-600 mb-2">或者手动输入地址：</p>
                    <div className="flex space-x-2">
                      <input
                        type="text"
                        value={formData.manual_address}
                        onChange={(e) => setFormData({...formData, manual_address: e.target.value})}
                        placeholder="请输入详细地址（如：北京市朝阳区xx小区）"
                        className="flex-1 px-3 py-1.5 border border-blue-300 rounded text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
                      />
                      <button
                        type="button"
                        onClick={useManualAddress}
                        className="px-3 py-1.5 bg-blue-600 text-white rounded text-sm hover:bg-blue-700 focus:outline-none focus:ring-1 focus:ring-blue-500"
                      >
                        使用
                      </button>
                    </div>
                    <div className="mt-2 flex space-x-2">
                      <button
                        type="button"
                        onClick={useIPLocation}
                        disabled={locationLoading}
                        className="px-3 py-1.5 bg-green-600 text-white rounded text-sm hover:bg-green-700 disabled:opacity-50 focus:outline-none focus:ring-1 focus:ring-green-500"
                      >
                        {locationLoading ? '获取中...' : '使用IP定位'}
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setCurrentLocation({
                            latitude: 39.9042,
                            longitude: 116.4074,
                            address: '默认位置：北京市朝阳区'
                          })
                          toast.info('使用默认位置：北京市朝阳区')
                        }}
                        className="px-3 py-1.5 bg-gray-600 text-white rounded text-sm hover:bg-gray-700 focus:outline-none focus:ring-1 focus:ring-gray-500"
                      >
                        使用默认位置
                      </button>
                    </div>
                  </div>
                )}
              </div>

              {/* 访客信息 */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700">访客姓名 *</label>
                  <input
                    type="text"
                    value={formData.visitor_name}
                    onChange={(e) => setFormData({...formData, visitor_name: e.target.value})}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">联系电话 *</label>
                  <input
                    type="tel"
                    value={formData.visitor_phone}
                    onChange={(e) => setFormData({...formData, visitor_phone: e.target.value})}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">来访事由 *</label>
                <textarea
                  value={formData.visit_purpose}
                  onChange={(e) => setFormData({...formData, visit_purpose: e.target.value})}
                  rows={3}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                  placeholder="请描述来访目的..."
                  required
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700">来访日期 *</label>
                  <input
                    type="date"
                    value={formData.visit_date}
                    onChange={(e) => setFormData({...formData, visit_date: e.target.value})}
                    min={new Date().toISOString().split('T')[0]}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">来访时间 *</label>
                  <input
                    type="time"
                    value={formData.visit_time}
                    onChange={(e) => setFormData({...formData, visit_time: e.target.value})}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">预计停留时间</label>
                  <select
                    value={formData.expected_duration}
                    onChange={(e) => setFormData({...formData, expected_duration: e.target.value})}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                  >
                    <option value="1">1小时</option>
                    <option value="2">2小时</option>
                    <option value="3">3小时</option>
                    <option value="4">4小时</option>
                    <option value="8">8小时</option>
                    <option value="24">1天</option>
                  </select>
                </div>
              </div>

              <div className="flex justify-end space-x-3 pt-4">
                <button
                  type="button"
                  onClick={() => setShowForm(false)}
                  className="px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
                >
                  取消
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700"
                >
                  提交申请
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* 访客详情模态框 */}
      {selectedVisitor && (
        <div className="fixed inset-0 bg-gray-500 bg-opacity-75 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full">
            <div className="px-6 py-4 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-medium text-gray-900">访客详情</h3>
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

                {selectedVisitor.status === 'approved' && selectedVisitor.qr_code && (
                  <div className="text-center">
                    <h5 className="text-sm font-medium mb-3">访客二维码</h5>
                    <div className="flex justify-center">
                      <QRCode value={selectedVisitor.qr_code} size={200} />
                    </div>
                    <p className="text-xs text-gray-500 mt-2">请截图保存，门岗扫码验证</p>
                  </div>
                )}
              </div>
            </div>
            
            <div className="px-6 py-4 border-t border-gray-200 flex justify-end">
              <button
                onClick={() => setSelectedVisitor(null)}
                className="px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
              >
                关闭
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}