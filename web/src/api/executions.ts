import apiClient from './client'
import type { TaskExecution, ExecutionListResponse, ExecutionStatus, ResumeMode } from './types'

export const executionsApi = {
  getAll: (params?: { page?: number; page_size?: number; task_id?: string; status?: ExecutionStatus }) =>
    apiClient.get<ExecutionListResponse>('/api/v1/executions', { params }),
  getById: (id: string) => apiClient.get<TaskExecution>(`/api/v1/executions/${id}`),
  run: (taskId: string, envVars?: Record<string, string>) =>
    apiClient.post<TaskExecution>('/api/v1/executions/run', { task_id: taskId, env_vars: envVars }),
  resume: (id: string, mode: ResumeMode) =>
    apiClient.post<TaskExecution>(`/api/v1/executions/${id}/resume`, { mode }),
  cancel: (id: string) => apiClient.delete(`/api/v1/executions/${id}`),
}
