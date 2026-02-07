import axios from 'axios'

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor (for future auth)
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token when available
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle common errors
    if (error.response?.status === 401) {
      // Handle unauthorized
      console.error('Unauthorized access')
    } else if (error.response?.status === 500) {
      console.error('Server error')
    } else if (error.code === 'ERR_NETWORK') {
      console.error('Network error - is the API running?')
    }
    return Promise.reject(error)
  }
)

export default apiClient
