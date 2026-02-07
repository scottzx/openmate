import { useWebSocket } from './useWebSocket'
import { useAppStore } from '../store'
import { toast } from 'sonner'
import type { DaemonStatus, TaskExecution } from '../api/types'

export function useGlobalStatus() {
  const { setDaemonStatus, updateExecution } = useAppStore()

  // Get WebSocket URL from API URL
  const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
  const wsUrl = apiBaseUrl.replace('http', 'ws') + '/api/v1/ws/status'

  const { connected } = useWebSocket(wsUrl, {
    onMessage: (data: unknown) => {
      const message = data as {
        type: string
        payload?: unknown
        task_name?: string
        error?: string
      }

      switch (message.type) {
        case 'daemon_status':
          setDaemonStatus(message.payload as DaemonStatus)
          break

        case 'execution_started':
          toast.info(`Task "${message.task_name}" started`)
          break

        case 'execution_completed':
          toast.success(`Task "${message.task_name}" completed`)
          // Refresh executions list would happen here via React Query
          break

        case 'execution_failed':
          toast.error(`Task "${message.task_name}" failed: ${message.error}`)
          break

        case 'execution_updated':
          // Update execution in store
          if (message.payload) {
            updateExecution(message.payload as TaskExecution)
          }
          break
      }
    },
    onError: (error) => {
      console.error('WebSocket error:', error)
      toast.error('Real-time connection lost')
    },
  })

  return { connected }
}
