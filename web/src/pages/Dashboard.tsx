import { useQuery } from '@tanstack/react-query'
import { tasksApi, executionsApi, daemonApi } from '@/api'
import type { Task, TaskExecution } from '@/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Badge } from '@/components/ui/badge'
import { LayoutDashboard, ListTodo, Activity, CheckCircle } from 'lucide-react'
import { Link } from 'react-router-dom'
import { format } from 'date-fns'

export default function Dashboard() {
  // Fetch tasks
  const { data: tasks = [] as Task[] } = useQuery<Task[]>({
    queryKey: ['tasks'],
    queryFn: async () => {
      const res = await tasksApi.getAll()
      return res.data
    },
  })

  // Fetch recent executions
  const { data: executionsData = { items: [] } } = useQuery<{
    items: TaskExecution[]
    total: number
  }>({
    queryKey: ['executions', { page: 1, page_size: 10 }],
    queryFn: async () => {
      const res = await executionsApi.getAll({ page: 1, page_size: 10 })
      return res.data
    },
  })

  // Fetch daemon status
  const { data: daemonStatus = { running: false } } = useQuery({
    queryKey: ['daemon-status'],
    queryFn: async () => {
      const res = await daemonApi.getStatus()
      return res.data
    },
    refetchInterval: 5000, // Poll every 5 seconds
  })

  // Calculate stats
  const totalTasks = tasks.length
  const enabledTasks = tasks.filter((t: Task) => t.enabled).length
  const runningExecutions = executionsData.items.filter(
    (e: TaskExecution) => e.status === 'running'
  ).length
  const completedExecutions = executionsData.items.filter(
    (e: TaskExecution) => e.status === 'completed'
  ).length
  const successRate =
    executionsData.items.length > 0
      ? Math.round((completedExecutions / executionsData.items.length) * 100)
      : 0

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
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground">Overview of your OpenMate tasks and executions</p>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Tasks</CardTitle>
            <ListTodo className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{totalTasks}</div>
            <p className="text-xs text-muted-foreground">{enabledTasks} enabled</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Running</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{runningExecutions}</div>
            <p className="text-xs text-muted-foreground">Active executions</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Success Rate</CardTitle>
            <CheckCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{successRate}%</div>
            <p className="text-xs text-muted-foreground">Last 10 executions</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Daemon Status</CardTitle>
            <LayoutDashboard className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {daemonStatus.running ? 'Running' : 'Stopped'}
            </div>
            <p className="text-xs text-muted-foreground">
              {daemonStatus.running ? `PID: ${daemonStatus.pid}` : 'Not running'}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Recent Executions */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Executions</CardTitle>
        </CardHeader>
        <CardContent>
          {executionsData.items.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              No executions yet. Run a task to see results.
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Task ID</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Started</TableHead>
                  <TableHead>Duration</TableHead>
                  <TableHead>Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {executionsData.items.map((execution) => (
                  <TableRow key={execution.id}>
                    <TableCell className="font-medium">{execution.task_id}</TableCell>
                    <TableCell>
                      <Badge variant={getStatusBadgeVariant(execution.status)}>
                        {execution.status}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      {execution.started_at
                        ? format(new Date(execution.started_at), 'MMM d, HH:mm')
                        : '-'}
                    </TableCell>
                    <TableCell>
                      {execution.duration_seconds ? `${execution.duration_seconds}s` : '-'}
                    </TableCell>
                    <TableCell>
                      <Link
                        to={`/executions/${execution.id}`}
                        className="text-sm text-primary hover:underline"
                      >
                        View
                      </Link>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
