import { useState } from 'react'
import { toast } from 'sonner'
import api from '../utils/api'
import FileUpload from '../components/FileUpload'
import Modal from '../components/Modal'

interface OwnerAvatarModalProps {
  open: boolean
  onClose: () => void
  ownerId: number
  onSuccess: () => void
}

export default function OwnerAvatarModal({ open, onClose, ownerId, onSuccess }: OwnerAvatarModalProps) {
  const [uploading, setUploading] = useState(false)

  const handleUpload = async (file: File) => {
    setUploading(true)
    const formData = new FormData()
    formData.append('avatar', file)
    try {
      await api.post(`/owner/${ownerId}/avatar`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      toast.success('头像上传成功')
      onSuccess()
      onClose()
    } catch (error: any) {
      toast.error(error.response?.data?.error || '上传失败')
    } finally {
      setUploading(false)
    }
  }

  return (
    <Modal open={open} onClose={onClose} title="上传头像">
      <div className="space-y-4">
        <FileUpload accept="image/*" maxSize={2} onUpload={handleUpload} />
        {uploading && <p className="text-sm text-gray-600">上传中...</p>}
      </div>
    </Modal>
  )
}