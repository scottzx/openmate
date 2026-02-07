import { useState, useEffect } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { tasksApi } from '@/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Switch } from '@/components/ui/switch'
import { ArrowLeft, Save } from 'lucide-react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'
import type { Task } from '@/api/types'

export default function TaskEditor() {
  const navigate = useNavigate()
  const { id } = useParams()
  const queryClient = useQueryClient()
  const isEditing = !!id

  const [formData, setFormData] = useState({
    name: '',
    description: '',
    enabled: true,
    schedule_type: 'none' as 'cron' | 'interval' | 'none',
    schedule_expression: '',
    system_prompt: '',
    user_prompt_template: '',
    output_format: 'text' as 'json' | 'text' | 'stream-json',
    json_schema: '',
    timeout: 300,
    max_retries: 3,
    retry_delay: 60,
    retry_on_failure: true,
    claude_model: 'claude-sonnet-4-20250514',
    required_env_vars: [] as string[],
  })

  const [envVarInput, setEnvVarInput] = useState('')

  // Fetch task if editing
  const { data: task, isLoading } = useQuery({
    queryKey: ['tasks', id],
    queryFn: async () => {
      const res = await tasksApi.getById(id!)
      return res.data
    },
    enabled: isEditing,
  })

  useEffect(() => {
    if (task) {
      setFormData({
        name: task.name,
        description: task.description,
        enabled: task.enabled,
        schedule_type: task.schedule_type,
        schedule_expression: task.schedule_expression,
        system_prompt: task.system_prompt,
        user_prompt_template: task.user_prompt_template,
        output_format: task.output_format,
        json_schema: task.json_schema ? JSON.stringify(task.json_schema, null, 2) : '',
        timeout: task.timeout,
        max_retries: task.max_retries,
        retry_delay: task.retry_delay,
        retry_on_failure: task.retry_on_failure,
        claude_model: task.claude_model,
        required_env_vars: task.required_env_vars,
      })
    }
  }, [task])

  // Create task mutation
  const createMutation = useMutation({
    mutationFn: (data: Partial<Task>) => tasksApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
      toast.success('Task created')
      navigate('/tasks')
    },
  })

  // Update task mutation
  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<Task> }) =>
      tasksApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
      toast.success('Task updated')
      navigate('/tasks')
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()

    // Validate
    if (!formData.name.trim()) {
      toast.error('Name is required')
      return
    }
    if (!formData.system_prompt.trim()) {
      toast.error('System prompt is required')
      return
    }
    if (formData.schedule_type === 'cron' && !formData.schedule_expression.trim()) {
      toast.error('Cron expression is required for cron schedule')
      return
    }

    const data: Partial<Task> = {
      ...formData,
      json_schema:
        formData.output_format === 'json' && formData.json_schema
          ? JSON.parse(formData.json_schema)
          : undefined,
    }

    if (isEditing) {
      updateMutation.mutate({ id: id!, data })
    } else {
      createMutation.mutate(data)
    }
  }

  const addEnvVar = () => {
    if (envVarInput.trim() && !formData.required_env_vars.includes(envVarInput.trim())) {
      setFormData({
        ...formData,
        required_env_vars: [...formData.required_env_vars, envVarInput.trim()],
      })
      setEnvVarInput('')
    }
  }

  const removeEnvVar = (varName: string) => {
    setFormData({
      ...formData,
      required_env_vars: formData.required_env_vars.filter((v) => v !== varName),
    })
  }

  if (isEditing && isLoading) {
    return <div className="p-8">Loading...</div>
  }

  return (
    <div className="p-8 space-y-6 max-w-4xl">
      <div className="flex items-center gap-4">
        <Link to="/tasks">
          <Button variant="ghost" size="icon">
            <ArrowLeft className="h-4 w-4" />
          </Button>
        </Link>
        <div>
          <h1 className="text-3xl font-bold">{isEditing ? 'Edit Task' : 'New Task'}</h1>
          <p className="text-muted-foreground">
            {isEditing ? 'Update task configuration' : 'Create a new Claude task'}
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Basic Info */}
        <Card>
          <CardHeader>
            <CardTitle>Basic Information</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="name">Name *</Label>
              <Input
                id="name"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                placeholder="My Task"
                required
              />
            </div>
            <div>
              <Label htmlFor="description">Description</Label>
              <Textarea
                id="description"
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                placeholder="Describe what this task does..."
                rows={3}
              />
            </div>
            <div className="flex items-center space-x-2">
              <Switch
                id="enabled"
                checked={formData.enabled}
                onCheckedChange={(checked) => setFormData({ ...formData, enabled: checked })}
              />
              <Label htmlFor="enabled">Enabled</Label>
            </div>
          </CardContent>
        </Card>

        {/* Schedule */}
        <Card>
          <CardHeader>
            <CardTitle>Schedule</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="schedule_type">Schedule Type</Label>
              <Select
                value={formData.schedule_type}
                onValueChange={(value: 'cron' | 'interval' | 'none') =>
                  setFormData({ ...formData, schedule_type: value })
                }
              >
                <SelectTrigger id="schedule_type">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="none">Manual (No Schedule)</SelectItem>
                  <SelectItem value="cron">Cron Expression</SelectItem>
                  <SelectItem value="interval">Interval</SelectItem>
                </SelectContent>
              </Select>
            </div>
            {formData.schedule_type !== 'none' && (
              <div>
                <Label htmlFor="schedule_expression">
                  {formData.schedule_type === 'cron' ? 'Cron Expression' : 'Interval (seconds)'}
                </Label>
                <Input
                  id="schedule_expression"
                  value={formData.schedule_expression}
                  onChange={(e) =>
                    setFormData({ ...formData, schedule_expression: e.target.value })
                  }
                  placeholder={formData.schedule_type === 'cron' ? '0 * * * *' : '60'}
                />
                <p className="text-xs text-muted-foreground mt-1">
                  {formData.schedule_type === 'cron'
                    ? 'Use standard cron format (min hour day month weekday)'
                    : 'Interval in seconds between runs'}
                </p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Prompts */}
        <Card>
          <CardHeader>
            <CardTitle>Prompts</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="system_prompt">System Prompt *</Label>
              <Textarea
                id="system_prompt"
                value={formData.system_prompt}
                onChange={(e) => setFormData({ ...formData, system_prompt: e.target.value })}
                placeholder="You are a helpful assistant..."
                rows={4}
                required
              />
            </div>
            <div>
              <Label htmlFor="user_prompt_template">User Prompt Template</Label>
              <Textarea
                id="user_prompt_template"
                value={formData.user_prompt_template}
                onChange={(e) =>
                  setFormData({ ...formData, user_prompt_template: e.target.value })
                }
                placeholder="Process this data: ${DATA}"
                rows={4}
              />
              <p className="text-xs text-muted-foreground mt-1">
                Use {'${VAR}'} syntax for environment variables
              </p>
            </div>
          </CardContent>
        </Card>

        {/* Output */}
        <Card>
          <CardHeader>
            <CardTitle>Output Settings</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="output_format">Output Format</Label>
              <Select
                value={formData.output_format}
                onValueChange={(value: 'json' | 'text' | 'stream-json') =>
                  setFormData({ ...formData, output_format: value })
                }
              >
                <SelectTrigger id="output_format">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="text">Text</SelectItem>
                  <SelectItem value="json">JSON</SelectItem>
                  <SelectItem value="stream-json">Stream JSON</SelectItem>
                </SelectContent>
              </Select>
            </div>
            {formData.output_format === 'json' && (
              <div>
                <Label htmlFor="json_schema">JSON Schema</Label>
                <Textarea
                  id="json_schema"
                  value={formData.json_schema}
                  onChange={(e) => setFormData({ ...formData, json_schema: e.target.value })}
                  placeholder='{"type": "object", "properties": {...}}'
                  rows={6}
                  className="font-mono text-sm"
                />
              </div>
            )}
          </CardContent>
        </Card>

        {/* Settings */}
        <Card>
          <CardHeader>
            <CardTitle>Settings</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-3 gap-4">
              <div>
                <Label htmlFor="timeout">Timeout (seconds)</Label>
                <Input
                  id="timeout"
                  type="number"
                  value={formData.timeout}
                  onChange={(e) =>
                    setFormData({ ...formData, timeout: parseInt(e.target.value) || 300 })
                  }
                />
              </div>
              <div>
                <Label htmlFor="max_retries">Max Retries</Label>
                <Input
                  id="max_retries"
                  type="number"
                  value={formData.max_retries}
                  onChange={(e) =>
                    setFormData({ ...formData, max_retries: parseInt(e.target.value) || 0 })
                  }
                />
              </div>
              <div>
                <Label htmlFor="retry_delay">Retry Delay (seconds)</Label>
                <Input
                  id="retry_delay"
                  type="number"
                  value={formData.retry_delay}
                  onChange={(e) =>
                    setFormData({ ...formData, retry_delay: parseInt(e.target.value) || 60 })
                  }
                />
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <Switch
                id="retry_on_failure"
                checked={formData.retry_on_failure}
                onCheckedChange={(checked) =>
                  setFormData({ ...formData, retry_on_failure: checked })
                }
              />
              <Label htmlFor="retry_on_failure">Retry on Failure</Label>
            </div>
            <div>
              <Label htmlFor="claude_model">Claude Model</Label>
              <Input
                id="claude_model"
                value={formData.claude_model}
                onChange={(e) => setFormData({ ...formData, claude_model: e.target.value })}
              />
            </div>
            <div>
              <Label>Required Environment Variables</Label>
              <div className="flex gap-2 mt-1">
                <Input
                  value={envVarInput}
                  onChange={(e) => setEnvVarInput(e.target.value)}
                  placeholder="VAR_NAME"
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault()
                      addEnvVar()
                    }
                  }}
                />
                <Button type="button" onClick={addEnvVar} variant="outline">
                  Add
                </Button>
              </div>
              {formData.required_env_vars.length > 0 && (
                <div className="flex flex-wrap gap-2 mt-2">
                  {formData.required_env_vars.map((v) => (
                    <span
                      key={v}
                      className="bg-secondary text-secondary-foreground px-2 py-1 rounded text-sm flex items-center gap-1"
                    >
                      {v}
                      <button
                        type="button"
                        onClick={() => removeEnvVar(v)}
                        className="hover:text-destructive"
                      >
                        ×
                      </button>
                    </span>
                  ))}
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Actions */}
        <div className="flex gap-4">
          <Button type="submit" disabled={createMutation.isPending || updateMutation.isPending}>
            <Save className="h-4 w-4 mr-2" />
            {isEditing ? 'Update' : 'Create'} Task
          </Button>
          <Link to="/tasks">
            <Button type="button" variant="outline">
              Cancel
            </Button>
          </Link>
        </div>
      </form>
    </div>
  )
}
