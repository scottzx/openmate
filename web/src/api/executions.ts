import apiClient from './client'
import type { TaskExecution, PaginatedResponse, ExecutionFilter, ResumeMode } from './types'

export const executionsApi = {
  getAll: (params?: { page?: number; page_size?: number; filters?: ExecutionFilter }) =>
    apiClient.get<PaginatedResponse<TaskExecution>>('/api/v1/executions', { params }),
  getById: (id: string) => apiClient.get<TaskExecution>(`/api/v1/executions/${id}`),
  run: (taskId: string, envVars?: Record<string, string>) =>
    apiClient.post<TaskExecution>('/api/v1/executions/run', { task_id: taskId, env_vars: envVars }),
  resume: (id: string, mode: ResumeMode) =>
    apiClient.post<TaskExecution>(`/api/v1/executions/${id}/resume`, { mode }),
  cancel: (id: string) => apiClient.delete(`/api/v1/executions/${id}`),
}
