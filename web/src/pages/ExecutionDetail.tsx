import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { executionsApi } from '@/api'
import type { TaskExecution } from '@/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { ArrowLeft, RefreshCw } from 'lucide-react'
import { Link } from 'react-router-dom'
import { format } from 'date-fns'
import ExecutionMonitor from '@/components/ExecutionMonitor'

export default function ExecutionDetail() {
  const { id } = useParams()

  // Fetch execution details
  const { data: execution, isLoading } = useQuery<TaskExecution>({
    queryKey: ['executions', id],
    queryFn: async () => {
      const res = await executionsApi.getById(id!)
      return res.data
    },
    refetchInterval: (query) => {
      // Poll more frequently if running
      const data = query.state.data as TaskExecution | undefined
      return data?.status === 'running' ? 2000 : false
    },
  })

  if (isLoading) {
    return <div className="p-8">Loading...</div>
  }

  if (!execution) {
    return <div className="p-8">Execution not found</div>
  }

  const getStatusBadgeVariant = (status: string) => {
    switch (status) {
      case 'completed':
        return 'default'
      case 'failed':
      case 'timeout':
        return 'destructive'
      case 'running':
        return 'secondary'
      default:
        return 'outline'
    }
  }

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Link to="/executions">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-4 w-4" />
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold">Execution Details</h1>
            <p className="text-muted-foreground">{execution.id}</p>
          </div>
        </div>
        {execution.status === 'failed' || execution.status === 'timeout' ? (
          <Button variant="outline">
            <RefreshCw className="h-4 w-4 mr-2" />
            Resume
          </Button>
        ) : null}
      </div>

      {/* Execution Metadata */}
      <Card>
        <CardHeader>
          <CardTitle>Metadata</CardTitle>
        </CardHeader>
        <CardContent>
          <dl className="grid grid-cols-2 gap-4">
            <div>
              <dt className="text-sm font-medium text-muted-foreground">Task ID</dt>
              <dd className="text-sm font-mono">{execution.task_id}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-muted-foreground">Status</dt>
              <dd>
                <Badge variant={getStatusBadgeVariant(execution.status)}>
                  {execution.status}
                </Badge>
              </dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-muted-foreground">Attempt</dt>
              <dd>#{execution.attempt_number}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-muted-foreground">Session ID</dt>
              <dd className="text-sm font-mono">{execution.claude_session_id || '-'}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-muted-foreground">Scheduled At</dt>
              <dd>{format(new Date(execution.scheduled_at), 'MMM d, yyyy HH:mm:ss')}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-muted-foreground">Started At</dt>
              <dd>
                {execution.started_at
                  ? format(new Date(execution.started_at), 'MMM d, yyyy HH:mm:ss')
                  : '-'}
              </dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-muted-foreground">Completed At</dt>
              <dd>
                {execution.completed_at
                  ? format(new Date(execution.completed_at), 'MMM d, yyyy HH:mm:ss')
                  : '-'}
              </dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-muted-foreground">Duration</dt>
              <dd>{execution.duration_seconds ? `${execution.duration_seconds}s` : '-'}</dd>
            </div>
          </dl>
        </CardContent>
      </Card>

      {/* Error Message */}
      {execution.error_message && (
        <Card className="border-destructive">
          <CardHeader>
            <CardTitle className="text-destructive">Error</CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="text-sm bg-muted p-4 rounded overflow-auto">
              {execution.error_message}
            </pre>
          </CardContent>
        </Card>
      )}

      {/* Real-time Logs */}
      <ExecutionMonitor executionId={execution.id} taskId={execution.task_id} initialStatus={execution.status} />
    </div>
  )
}
