import apiClient from './client'
import type { DaemonStatus } from './types'

export const daemonApi = {
  getStatus: () => apiClient.get<DaemonStatus>('/api/v1/daemon/status'),
  start: () => apiClient.post('/api/v1/daemon/start'),
  stop: () => apiClient.post('/api/v1/daemon/stop'),
  restart: () => apiClient.post('/api/v1/daemon/restart'),
}
