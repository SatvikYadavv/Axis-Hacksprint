import { useQuery } from 'react-query'
import { analyticsAPI } from '../services/api'
import { useAuth } from '../hooks/useAuth'

export default function AdminDashboard() {
  const { user } = useAuth()
  const { data, isLoading } = useQuery(['admin-analytics'], () =>
    analyticsAPI.admin().then((r) => r.data),
  )

  if (!user || user.role !== 'admin') {
    return (
      <div className="text-white text-center mt-20">
        <h1 className="text-2xl font-bold mb-2">Access Denied</h1>
        <p className="text-white/80">
          You must be an admin to view this page.
        </p>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-white"></div>
      </div>
    )
  }

  const stats = data || {}

  return (
    <div className="text-white">
      <h1 className="text-3xl font-bold mb-6">Admin Dashboard</h1>

      <div className="grid md:grid-cols-3 gap-6 mb-8">
        <StatCard label="Total Issues" value={stats.total_issues} />
        <StatCard
          label="Resolved Issues"
          value={stats.resolved_issues}
          subtitle={stats.resolution_rate}
        />
        <StatCard label="Total Bids" value={stats.total_bids} />
        <StatCard label="Workers" value={stats.total_workers} />
        <StatCard label="Citizens" value={stats.total_citizens} />
        <StatCard label="Total Revenue (₹)" value={stats.total_revenue} />
      </div>

      <p className="text-white/70">
        Extend this page later with charts, tables, verification queue, etc.
      </p>
    </div>
  )
}

function StatCard({ label, value, subtitle }) {
  return (
    <div className="bg-white/10 backdrop-blur-xl rounded-2xl p-5 border border-white/20">
      <p className="text-sm text-white/70 mb-1">{label}</p>
      <p className="text-2xl font-bold mb-1">{value ?? '-'}</p>
      {subtitle && (
        <p className="text-xs text-green-200 bg-green-500/20 inline-block px-2 py-1 rounded-full">
          {subtitle}
        </p>
      )}
    </div>
  )
}
