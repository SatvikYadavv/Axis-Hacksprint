import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { LogOut, User } from 'lucide-react'

export default function Navbar() {
  const { user, logout, isAuthenticated } = useAuth()
  const location = useLocation()

  return (
    <nav className="bg-white/10 backdrop-blur-md border-b border-white/20">
      <div className="container mx-auto px-4">
        <div className="flex justify-between items-center py-4">
          <Link to="/" className="text-2xl font-bold text-white">
            🛠️ ByTea
          </Link>
          
          <div className="flex items-center space-x-4">
            <Link
              to="/issues"
              className={`px-4 py-2 rounded-lg transition-all ${
                location.pathname === '/issues'
                  ? 'bg-white/20 text-white'
                  : 'text-white/80 hover:text-white hover:bg-white/10'
              }`}
            >
              Issues
            </Link>
            
            {isAuthenticated && user.role === 'worker' && (
              <Link
                to="/worker"
                className={`px-4 py-2 rounded-lg transition-all ${
                  location.pathname === '/worker'
                    ? 'bg-white/20 text-white'
                    : 'text-white/80 hover:text-white hover:bg-white/10'
                }`}
              >
                Dashboard
              </Link>
            )}
            
            {isAuthenticated && user.role === 'admin' && (
              <Link
                to="/admin"
                className={`px-4 py-2 rounded-lg transition-all ${
                  location.pathname === '/admin'
                    ? 'bg-white/20 text-white'
                    : 'text-white/80 hover:text-white hover:bg-white/10'
                }`}
              >
                Admin
              </Link>
            )}
            
            {isAuthenticated ? (
              <div className="flex items-center space-x-2">
                <User className="w-5 h-5 text-white" />
                <span className="text-white text-sm">{user.name}</span>
                <button
                  onClick={logout}
                  className="p-2 hover:bg-white/20 rounded-lg transition-all"
                >
                  <LogOut className="w-5 h-5 text-white" />
                </button>
              </div>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-4 py-2 bg-white/20 text-white rounded-lg hover:bg-white/30 transition-all"
                >
                  Login
                </Link>
                <Link
                  to="/register"
                  className="px-4 py-2 bg-white text-blue-600 rounded-lg hover:bg-opacity-90 transition-all font-medium"
                >
                  Sign Up
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  )
}
