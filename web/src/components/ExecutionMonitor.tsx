import { useEffect, useRef, useState } from 'react'
import { useWebSocket } from '@/hooks/useWebSocket'
import type { TaskExecution, ExecutionStatus } from '@/api/types'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Button } from '@/components/ui/button'
import ReactMarkdown from 'react-markdown'
import { cn } from '@/lib/utils'

interface ExecutionMonitorProps {
  executionId: string
  taskId: string
  initialStatus?: TaskExecution['status']
}

export default function ExecutionMonitor({ executionId, taskId: _taskId, initialStatus }: ExecutionMonitorProps) {
  const [status, setStatus] = useState<ExecutionStatus>(initialStatus || 'pending')
  const [logs, setLogs] = useState<string[]>([])
  const [output, setOutput] = useState('')
  const [autoScroll, setAutoScroll] = useState(true)
  const scrollRef = useRef<HTMLDivElement>(null)

  const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
  const wsUrl = apiBaseUrl.replace('http', 'ws') + `/api/v1/ws/execution/${executionId}`

  const { connected } = useWebSocket(wsUrl, {
    onMessage: (data: unknown) => {
      const message = data as {
        type: string
        payload?: { line?: string; status?: ExecutionStatus; content?: string; format?: string }
      }

      switch (message.type) {
        case 'log':
          if (message.payload?.line) {
            setLogs((prev) => [...prev, message.payload!.line!])
          }
          break

        case 'status_update':
          if (message.payload?.status) {
            setStatus(message.payload.status)
          }
          break

        case 'output':
          if (message.payload?.content) {
            setOutput((prev) => prev + message.payload!.content!)
          }
          break

        case 'completed':
          setStatus('completed')
          break

        case 'failed':
          setStatus('failed')
          break
      }
    },
  })

  // Auto-scroll to bottom
  useEffect(() => {
    if (autoScroll && scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [logs, output, autoScroll])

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

  return (
    <Card className="w-full">
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Execution Monitor</CardTitle>
          <div className="flex items-center gap-2">
            <Badge variant={connected ? 'default' : 'destructive'}>
              {connected ? 'Connected' : 'Disconnected'}
            </Badge>
            <Badge variant={getStatusBadgeVariant(status)}>
              {status}
            </Badge>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {/* Logs */}
          <ScrollArea className="h-[400px] w-full rounded-md border p-4">
            <div
              ref={scrollRef}
              className={cn(
                'font-mono text-sm space-y-1',
                !autoScroll && 'overflow-auto'
              )}
            >
              {logs.length === 0 && output === '' && (
                <div className="text-muted-foreground">Waiting for logs...</div>
              )}
              {logs.map((log, i) => (
                <div key={i} className="text-foreground whitespace-pre-wrap break-words">
                  {log}
                </div>
              ))}
              {output && (
                <div className="mt-4 p-4 bg-muted rounded-md">
                  <div className="prose prose-sm max-w-none dark:prose-invert">
                    <ReactMarkdown>{output}</ReactMarkdown>
                  </div>
                </div>
              )}
            </div>
          </ScrollArea>

          {/* Controls */}
          <div className="flex items-center gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setAutoScroll(!autoScroll)}
            >
              {autoScroll ? 'Disable Auto-scroll' : 'Enable Auto-scroll'}
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
