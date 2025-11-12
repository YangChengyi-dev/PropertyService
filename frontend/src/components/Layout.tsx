import { Toaster } from 'sonner'

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <main className="min-h-screen bg-gray-50">{children}</main>
      <Toaster position="top-right" />
    </>
  )
}