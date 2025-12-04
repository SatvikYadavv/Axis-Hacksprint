import { useNavigate } from 'react-router-dom'

export default function IssueCard({ issue }) {
  const navigate = useNavigate()

  const handleViewDetails = () => {
    // issue.id comes from backend: GET /api/issues
    navigate(`/issues/${issue.id}`)
  }

  return (
    <div className="bg-white/10 backdrop-blur-xl rounded-2xl p-8 border border-white/20 hover:scale-[1.02] transition-all group">
      <div className="flex items-start justify-between mb-4">
        <div
          className={`px-3 py-1 rounded-full text-xs font-semibold ${
            issue.status === 'open'
              ? 'bg-green-500/20 text-green-400 border-green-500/30'
              : 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30'
          } border`}
        >
          {issue.status?.toUpperCase()}
        </div>
        <span className="px-3 py-1 bg-gradient-to-r from-blue-500 to-purple-600 text-white text-xs rounded-full font-semibold">
          {issue.category || 'Uncategorized'}
        </span>
      </div>

      <h3 className="text-2xl font-bold mb-3 text-white leading-tight group-hover:text-white/90">
        {issue.title}
      </h3>

      <div className="flex items-center text-blue-200 mb-6">
        <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
          <path
            fillRule="evenodd"
            d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z"
          />
        </svg>
        <span>
          {issue.location?.address
            ? issue.location.address
            : 'Nearby location'}
        </span>
      </div>

      <div className="flex items-center justify-between">
        <button
          onClick={handleViewDetails}
          className="px-6 py-3 bg-gradient-to-r from-green-500 to-green-600 text-white rounded-xl font-semibold hover:scale-105 transition-all shadow-lg hover:shadow-green-500/25"
        >
          View Details
        </button>
        {/* Optional: show something from backend, e.g. bid count or created_at */}
        <div className="text-sm text-blue-100">
          #{issue.id}
        </div>
      </div>
    </div>
  )
}
