# Issue #001: Duplicate Task Execution Bug

**Status:** Open
**Priority:** Medium
**Created:** 2026-02-07
**Affected Components:** Frontend API, Scheduler, Execution Repository

## Description

The task execution system lacks protection against duplicate triggers, allowing the same task to be executed multiple times simultaneously. This can lead to:

- Wasted Claude API calls (increased costs)
- Duplicate execution records in database
- Confusing UI with multiple running executions of the same task
- Potential race conditions

## Observed Behavior

During testing, two tasks were triggered within **8.6 milliseconds** of each other:

```
test_time_task:   2026-02-07 15:27:07.839706
test_bash_task:   2026-02-07 15:27:07.848310
```

Both resulted in independent Claude API calls and separate execution records.

## Root Causes

### 1. Frontend Issues

**File:** [web/src/pages/Tasks.tsx:205-209](../../web/src/pages/Tasks.tsx#L205-L209)

```typescript
<DropdownMenuItem onClick={() => runMutation.mutate(task.id)}>
  <Play className="h-4 w-4 mr-2" />
  Run Now
</DropdownMenuItem>
```

**Problems:**
- No button disabled state during execution
- No debouncing mechanism
- Rapid multiple clicks trigger multiple API calls

### 2. Backend API Issues

**File:** [openmate/api/routes/executions.py:122](../../openmate/api/routes/executions.py#L122)

```python
execution = await scheduler.trigger_task(request.task_id)
```

**Problems:**
- No check for existing running executions
- No idempotency mechanism
- Creates new execution record on every request

### 3. Scheduler Issues

**File:** [openmate/core/scheduler.py:176-199](../../openmate/core/scheduler.py#L176-L199)

**Problems:**
- `trigger_task()` method doesn't check for concurrent executions
- No queue management for execution requests
- Allows multiple concurrent executions per task

### 4. Database Issues

**Problems:**
- No unique constraint on `(task_id, status)` for running executions
- Multiple execution records can exist for same task simultaneously

## Impact Assessment

### User Impact
- **Cost:** Duplicate Claude API calls waste money
- **Confusion:** Multiple executions shown in UI
- **Data:** Duplicate records clutter execution history

### System Impact
- **Load:** Unnecessary load on scheduler and database
- **Resources:** Wasted API quota and rate limits

## Reproduction Steps

1. Open the Tasks page in the frontend
2. Click "Run Now" button multiple times rapidly
3. Observe multiple execution records created in database
4. Multiple Claude API calls are initiated

## Proposed Solutions

### Option 1: Frontend Protection Only
- Disable "Run Now" button during execution
- Add debouncing to prevent rapid clicks
- **Pros:** Simple, quick fix
- **Cons:** Doesn't protect against direct API calls

### Option 2: Backend Check
- Check for existing running executions before creating new one
- Return error or existing execution if task already running
- **Pros:** Comprehensive protection
- **Cons:** Requires additional database query

### Option 3: Idempotency Key
- Generate unique idempotency key for each trigger request
- Store key in execution record
- Reject duplicate requests with same key
- **Pros:** Prevents duplicates across retries
- **Cons:** More complex implementation

### Option 4: Database Constraint
- Add partial unique index on `(task_id, status)` where status = RUNNING
- **Pros:** Database-level protection
- **Cons:** May require schema migration

## Recommended Approach

Implement combination of **Option 1 + Option 2**:

1. **Frontend:** Disable button during execution (prevents accidental double-clicks)
2. **Backend:** Check for running executions (prevents API-level duplicates)
3. **Scheduler:** Add `get_running_execution(task_id)` helper method

## Implementation Checklist

- [ ] Add `is_running` field to TaskExecution model or query for RUNNING status
- [ ] Implement `get_running_execution(task_id)` in ExecutionRepository
- [ ] Add check in `scheduler.trigger_task()` before creating new execution
- [ ] Return 409 Conflict if task already running with existing execution ID
- [ ] Frontend: Disable "Run Now" button when `task.is_running` is true
- [ ] Frontend: Show loading state during execution
- [ ] Add error handling for 409 response

## Related Files

- [web/src/pages/Tasks.tsx](../../web/src/pages/Tasks.tsx)
- [web/src/api/executions.ts](../../web/src/api/executions.ts)
- [openmate/api/routes/executions.py](../../openmate/api/routes/executions.py)
- [openmate/core/scheduler.py](../../openmate/core/scheduler.py)
- [openmate/models/execution.py](../../openmate/models/execution.py)
- [openmate/models/crud.py](../../openmate/models/crud.py)

## Notes

- The `max_concurrent` setting in scheduler limits total concurrent executions, but not per-task
- Current behavior allows intentional parallel executions of the same task (might be desired in some cases)
- Consider adding a configuration option to allow/disallow per-task concurrent executions
