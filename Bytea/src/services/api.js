import axios from 'axios'
import { toast } from 'react-hot-toast'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    toast.error(error.response?.data?.detail || 'Something went wrong!')
    return Promise.reject(error)
  }
)

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
}

export const issuesAPI = {
  list: (params = {}) => api.get('/issues', { params }),
  create: (data) => api.post('/issues', data),
  get: (id) => api.get(`/issues/${id}`),
  update: (id, data) => api.put(`/issues/${id}`, data),
  uploadImage: (id, file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post(`/issues/${id}/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

export const bidsAPI = {
  list: (issueId) => api.get(`/bids/${issueId}`),
  create: (data) => api.post('/bids', data),
  accept: (bidId) => api.put(`/bids/${bidId}/accept`),
}

export const analyticsAPI = {
  heatmap: () => api.get('/issues/heatmap'),
  admin: () => api.get('/admin/analytics'),
}

export default api
