import { Link } from 'react-router-dom'

export default function NotFoundPage() {
  return (
    <div className="min-h-[80vh] flex items-center justify-center px-4">
      <div className="text-center">
        <p className="font-mono text-8xl font-bold text-primary/20">404</p>
        <h1 className="font-mono text-2xl text-cream mt-4">Sahifa topilmadi</h1>
        <p className="text-gray-500 text-sm mt-2 mb-8 font-mono">
          Bu sahifa mavjud emas yoki o'chirilgan.
        </p>
        <Link to="/" className="btn-primary">
          Bosh sahifaga qaytish
        </Link>
      </div>
    </div>
  )
}