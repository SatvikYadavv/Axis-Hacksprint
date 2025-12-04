import { Link } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import IssueCard from '../components/IssueCard'

export default function Home() {
  const { user } = useAuth()
  
  const demoIssues = [
    {
      id: 1,
      title: 'Pothole on Main Road',
      category: 'Pothole',
      status: 'open',
      location: { lat: 25.3169, lon: 82.9789 },
    },
    {
      id: 2,
      title: 'Streetlight Broken',
      category: 'Streetlight Issue',
      status: 'open',
      location: { lat: 25.3200, lon: 82.9820 },
    },
  ]

  return (
    <div className="text-center text-white">
      <div className="max-w-4xl mx-auto mb-16">
        <h1 className="text-5xl md:text-7xl font-bold mb-6 bg-gradient-to-r from-white to-blue-200 bg-clip-text text-transparent">
          Fix Your City Together
        </h1>
        <p className="text-xl md:text-2xl mb-12 opacity-90 max-w-2xl mx-auto leading-relaxed">
          Report local issues like potholes, broken streetlights, and garbage overflow. 
          Nearby workers bid competitively to fix them fast and affordably.
        </p>
        
        <div className="flex flex-col sm:flex-row gap-4 justify-center mb-16">
          <Link
            to="/issues"
            className="px-8 py-4 bg-white text-blue-600 rounded-xl font-semibold text-lg hover:scale-105 transition-all shadow-2xl hover:shadow-white/20"
          >
            🗺️ Report Issue
          </Link>
          <Link
            to="/register"
            className="px-8 py-4 border-2 border-white text-white rounded-xl font-semibold text-lg hover:bg-white hover:text-blue-600 transition-all"
          >
            Become a Worker
          </Link>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-8 max-w-6xl mx-auto">
        {demoIssues.map((issue) => (
          <IssueCard key={issue.id} issue={issue} />
        ))}
      </div>

      {user && (
        <div className="mt-16 p-8 bg-white/10 backdrop-blur-xl rounded-3xl max-w-2xl mx-auto">
          <h2 className="text-2xl font-bold mb-4">Welcome back, {user.name}!</h2>
          <p className="opacity-90">
            {user.role === 'citizen' && 'Report new issues or check your reported problems.'}
            {user.role === 'worker' && 'Find new jobs and place bids on open issues.'}
            {user.role === 'admin' && 'Manage the platform and view analytics.'}
          </p>
        </div>
      )}
    </div>
  )
}
