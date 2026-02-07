import apiClient from './client'
import type { Task } from './types'

export const tasksApi = {
  getAll: () => apiClient.get<Task[]>('/api/v1/tasks'),
  getById: (id: string) => apiClient.get<Task>(`/api/v1/tasks/${id}`),
  create: (task: Partial<Task>) => apiClient.post<Task>('/api/v1/tasks', task),
  update: (id: string, task: Partial<Task>) => apiClient.put<Task>(`/api/v1/tasks/${id}`, task),
  delete: (id: string) => apiClient.delete(`/api/v1/tasks/${id}`),
  enable: (id: string) => apiClient.post(`/api/v1/tasks/${id}/enable`),
  disable: (id: string) => apiClient.post(`/api/v1/tasks/${id}/disable`),
}
