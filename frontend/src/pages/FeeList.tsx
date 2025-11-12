import { useEffect, useState } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'

interface Fee {
  id: number
  owner_name: string
  fee_type: string
  amount: number
  due_date: string
  status: string
}

export default function FeeList() {
  const [fees, setFees] = useState<Fee[]>([])
  const [loading, setLoading] = useState(true)

  const fetchFees = async () => {
    try {
      const res = await api.get('/fee/fees')
      setFees(res.data.fees || [])
    } catch (error: any) {
      toast.error(error.response?.data?.error || '获取账单列表失败')
    } finally {
      setLoading(false)
    }
  }

  const handlePay = async (id: number) => {
    try {
      // 创建支付记录
      const paymentRes = await api.post('/fee/payments', {
        fee_id: id,
        payment_method: 'online'
      })
      
      // 更新支付状态为已支付
      await api.put(`/fee/payments/${paymentRes.data.payment.id}`, {
        status: 'paid',
        transaction_id: `TRANS${Date.now()}`
      })
      
      toast.success('支付成功')
      fetchFees()
    } catch (error: any) {
      toast.error(error.response?.data?.error || '支付失败')
    }
  }

  useEffect(() => {
    fetchFees()
  }, [])

  if (loading) return <div className="p-4">加载中...</div>

  if (!fees || fees.length === 0) {
    return (
      <div className="p-6">
        <h1 className="text-2xl font-semibold text-gray-900 mb-6">费用管理</h1>
        <div className="bg-white shadow overflow-hidden sm:rounded-md">
          <div className="p-6 text-center text-gray-500">
            <p>暂无账单记录</p>
            <p className="text-sm mt-2">请联系物业管理处生成费用账单</p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold text-gray-900 mb-6">费用管理</h1>

      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        <ul className="divide-y divide-gray-200">
          {fees.map((fee) => (
            <li key={fee.id} className="px-6 py-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-900">{fee.owner_name}</p>
                  <p className="text-sm text-gray-500">{fee.fee_type}</p>
                  <p className="text-sm text-gray-500">应付：¥{fee.amount}</p>
                  <p className="text-sm text-gray-500">到期：{fee.due_date}</p>
                </div>
                <div className="text-sm">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    fee.status === 'paid' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {fee.status === 'paid' ? '已缴费' : '未缴费'}
                  </span>
                  {fee.status !== 'paid' && (
                    <button
                      onClick={() => handlePay(fee.id)}
                      className="ml-2 inline-flex items-center px-3 py-1 border border-transparent text-xs rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700"
                    >
                      支付
                    </button>
                  )}
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}