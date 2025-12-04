import { useState } from 'react'
import { useAuth } from '../hooks/useAuth'

export default function RegisterPage() {
  const { register } = useAuth()
  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
    phone: '',
    role: 'citizen',
  })
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => {
    const { name, value } = e.target
    setForm((f) => ({ ...f, [name]: value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await register(form)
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
          Create an account
        </h2>

        <label className="block mb-3 text-left">
          <span className="text-white text-sm mb-1 block">Name</span>
          <input
            name="name"
            className="w-full px-4 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
            value={form.name}
            onChange={handleChange}
            required
          />
        </label>

        <label className="block mb-3 text-left">
          <span className="text-white text-sm mb-1 block">Email</span>
          <input
            type="email"
            name="email"
            className="w-full px-4 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
            value={form.email}
            onChange={handleChange}
            required
          />
        </label>

        <label className="block mb-3 text-left">
          <span className="text-white text-sm mb-1 block">Phone</span>
          <input
            name="phone"
            className="w-full px-4 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
            value={form.phone}
            onChange={handleChange}
          />
        </label>

        <label className="block mb-3 text-left">
          <span className="text-white text-sm mb-1 block">Password</span>
          <input
            type="password"
            name="password"
            className="w-full px-4 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
            value={form.password}
            onChange={handleChange}
            required
          />
        </label>

        <label className="block mb-6 text-left">
          <span className="text-white text-sm mb-1 block">Role</span>
          <select
            name="role"
            className="w-full px-4 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
            value={form.role}
            onChange={handleChange}
          >
            <option value="citizen" className="bg-blue-900">
              Citizen
            </option>
            <option value="worker" className="bg-blue-900">
              Worker / Technician
            </option>
            <option value="admin" className="bg-blue-900">
              Admin
            </option>
          </select>
        </label>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 bg-white text-blue-600 font-semibold rounded-lg hover:bg-opacity-90 transition-all disabled:opacity-60"
        >
          {loading ? 'Creating...' : 'Register'}
        </button>
      </form>
    </div>
  )
}
