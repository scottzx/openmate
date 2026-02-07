# Frontend Engineer Tasks

## Project: OpenMate - Claude-Based Task Scheduler

**Total Estimated Time**: 35-45 hours
**Tech Stack**: React 18, TypeScript, Vite, TailwindCSS, shadcn/ui, React Query, Zustand

---

## Phase 1: Project Setup (Week 1)

### Task 1.1: React Project Initialization
**Priority**: P0 (Critical)
**Estimated Time**: 2 hours
**Dependencies**: None

**Description**:
Set up React + Vite project with TypeScript and necessary dependencies.

**Steps**:
```bash
cd web
npm create vite@latest . -- --template react-ts
npm install
```

**Dependencies to Install**:
```json
{
  "dependencies": {
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "react-router-dom": "^6.28.0",
    "@tanstack/react-query": "^5.60.0",
    "zustand": "^5.0.0",
    "axios": "^1.7.0",
    "date-fns": "^4.1.0",
    "react-markdown": "^9.0.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.0",
    "typescript": "^5.6.0",
    "tailwindcss": "^3.4.0",
    "autoprefixer": "^10.4.0",
    "postcss": "^8.4.0"
  }
}
```

**Deliverables**:
- [x] `web/package.json`
- [x] `web/vite.config.ts`
- [x] `web/tsconfig.json`
- [x] `web/tailwind.config.js`
- [ ] `web/src/main.tsx` - Entry point
- [ ] `web/src/App.tsx` - Root component

---

### Task 1.2: UI Framework Setup (shadcn/ui)
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 1.1

**Description**:
Initialize shadcn/ui components and design system.

**Steps**:
```bash
npx shadcn@latest init
```

**Components to Install**:
```bash
npx shadcn@latest add button
npx shadcn@latest add card
npx shadcn@latest add input
npx shadcn@latest add label
npx shadcn@latest add textarea
npx shadcn@latest add select
npx shadcn@latest add dialog
npx shadcn@latest add toast
npx shadcn@latest add table
npx shadcn@latest add badge
npx shadcn@latest add tabs
npx shadcn@latest add switch
npx shadcn@latest add form
```

**Deliverables**:
- [ ] `web/src/components/ui/` - shadcn components
- [ ] Design tokens configured (colors, spacing)
- [ ] Dark mode support (optional)
- [ ] Global styles configured

---

### Task 1.3: API Client & State Management
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 1.1

**Description**:
Set up API client with axios and state management with Zustand.

**Files**:
- [web/src/api/client.ts](../web/src/api/client.ts) - Axios client
- [web/src/store/index.ts](../web/src/store/index.ts) - Zustand store
- [web/src/api/types.ts](../web/src/api/types.ts) - TypeScript types

**API Client Requirements**:
```typescript
// api/client.ts
export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 30000,
})

// Request interceptor for auth (future)
// Response interceptor for errors
```

**State Management**:
```typescript
// store/index.ts
interface AppState {
  tasks: Task[]
  executions: Execution[]
  daemonStatus: DaemonStatus
  // Actions...
}
```

**Acceptance Criteria**:
- [ ] Axios client configured with base URL
- [ ] Error interceptor handles API errors
- [ ] Zustand store created with initial state
- [ ] TypeScript types match backend API
- [ ] Environment variables for API URL

---

## Phase 2: Core Components (Week 2)

### Task 2.1: Layout & Navigation
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 1.2

**Description**:
Create main layout with navigation and routing.

**Files**:
- [web/src/components/Layout.tsx](../web/src/components/Layout.tsx)
- [web/src/components/Header.tsx](../web/src/components/Header.tsx)
- [web/src/components/Sidebar.tsx](../web/src/components/Sidebar.tsx)

**Requirements**:
- Responsive layout (sidebar + main content)
- Navigation links: Dashboard, Tasks, Executions
- Daemon status indicator in header
- Breadcrumbs for sub-pages

**Acceptance Criteria**:
- [ ] Layout works on desktop (>1024px)
- [ ] Layout works on tablet (768-1024px)
- [ ] Sidebar collapses on mobile
- [ ] Active route highlighted
- [ ] Daemon status shows (running/stopped)

---

### Task 2.2: Dashboard Page
**Priority**: P0
**Estimated Time**: 5 hours
**Dependencies**: Task 1.3, Task 2.1

**Description**:
Create dashboard with task overview and recent executions.

**File**: [web/src/pages/Dashboard.tsx](../web/src/pages/Dashboard.tsx)

**Components**:
- Task statistics cards (total, enabled, disabled, running)
- Recent executions table (last 10)
- Task schedule overview (next runs)
- Quick actions (run task, view logs)

**Data Requirements**:
```typescript
interface DashboardStats {
  totalTasks: number
  enabledTasks: number
  runningExecutions: number
  successRate: number
}

interface RecentExecution {
  id: string
  taskId: string
  status: ExecutionStatus
  startedAt: Date
  duration: number
}
```

**Acceptance Criteria**:
- [ ] Stats cards show correct numbers
- [ ] Recent executions update in real-time
- [ ] Can click execution to view details
- [ ] Can click task to view/edit
- [ ] Quick actions work correctly
- [ ] Empty states handled gracefully

---

### Task 2.3: Task List Page
**Priority**: P0
**Estimated Time**: 4 hours
**Dependencies**: Task 1.3, Task 2.1

**Description**:
Create task list with filtering and actions.

**File**: [web/src/pages/Tasks.tsx](../web/src/pages/Tasks.tsx)

**Features**:
- Table/list view of all tasks
- Filter by status (enabled/disabled)
- Sort by name, schedule, last run
- Actions: enable/disable, edit, delete, run now
- Next run time display

**Acceptance Criteria**:
- [ ] All tasks displayed
- [ ] Filtering works correctly
- [ ] Sorting works on all columns
- [ ] Enable/disable toggles task status
- [ ] Delete shows confirmation dialog
- [ ] Run now triggers execution
- [ ] Pagination for large lists

---

### Task 2.4: Task Editor Component
**Priority**: P0
**Estimated Time**: 6 hours
**Dependencies**: Task 1.3

**Description**:
Create form for creating/editing tasks.

**File**: [web/src/components/TaskEditor.tsx](../web/src/components/TaskEditor.tsx)

**Form Fields**:
1. **Basic Info**:
   - ID (auto-generated for new tasks)
   - Name
   - Description

2. **Schedule**:
   - Type: cron / interval / none
   - Cron expression (with helper)
   - Interval seconds

3. **Prompt**:
   - System prompt (textarea)
   - User prompt (textarea with ${VAR} highlighting)
   - Variable picker (from required_env_vars)

4. **Output**:
   - Format: json / text / stream-json
   - JSON Schema editor (for json format)

5. **Settings**:
   - Timeout (number input)
   - Max retries (number input)
   - Retry delay (number input)
   - Required env vars (tag input)

**Acceptance Criteria**:
- [ ] Form validates all fields
- [ ] Required field errors shown
- [ ] Environment variable syntax highlighted
- [ ] JSON schema editor has validation
- [ ] Cron expression helper works
- [ ] Save creates/updates task
- [ ] Cancel discards changes
- [ ] Draft saved to localStorage (optional)

---

### Task 2.5: Execution List Page
**Priority**: P0
**Estimated Time**: 4 hours
**Dependencies**: Task 1.3, Task 2.1

**Description**:
Create execution history page with filtering.

**File**: [web/src/pages/Executions.tsx](../web/src/pages/Executions.tsx)

**Features**:
- Paginated list of executions
- Filter by task, status, date range
- Sort by date, duration, status
- Status badges (pending, running, completed, failed, timeout)
- Click to view details

**Acceptance Criteria**:
- [ ] Paginated list loads correctly
- [ ] Filtering by task works
- [ ] Filtering by status works
- [ ] Date range picker works
- [ ] Status badges use correct colors
- [ ] Can view execution details
- [ ] Can resume failed executions

---

## Phase 3: Real-time Components (Week 3)

### Task 3.1: WebSocket Hook
**Priority**: P0
**Estimated Time**: 4 hours
**Dependencies**: Task 1.3

**Description**:
Create reusable WebSocket hook with auto-reconnect.

**File**: [web/src/hooks/useWebSocket.ts](../web/src/hooks/useWebSocket.ts)

**API**:
```typescript
interface UseWebSocketOptions {
  onMessage?: (data: any) => void
  onError?: (error: Event) => void
  reconnectInterval?: number
}

function useWebSocket(
  url: string,
  options?: UseWebSocketOptions
): {
  connected: boolean
  data: any
  error: Event | null
  sendMessage: (message: any) => void
}
```

**Features**:
- Auto-reconnect on disconnect
- Exponential backoff for retries
- Cleanup on unmount
- Connection status tracking

**Acceptance Criteria**:
- [ ] WebSocket connects successfully
- [ ] Messages received trigger callback
- [ ] Auto-reconnects after disconnect
- [ ] Reconnect uses exponential backoff
- [ ] Cleanup on component unmount
- [ ] Connection status visible in UI

---

### Task 3.2: Execution Monitor Component
**Priority**: P0
**Estimated Time**: 6 hours
**Dependencies**: Task 3.1

**Description**:
Create real-time execution log viewer.

**File**: [web/src/components/ExecutionMonitor.tsx](../web/src/components/ExecutionMonitor.tsx)

**Features**:
- WebSocket connection to execution stream
- Real-time log display
- Auto-scroll to bottom (toggleable)
- Syntax highlighting for JSON
- Claude output rendering (Markdown)
- Progress indicator
- Status updates

**UI Layout**:
```
┌─────────────────────────────────────┐
│ Task: data_cleaner    Status: Running │
│ Started: 2:30 PM    Duration: 45s    │
├─────────────────────────────────────┤
│ ▓▓▓▓▓▓▓▓▓▓▓░░░░░░ 60%              │
├─────────────────────────────────────┤
│ [LOGS - Auto-scrolling]             │
│ 2025-02-07 14:30:00 Starting task... │
│ 2025-02-07 14:30:05 Reading data...  │
│ 2025-02-07 14:30:10 Processing...    │
│ ...                                 │
└─────────────────────────────────────┘
```

**Acceptance Criteria**:
- [ ] WebSocket connects to execution
- [ ] Logs stream in real-time
- [ ] Auto-scroll toggles on/off
- [ ] JSON syntax highlighting works
- [ ] Markdown renders correctly
- [ ] Progress bar updates
- [ ] Can resume from timeout
- [ ] Handles disconnect gracefully

---

### Task 3.3: Global Status Updates
**Priority**: P1
**Estimated Time**: 3 hours
**Dependencies**: Task 3.1

**Description**:
Implement global status updates via WebSocket.

**File**: [web/src/hooks/useGlobalStatus.ts](../web/src/hooks/useGlobalStatus.ts)

**Features**:
- Subscribe to `/ws/status`
- Update daemon status in store
- Show notifications for task completions
- Toast notifications for errors

**Acceptance Criteria**:
- [ ] Status updates received via WebSocket
- [ ] Daemon status updates in header
- [ ] Task completion shows toast
- [ ] Failed task shows error toast
- [ ] Notifications are dismissible

---

### Task 3.4: Interactive Runner Component
**Priority**: P0
**Estimated Time**: 5 hours
**Dependencies**: Task 2.4, Task 3.1

**Description**:
Create component for manual task execution with resume support.

**File**: [web/src/components/InteractiveRunner.tsx](../web/src/components/InteractiveRunner.tsx)

**Features**:
- Task selector (dropdown)
- Environment variable input (key-value pairs)
- Session ID input (for resume)
- Resume mode selector (continue/retry/branch)
- Execute button
- Real-time output (reuses ExecutionMonitor)

**UI Flow**:
```
1. Select task from dropdown
2. (Optional) Enter env vars
3. (Optional) Enter session ID to resume
4. Select resume mode (if resuming)
5. Click "Execute"
6. Show ExecutionMonitor with logs
```

**Acceptance Criteria**:
- [ ] Task selector loads all tasks
- [ ] Env vars add/remove dynamically
- [ ] Session ID input validates format
- [ ] Resume mode shows descriptions
- [ ] Execute creates execution
- [ ] ExecutionMonitor shows output
- [ ] Can run multiple tasks in tabs

---

## Phase 4: Polish & UX (Week 4)

### Task 4.1: Loading & Empty States
**Priority**: P1
**Estimated Time**: 3 hours
**Dependencies**: All page components

**Description**:
Add loading skeletons and empty states to all pages.

**Components to Create**:
- `TaskListSkeleton`
- `ExecutionListSkeleton`
- `EmptyTaskList`
- `EmptyExecutionList`
- `LoadingSpinner`

**Acceptance Criteria**:
- [ ] Skeletons match final layout
- [ ] Skeletons have shimmer animation
- [ ] Empty states have helpful messages
- [ ] Empty states have call-to-action
- [ ] Loading states show progress

---

### Task 4.2: Error Handling & Validation
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 1.3

**Description**:
Implement comprehensive error handling and validation.

**Requirements**:
- Form validation on all inputs
- API error handling with user-friendly messages
- Toast notifications for errors
- Error boundaries for React errors

**Acceptance Criteria**:
- [ ] Form validation shows inline errors
- [ ] API errors show toast notifications
- [ ] 500 errors show generic message
- [ ] 404 errors show resource not found
- [ ] Network errors show retry option
- [ ] Error boundaries catch React errors

---

### Task 4.3: Toast Notification System
**Priority**: P1
**Estimated Time**: 2 hours
**Dependencies**: Task 1.2

**Description**:
Set up toast notifications using shadcn/ui.

**File**: [web/src/components/Toast.tsx](../web/src/components/Toast.tsx)

**Notification Types**:
- Success (task completed, task created)
- Error (execution failed, API error)
- Info (task started, status updated)
- Warning (timeout, retry scheduled)

**Acceptance Criteria**:
- [ ] Toast notifications appear on events
- [ ] Multiple toasts stack correctly
- [ ] Toast auto-dismisses after timeout
- [ ] Can manually dismiss toast
- [ ] Actions on toast (retry, view)

---

### Task 4.4: Responsive Design
**Priority**: P1
**Estimated Time**: 4 hours
**Dependencies**: All UI components

**Description**:
Ensure all pages work on mobile and tablet.

**Breakpoints**:
- Mobile: < 768px
- Tablet: 768px - 1024px
- Desktop: > 1024px

**Requirements**:
- Hamburger menu on mobile
- Collapsible sidebar
- Stacked layouts on mobile
- Touch-friendly buttons (min 44px)

**Acceptance Criteria**:
- [ ] Dashboard works on mobile
- [ ] Task list works on mobile
- [ ] Task editor works on mobile
- [ ] Execution monitor works on mobile
- [ ] No horizontal scrolling
- [ ] Touch targets adequate size

---

### Task 4.5: Performance Optimization
**Priority**: P2
**Estimated Time**: 3 hours
**Dependencies**: All components

**Description**:
Optimize performance for large datasets.

**Optimizations**:
- Virtual scrolling for long lists (react-window)
- Code splitting by route
- Lazy load components
- Image optimization (if any)
- Debounce search inputs

**Acceptance Criteria**:
- [ ] Virtual scrolling for 1000+ items
- [ ] Route-based code splitting
- [ ] Initial load < 2 seconds
- [ ] Time to interactive < 3 seconds
- [ ] Search inputs debounced

---

## Phase 5: Testing & Documentation (Week 5)

### Task 5.1: Component Testing
**Priority**: P1
**Estimated Time**: 5 hours
**Dependencies**: All components

**Description**:
Write unit tests for key components.

**Framework**: Vitest + React Testing Library

**Components to Test**:
- TaskEditor (form validation)
- ExecutionMonitor (log display)
- InteractiveRunner (execution flow)
- Dashboard (stats calculation)

**Target Coverage**: 70%

**Acceptance Criteria**:
- [ ] Test suite runs successfully
- [ ] Key user flows tested
- [ ] Edge cases covered
- [ ] Coverage report generated

---

### Task 5.2: E2E Testing
**Priority**: P2
**Estimated Time**: 4 hours
**Dependencies**: Task 5.1

**Description**:
Write end-to-end tests with Playwright.

**Scenarios**:
1. Create and run a task
2. View execution history
3. Resume a failed execution
4. Enable/disable a task

**Acceptance Criteria**:
- [ ] E2E tests run in CI
- [ ] Critical paths covered
- [ ] Tests are stable (no flakiness)

---

### Task 5.3: User Documentation
**Priority**: P2
**Estimated Time**: 2 hours
**Dependencies**: All features

**Description**:
Write user guide for the web interface.

**Sections**:
- Getting started
- Creating your first task
- Monitoring executions
- Troubleshooting common issues

**Deliverables**:
- [ ] User guide in `/docs/user-guide.md`
- [ ] Screenshots of key flows
- [ ] GIF of creating a task (optional)

---

### Task 5.4: Accessibility Audit
**Priority**: P2
**Estimated Time**: 2 hours
**Dependencies**: All components

**Description**:
Ensure application is accessible.

**Checks**:
- Keyboard navigation works
- ARIA labels on interactive elements
- Focus indicators visible
- Color contrast sufficient
- Screen reader compatible

**Tools**:
- axe DevTools
- Lighthouse accessibility audit

**Acceptance Criteria**:
- [ ] All pages accessible via keyboard
- [ ] ARIA labels present
- [ ] Color contrast WCAG AA
- [ ] Screen reader testing done

---

## Summary

### Critical Path
1. Task 1.1 → Task 1.2 → Task 1.3 → Task 2.1 → Task 2.4 → Task 3.2

### Parallel Work Opportunities
- **Week 2**: Task 2.2 (Dashboard) + Task 2.3 (TaskList) + Task 2.5 (Executions)
- **Week 3**: Task 3.2 (Monitor) + Task 3.3 (Global Status)
- **Week 4**: Task 4.1 (Loading) + Task 4.2 (Errors) + Task 4.3 (Toasts)

### Tech Stack Decisions
- **Vite** over CRA: Faster dev server, better build times
- **Zustand** over Redux: Simpler API, less boilerplate
- **shadcn/ui** over MUI: More customizable, Radix UI primitives
- **React Query** for server state: Caching, refetching, optimistic updates

### Design Considerations
- Use consistent spacing (4px grid)
- Limit color palette to 3-4 primary colors
- Use 16px as base font size
- Maintain 8pt grid system
- Dark mode support (optional)

### Browser Support
- Chrome/Edge: Last 2 versions
- Firefox: Last 2 versions
- Safari: Last 2 versions
- Mobile: iOS Safari 14+, Chrome Android

---

## Next Steps

1. **Immediate**: Start with Task 1.1 (React Setup) and Task 1.2 (shadcn/ui)
2. **Week 1**: Complete Phase 1 (Setup) + Task 2.1 (Layout)
3. **Week 2**: Complete Phase 2 (Core Components)
4. **Week 3**: Complete Phase 3 (Real-time Components)
5. **Week 4**: Complete Phase 4 (Polish & UX)
6. **Week 5**: Complete Phase 5 (Testing & Documentation)
