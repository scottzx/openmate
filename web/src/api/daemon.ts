import apiClient from './client'
import type { DaemonStatus, DaemonOperationResponse } from './types'

export const daemonApi = {
  getStatus: () => apiClient.get<DaemonStatus>('/api/v1/daemon/status'),
  start: () => apiClient.post<DaemonOperationResponse>('/api/v1/daemon/start'),
  stop: () => apiClient.post<DaemonOperationResponse>('/api/v1/daemon/stop'),
  restart: () => apiClient.post<DaemonOperationResponse>('/api/v1/daemon/restart'),
}
