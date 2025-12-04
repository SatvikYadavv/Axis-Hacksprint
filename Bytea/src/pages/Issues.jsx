import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { issuesAPI } from '../services/api'
import IssueCard from '../components/IssueCard'
import { useAuth } from '../hooks/useAuth'
import { MapPin, Filter, UploadCloud } from 'lucide-react'
import { toast } from 'react-hot-toast'
import LocationPicker from '../components/LocationPicker'

export default function Issues() {
  const { user } = useAuth()
  const [categoryFilter, setCategoryFilter] = useState('all')
  const [search, setSearch] = useState('')
  const [showForm, setShowForm] = useState(false)

  const [form, setForm] = useState({
    title: '',
    description: '',
    category: 'Pothole',
    address: '',
    latitude: null,
    longitude: null,
  })

  const [files, setFiles] = useState([])

  const queryClient = useQueryClient()

  // Fetch issues
  const { data, isLoading } = useQuery(['issues', categoryFilter], () =>
    issuesAPI.list({
      category: categoryFilter !== 'all' ? categoryFilter : undefined,
    }),
  )

  const issues = data?.data?.issues || data?.issues || []

  const categories = [
    'all',
    'Pothole',
    'Water Leakage',
    'Garbage Overflow',
    'Streetlight Issue',
    'Drainage Problem',
  ]

  const filteredIssues = issues.filter((issue) =>
    search
      ? issue.title.toLowerCase().includes(search.toLowerCase()) ||
        issue.category?.toLowerCase().includes(search.toLowerCase())
      : true,
  )

  const handleChange = (e) => {
    const { name, value } = e.target
    setForm((f) => ({ ...f, [name]: value }))
  }

  const handleLocationChange = ({ latitude, longitude }) => {
    setForm((f) => ({ ...f, latitude, longitude }))
  }

  const handleFilesChange = (e) => {
    const selected = Array.from(e.target.files || [])
    setFiles(selected)
  }

  const createIssueMutation = useMutation(
    async () => {
      const payload = {
        title: form.title,
        description: form.description,
        category: form.category,
        latitude: form.latitude,
        longitude: form.longitude,
        address: form.address,
      }

      if (!payload.latitude || !payload.longitude) {
        throw new Error('Please select a location on the map.')
      }

      const res = await issuesAPI.create(payload)
      const issueId = res.data.id

      if (files.length > 0) {
        await issuesAPI.uploadFiles(issueId, files)
      }

      return res
    },
    {
      onSuccess: () => {
        toast.success('Issue reported successfully!')
        setShowForm(false)
        setForm({
          title: '',
          description: '',
          category: 'Pothole',
          address: '',
          latitude: null,
          longitude: null,
        })
        setFiles([])
        queryClient.invalidateQueries(['issues'])
      },
      onError: (err) => {
        toast.error(err?.response?.data?.detail || err.message || 'Failed to create issue.')
      },
    },
  )

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!user || user.role !== 'citizen') {
      toast.error('Only logged-in citizens can report issues.')
      return
    }
    createIssueMutation.mutate()
  }

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-white" />
      </div>
    )
  }

  return (
    <div className="text-white">
      {/* Top controls */}
      <div className="flex flex-col md:flex-row gap-6 mb-8 items-center justify-between">
        <div className="flex items-center bg-white/10 backdrop-blur-xl px-6 py-3 rounded-2xl">
          <MapPin className="w-5 h-5 mr-2" />
          <input
            type="text"
            placeholder="Search issues near you..."
            className="bg-transparent border-none outline-none text-white placeholder-white/70 w-64"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <div className="flex items-center space-x-2 bg-white/10 backdrop-blur-xl px-4 py-2 rounded-xl">
          <Filter className="w-5 h-5" />
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="bg-transparent border-none outline-none text-white font-medium"
          >
            {categories.map((cat) => (
              <option key={cat} value={cat} className="bg-gray-800 text-white">
                {cat === 'all' ? 'All Categories' : cat}
              </option>
            ))}
          </select>
        </div>

        {user && user.role === 'citizen' && (
          <button
            onClick={() => setShowForm((s) => !s)}
            className="px-6 py-3 bg-white text-blue-600 rounded-xl font-semibold hover:bg-opacity-90 transition-all"
          >
            {showForm ? 'Close Form' : 'Report New Issue'}
          </button>
        )}
      </div>

      {/* Create Issue Form */}
      {showForm && (
        <div className="mb-8 bg-white/10 backdrop-blur-xl rounded-2xl p-6 border border-white/20">
          <h2 className="text-xl font-semibold mb-4">Report an Issue</h2>
          <form onSubmit={handleSubmit} className="grid md:grid-cols-2 gap-4">
            <div className="md:col-span-2">
              <label className="block text-sm mb-1">Title</label>
              <input
                name="title"
                value={form.title}
                onChange={handleChange}
                required
                className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
              />
            </div>

            <div className="md:col-span-2">
              <label className="block text-sm mb-1">Description</label>
              <textarea
                name="description"
                rows="3"
                value={form.description}
                onChange={handleChange}
                required
                className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
              />
            </div>

            <div>
              <label className="block text-sm mb-1">Category</label>
              <select
                name="category"
                value={form.category}
                onChange={handleChange}
                className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
              >
                {categories
                  .filter((c) => c !== 'all')
                  .map((cat) => (
                    <option
                      key={cat}
                      value={cat}
                      className="bg-gray-800 text-white"
                    >
                      {cat}
                    </option>
                  ))}
              </select>
            </div>

            <div>
              <label className="block text-sm mb-1">Address (short text)</label>
              <input
                name="address"
                value={form.address}
                onChange={handleChange}
                required
                className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
              />
            </div>

            <div className="md:col-span-2">
              <LocationPicker
                lat={form.latitude}
                lon={form.longitude}
                onChange={handleLocationChange}
              />
            </div>

            <div className="md:col-span-2">
              <label className="block text-sm mb-1 flex items-center gap-2">
                <UploadCloud className="w-4 h-4" />
                Photos / Videos (optional)
              </label>
              <input
                type="file"
                multiple
                accept="image/*,video/*"
                onChange={handleFilesChange}
                className="w-full text-sm text-white/80 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-white file:text-blue-600 hover:file:bg-opacity-90"
              />
              {files.length > 0 && (
                <p className="text-xs text-white/60 mt-1">
                  Selected files: {files.length}
                </p>
              )}
            </div>

            <div className="md:col-span-2 flex justify-end">
              <button
                type="submit"
                disabled={createIssueMutation.isLoading}
                className="px-6 py-3 bg-white text-blue-600 rounded-xl font-semibold hover:bg-opacity-90 disabled:opacity-60"
              >
                {createIssueMutation.isLoading ? 'Submitting...' : 'Submit'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Issues grid */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredIssues.map((issue) => (
          <IssueCard key={issue.id} issue={issue} />
        ))}
      </div>

      {filteredIssues.length === 0 && (
        <div className="text-center py-24">
          <div className="text-6xl mb-4">🚀</div>
          <h2 className="text-3xl font-bold mb-4">No issues found</h2>
          <p className="text-xl opacity-90 mb-8">
            Be the first to report an issue in your area!
          </p>
          {user && user.role === 'citizen' && (
            <button
              onClick={() => setShowForm(true)}
              className="px-8 py-4 bg-white text-blue-600 rounded-xl font-bold text-lg hover:scale-105 transition-all shadow-2xl"
            >
              Report First Issue
            </button>
          )}
        </div>
      )}
    </div>
  )
}
