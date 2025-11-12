import { useState } from 'react'
import { toast } from 'sonner'

export default function TestLocation() {
  const [location, setLocation] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [logs, setLogs] = useState<string[]>([])

  const addLog = (message: string) => {
    const timestamp = new Date().toLocaleTimeString()
    setLogs(prev => [...prev, `[${timestamp}] ${message}`])
    console.log(message)
  }

  const testBrowserLocation = () => {
    setLoading(true)
    addLog('开始测试浏览器定位...')
    
    if (!navigator.geolocation) {
      addLog('❌ 浏览器不支持定位功能')
      setLoading(false)
      return
    }

    addLog('✅ 浏览器支持定位功能')
    addLog(`📍 协议: ${window.location.protocol}`)
    addLog(`🔍 permissions API: ${!!navigator.permissions}`)

    // 检查权限
    if ('permissions' in navigator) {
      navigator.permissions.query({ name: 'geolocation' })
        .then(result => {
          addLog(`🔐 权限状态: ${result.state}`)
        })
        .catch(error => {
          addLog(`⚠️ 无法检查权限: ${error.message}`)
        })
    }

    // 尝试获取位置
    navigator.geolocation.getCurrentPosition(
      (position) => {
        addLog('✅ 定位成功!')
        addLog(`📍 纬度: ${position.coords.latitude}`)
        addLog(`📍 经度: ${position.coords.longitude}`)
        addLog(`📍 精度: ${position.coords.accuracy}米`)
        addLog(`📍 海拔: ${position.coords.altitude || 'N/A'}`)
        addLog(`📍 速度: ${position.coords.speed || 'N/A'}`)
        
        setLocation({
          type: 'browser',
          coords: position.coords,
          timestamp: position.timestamp
        })
        
        setLoading(false)
      },
      (error) => {
        addLog(`❌ 定位失败: ${error.message}`)
        addLog(`❌ 错误代码: ${error.code}`)
        
        switch (error.code) {
          case error.PERMISSION_DENIED:
            addLog('❌ 用户拒绝了位置权限')
            break
          case error.POSITION_UNAVAILABLE:
            addLog('❌ 位置信息不可用')
            break
          case error.TIMEOUT:
            addLog('❌ 定位超时')
            break
        }
        
        setLoading(false)
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 300000
      }
    )
  }

  const testIPLocation = async () => {
    setLoading(true)
    addLog('开始测试IP定位...')
    
    const ipServices = [
      'https://ipapi.co/json/',
      'https://ipwho.is/',
      'https://freegeoip.app/json/',
      'https://get.geojs.io/v1/ip/geo.json'
    ]
    
    for (const service of ipServices) {
      try {
        addLog(`🌐 尝试服务: ${service}`)
        const response = await fetch(service)
        const data = await response.json()
        
        addLog(`✅ IP定位成功!`)
        addLog(`📍 服务: ${service}`)
        addLog(`📍 数据: ${JSON.stringify(data, null, 2)}`)
        
        setLocation({
          type: 'ip',
          service,
          data
        })
        
        setLoading(false)
        return
      } catch (error) {
        addLog(`❌ 服务失败: ${error}`)
      }
    }
    
    addLog('❌ 所有IP定位服务都失败')
    setLoading(false)
  }

  const clearLogs = () => {
    setLogs([])
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">定位功能测试</h1>
      
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">测试选项</h2>
        <div className="flex space-x-4 mb-4">
          <button
            onClick={testBrowserLocation}
            disabled={loading}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? '测试中...' : '测试浏览器定位'}
          </button>
          <button
            onClick={testIPLocation}
            disabled={loading}
            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
          >
            {loading ? '测试中...' : '测试IP定位'}
          </button>
          <button
            onClick={clearLogs}
            className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
          >
            清空日志
          </button>
        </div>
        
        {location && (
          <div className="bg-green-50 border border-green-200 rounded p-4">
            <h3 className="font-semibold text-green-800 mb-2">定位结果</h3>
            <pre className="text-sm text-green-700 whitespace-pre-wrap">
              {JSON.stringify(location, null, 2)}
            </pre>
          </div>
        )}
      </div>
      
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">测试日志</h2>
        <div className="bg-gray-50 rounded p-4 h-96 overflow-y-auto">
          {logs.length === 0 ? (
            <p className="text-gray-500">点击上方按钮开始测试...</p>
          ) : (
            <div className="space-y-1">
              {logs.map((log, index) => (
                <div key={index} className="text-sm font-mono">
                  {log}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
      
      <div className="mt-6 bg-yellow-50 border border-yellow-200 rounded p-4">
        <h3 className="font-semibold text-yellow-800 mb-2">调试建议</h3>
        <ul className="text-sm text-yellow-700 space-y-1">
          <li>• 打开浏览器开发者工具 (F12) 查看详细控制台日志</li>
          <li>• 检查浏览器地址栏是否有位置权限提示</li>
          <li>• 确保网站运行在 http://localhost 或 https:// 协议下</li>
          <li>• 检查浏览器设置中的位置服务是否启用</li>
          <li>• 如果使用VPN，尝试断开VPN连接</li>
        </ul>
      </div>
    </div>
  )
}