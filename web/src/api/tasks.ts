import apiClient from './client'
import type { Task, TaskListResponse } from './types'

export const tasksApi = {
  getAll: () => apiClient.get<TaskListResponse>('/api/v1/tasks'),
  getById: (id: string) => apiClient.get<Task>(`/api/v1/tasks/${id}`),
  create: (task: Partial<Task>) => apiClient.post<Task>('/api/v1/tasks', task),
  update: (id: string, task: Partial<Task>) => apiClient.put<Task>(`/api/v1/tasks/${id}`, task),
  delete: (id: string) => apiClient.delete(`/api/v1/tasks/${id}`),
  enable: (id: string) => apiClient.post<Task>(`/api/v1/tasks/${id}/enable`, { enabled: true }),
  disable: (id: string) => apiClient.post<Task>(`/api/v1/tasks/${id}/enable`, { enabled: false }),
}
