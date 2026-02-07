// Task model matching backend
export interface Task {
  id: string
  name: string
  description: string
  enabled: boolean
  schedule_type: 'cron' | 'interval' | 'none'
  schedule_expression: string
  system_prompt: string
  user_prompt_template: string
  output_format: 'json' | 'text' | 'stream-json'
  json_schema?: object
  timeout: number
  max_retries: number
  retry_delay: number
  retry_on_failure: boolean
  claude_model: string
  required_env_vars: string[]
  created_at?: string
  updated_at?: string
}

// Execution model
export type ExecutionStatus = 'pending' | 'running' | 'completed' | 'failed' | 'timeout' | 'cancelled'

export interface TaskExecution {
  id: string
  task_id: string
  status: ExecutionStatus
  attempt_number: number
  claude_session_id?: string
  scheduled_at: string
  started_at?: string
  completed_at?: string
  duration_seconds?: number
  output_text?: string
  output_json?: object
  error_message?: string
  retry_scheduled_at?: string
}

// Daemon status
export interface DaemonStatus {
  running: boolean
  pid?: number
  uptime?: number
}

// API request/response types
export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

export interface ExecutionFilter {
  task_id?: string
  status?: ExecutionStatus
  date_from?: string
  date_to?: string
}

// Resume mode for execution
export type ResumeMode = 'continue' | 'retry' | 'branch'
