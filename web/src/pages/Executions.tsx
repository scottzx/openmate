import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { executionsApi } from '@/api'
import type { TaskExecution, ExecutionStatus } from '@/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Link } from 'react-router-dom'
import { format } from 'date-fns'

export default function Executions() {
  const [page, setPage] = useState(1)
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [taskFilter, setTaskFilter] = useState<string>('')

  // Fetch executions
  const { data: executionsData, isLoading } = useQuery({
    queryKey: ['executions', { page, status: statusFilter, task_id: taskFilter }],
    queryFn: async () => {
      const params: { page: number; page_size: number; status?: ExecutionStatus; task_id?: string } = {
        page,
        page_size: 20,
      }
      if (statusFilter !== 'all') {
        params.status = statusFilter as ExecutionStatus
      }
      if (taskFilter) {
        params.task_id = taskFilter
      }
      const res = await executionsApi.getAll(params)
      return res.data
    },
    refetchInterval: 5000, // Auto-refresh for running executions
  })
  const executions = executionsData?.executions || []
  const total = executionsData?.total || 0

  const getStatusBadgeVariant = (status: ExecutionStatus) => {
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

  const totalPages = Math.ceil(total / 20)

  return (
    <div className="p-8 space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Executions</h1>
        <p className="text-muted-foreground">Task execution history</p>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex gap-4">
            <Input
              placeholder="Filter by task ID..."
              value={taskFilter}
              onChange={(e) => setTaskFilter(e.target.value)}
              className="max-w-sm"
            />
            <Select value={statusFilter} onValueChange={setStatusFilter}>
              <SelectTrigger className="w-[180px]">
                <SelectValue placeholder="Filter by status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Statuses</SelectItem>
                <SelectItem value="pending">Pending</SelectItem>
                <SelectItem value="running">Running</SelectItem>
                <SelectItem value="completed">Completed</SelectItem>
                <SelectItem value="failed">Failed</SelectItem>
                <SelectItem value="timeout">Timeout</SelectItem>
                <SelectItem value="cancelled">Cancelled</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* Executions Table */}
      <Card>
        <CardHeader>
          <CardTitle>Executions ({total})</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="text-center py-8 text-muted-foreground">Loading...</div>
          ) : executions.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              No executions found. Run a task to see results.
            </div>
          ) : (
            <>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Task ID</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Started</TableHead>
                    <TableHead>Duration</TableHead>
                    <TableHead>Attempt</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {executions.map((execution) => (
                    <TableRow key={execution.id}>
                      <TableCell className="font-medium">{execution.task_id}</TableCell>
                      <TableCell>
                        <Badge variant={getStatusBadgeVariant(execution.status)}>
                          {execution.status}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        {execution.started_at
                          ? format(new Date(execution.started_at), 'MMM d, HH:mm:ss')
                          : '-'}
                      </TableCell>
                      <TableCell>
                        {execution.duration_seconds ? `${execution.duration_seconds}s` : '-'}
                      </TableCell>
                      <TableCell>#{execution.attempt_number}</TableCell>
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

              {/* Pagination */}
              {totalPages > 1 && (
                <div className="flex items-center justify-end gap-2 mt-4">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setPage((p) => Math.max(1, p - 1))}
                    disabled={page === 1}
                  >
                    Previous
                  </Button>
                  <span className="text-sm">
                    Page {page} of {totalPages}
                  </span>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                    disabled={page === totalPages}
                  >
                    Next
                  </Button>
                </div>
              )}
            </>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
