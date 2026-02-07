import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { tasksApi, executionsApi } from '@/api'
import type { Task, TaskListResponse } from '@/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { Plus, MoreHorizontal, Power, PowerOff, Trash2, Play } from 'lucide-react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'
import { format } from 'date-fns'

export default function Tasks() {
  const queryClient = useQueryClient()
  const [filter, setFilter] = useState<'all' | 'enabled' | 'disabled'>('all')
  const [search, setSearch] = useState('')

  // Fetch tasks
  const { data: tasksData, isLoading } = useQuery<TaskListResponse>({
    queryKey: ['tasks'],
    queryFn: async () => {
      const res = await tasksApi.getAll()
      return res.data
    },
  })
  const tasks = tasksData?.tasks || []

  // Enable task mutation
  const enableMutation = useMutation({
    mutationFn: (id: string) => tasksApi.enable(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
      toast.success('Task enabled')
    },
  })

  // Disable task mutation
  const disableMutation = useMutation({
    mutationFn: (id: string) => tasksApi.disable(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
      toast.success('Task disabled')
    },
  })

  // Delete task mutation
  const deleteMutation = useMutation({
    mutationFn: (id: string) => tasksApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
      toast.success('Task deleted')
    },
  })

  // Run task mutation
  const runMutation = useMutation({
    mutationFn: (taskId: string) => executionsApi.run(taskId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['executions'] })
      toast.success('Task execution started')
    },
  })

  // Filter tasks
  const filteredTasks = tasks
    .filter((task: Task) => {
      if (filter === 'enabled') return task.enabled
      if (filter === 'disabled') return !task.enabled
      return true
    })
    .filter((task: Task) => task.name.toLowerCase().includes(search.toLowerCase()))

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Tasks</h1>
          <p className="text-muted-foreground">Manage your Claude tasks</p>
        </div>
        <Link to="/tasks/new">
          <Button>
            <Plus className="h-4 w-4 mr-2" />
            New Task
          </Button>
        </Link>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex gap-4">
            <Input
              placeholder="Search tasks..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="max-w-sm"
            />
            <div className="flex gap-2">
              <Button
                variant={filter === 'all' ? 'default' : 'outline'}
                onClick={() => setFilter('all')}
              >
                All
              </Button>
              <Button
                variant={filter === 'enabled' ? 'default' : 'outline'}
                onClick={() => setFilter('enabled')}
              >
                Enabled
              </Button>
              <Button
                variant={filter === 'disabled' ? 'default' : 'outline'}
                onClick={() => setFilter('disabled')}
              >
                Disabled
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Tasks Table */}
      <Card>
        <CardHeader>
          <CardTitle>Tasks ({filteredTasks.length})</CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="text-center py-8 text-muted-foreground">Loading...</div>
          ) : filteredTasks.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              {search || filter !== 'all' ? 'No tasks match your filters.' : 'No tasks yet. Create your first task.'}
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Schedule</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Last Run</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredTasks.map((task) => (
                  <TableRow key={task.id}>
                    <TableCell className="font-medium">
                      <Link to={`/tasks/${task.id}`} className="hover:underline">
                        {task.name}
                      </Link>
                    </TableCell>
                    <TableCell>
                      <code className="text-sm bg-muted px-2 py-1 rounded">
                        {task.schedule_expression || 'Manual'}
                      </code>
                    </TableCell>
                    <TableCell>
                      <Badge variant={task.enabled ? 'default' : 'secondary'}>
                        {task.enabled ? 'Enabled' : 'Disabled'}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-muted-foreground">
                      {task.updated_at ? format(new Date(task.updated_at), 'MMM d, HH:mm') : 'Never'}
                    </TableCell>
                    <TableCell className="text-right">
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="icon">
                            <MoreHorizontal className="h-4 w-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          <DropdownMenuItem asChild>
                            <Link to={`/tasks/${task.id}`}>Edit</Link>
                          </DropdownMenuItem>
                          <DropdownMenuItem
                            onClick={() =>
                              task.enabled
                                ? disableMutation.mutate(task.id)
                                : enableMutation.mutate(task.id)
                            }
                          >
                            {task.enabled ? (
                              <>
                                <PowerOff className="h-4 w-4 mr-2" />
                                Disable
                              </>
                            ) : (
                              <>
                                <Power className="h-4 w-4 mr-2" />
                                Enable
                              </>
                            )}
                          </DropdownMenuItem>
                          <DropdownMenuItem
                            onClick={() => runMutation.mutate(task.id)}
                          >
                            <Play className="h-4 w-4 mr-2" />
                            Run Now
                          </DropdownMenuItem>
                          <DropdownMenuItem
                            className="text-destructive"
                            onClick={() => deleteMutation.mutate(task.id)}
                          >
                            <Trash2 className="h-4 w-4 mr-2" />
                            Delete
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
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
