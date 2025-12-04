import { useState } from 'react'
import { useAuth } from '../hooks/useAuth'

export default function LoginPage() {
  const { login } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await login(email, password)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex justify-center items-center min-h-[70vh]">
      <form
        onSubmit={handleSubmit}
        className="bg-white/10 backdrop-blur-xl p-8 rounded-2xl max-w-md w-full border border-white/20"
      >
        <h2 className="text-2xl font-bold text-white mb-6 text-center">
          Login to your account
        </h2>

        <label className="block mb-4 text-left">
          <span className="text-white text-sm mb-1 block">Email</span>
          <input
            type="email"
            className="w-full px-4 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none focus:ring-2 focus:ring-blue-400"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </label>

        <label className="block mb-6 text-left">
          <span className="text-white text-sm mb-1 block">Password</span>
          <input
            type="password"
            className="w-full px-4 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none focus:ring-2 focus:ring-blue-400"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </label>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 bg-white text-blue-600 font-semibold rounded-lg hover:bg-opacity-90 transition-all disabled:opacity-60"
        >
          {loading ? 'Logging in...' : 'Login'}
        </button>
      </form>
    </div>
  )
}
