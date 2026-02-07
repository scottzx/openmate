import { create } from 'zustand'
import type { Task, TaskExecution, DaemonStatus } from '../api/types'

interface AppStore {
  // State
  tasks: Task[]
  executions: TaskExecution[]
  daemonStatus: DaemonStatus
  selectedTask: Task | null
  selectedExecution: TaskExecution | null

  // Actions
  setTasks: (tasks: Task[]) => void
  setExecutions: (executions: TaskExecution[]) => void
  updateExecution: (execution: TaskExecution) => void
  setDaemonStatus: (status: DaemonStatus) => void
  setSelectedTask: (task: Task | null) => void
  setSelectedExecution: (execution: TaskExecution | null) => void

  // Computed helpers
  getEnabledTasks: () => Task[]
  getRunningExecutions: () => TaskExecution[]
}

export const useAppStore = create<AppStore>((set, get) => ({
  // Initial state
  tasks: [],
  executions: [],
  daemonStatus: { running: false },
  selectedTask: null,
  selectedExecution: null,

  // Actions
  setTasks: (tasks) => set({ tasks }),
  setExecutions: (executions) => set({ executions }),
  updateExecution: (execution) =>
    set((state) => ({
      executions: state.executions.map((e) => (e.id === execution.id ? execution : e)),
    })),
  setDaemonStatus: (status) => set({ daemonStatus: status }),
  setSelectedTask: (task) => set({ selectedTask: task }),
  setSelectedExecution: (execution) => set({ selectedExecution: execution }),

  // Computed helpers
  getEnabledTasks: () => get().tasks.filter((t) => t.enabled),
  getRunningExecutions: () => get().executions.filter((e) => e.status === 'running'),
}))
