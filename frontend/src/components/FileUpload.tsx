import { useState, ChangeEvent, DragEvent } from 'react'
import { toast } from 'sonner'
import { Upload } from 'lucide-react'

interface FileUploadProps {
  accept?: string
  maxSize?: number // MB
  onUpload: (file: File) => void
}

export default function FileUpload({ accept = '*', maxSize = 5, onUpload }: FileUploadProps) {
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = (e: DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') setDragActive(true)
    else if (e.type === 'dragleave') setDragActive(false)
  }

  const handleDrop = (e: DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndUpload(e.dataTransfer.files[0])
    }
  }

  const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      validateAndUpload(e.target.files[0])
    }
  }

  const validateAndUpload = (file: File) => {
    if (file.size > maxSize * 1024 * 1024) {
      toast.error(`文件大小不能超过 ${maxSize}MB`)
      return
    }
    onUpload(file)
  }

  return (
    <div
      className={`border-2 border-dashed rounded-lg p-6 text-center transition-colors ${
        dragActive ? 'border-indigo-500 bg-indigo-50' : 'border-gray-300'
      }`}
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
    >
      <Upload className="mx-auto h-12 w-12 text-gray-400" />
      <p className="mt-2 text-sm text-gray-600">拖拽文件到此处，或</p>
      <label className="mt-1 text-sm text-indigo-600 cursor-pointer hover:text-indigo-500">
        点击选择文件
        <input type="file" accept={accept} onChange={handleChange} className="hidden" />
      </label>
      <p className="text-xs text-gray-500 mt-1">支持 {accept}，最大 {maxSize}MB</p>
    </div>
  )
}