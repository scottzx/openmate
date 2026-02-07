# QA/Test Engineer Tasks

## Project: OpenMate - Claude-Based Task Scheduler

**Total Estimated Time**: 20-25 hours
**Tech Stack**: pytest, pytest-cov, Playwright, pytest-asyncio, factory_boy

---

## Phase 1: Test Infrastructure Setup (Week 1)

### Task 1.1: Backend Test Framework
**Priority**: P0 (Critical)
**Estimated Time**: 3 hours
**Dependencies**: None

**Description**:
Set up pytest with fixtures and test database.

**Files**:
- [tests/conftest.py](../tests/conftest.py) - Pytest configuration
- [tests/fixtures/__init__.py](../tests/fixtures/) - Test fixtures
- [pytest.ini](../pytest.ini) - Pytest config

**Requirements**:
```ini
# pytest.ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts =
    -v
    --cov=openmate
    --cov-report=html
    --cov-report=term-missing
    --asyncio-mode=auto
```

**Fixtures Needed**:
- `db_session` - Test database session
- `test_client` - FastAPI test client
- `test_task` - Sample task object
- `test_execution` - Sample execution object
- `mock_claude` - Mocked Claude CLI

**Acceptance Criteria**:
- [ ] Pytest discovers and runs tests
- [ ] Test database creates in-memory
- [ ] Fixtures load correctly
- [ ] Coverage report generates
- [ ] Can run single test file

---

### Task 1.2: Frontend Test Framework
**Priority**: P0
**Estimated Time**: 2 hours
**Dependencies**: Frontend setup

**Description**:
Set up Vitest for component testing.

**Files**:
- [web/vitest.config.ts](../web/vitest.config.ts) - Vitest config
- [web/src/test/setup.ts](../web/src/test/setup.ts) - Test setup
- [web/src/test/utils.tsx](../web/src/test/utils.tsx) - Test utils

**Requirements**:
```typescript
// vitest.config.ts
export default defineConfig({
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/test/setup.ts',
    coverage: {
      provider: 'v8',
      reporter: ['text', 'html', 'json'],
    },
  },
})
```

**Test Utils**:
- Mock render with providers
- Mock React Query client
- Mock router
- User event helpers

**Acceptance Criteria**:
- [ ] Vitest runs tests
- [ ] jsdom environment works
- [ ] Coverage report generates
- [ ] Can debug tests in IDE

---

### Task 1.3: E2E Test Framework
**Priority**: P1
**Estimated Time**: 3 hours
**Dependencies**: Backend setup

**Description**:
Set up Playwright for end-to-end testing.

**Files**:
- [tests/e2e/conftest.py](../tests/e2e/conftest.py) - E2E config
- [playwright.config.ts](../playwright.config.ts) - Playwright config

**Test Scenarios**:
1. Create and execute task
2. View execution logs
3. Resume failed execution
4. Enable/disable task

**Acceptance Criteria**:
- [ ] Playwright installs browsers
- [ ] Can run E2E tests headless
- [ ] Tests can record on failure
- [ ] Parallel execution works
- [ ] CI integration works

---

## Phase 2: Backend Testing (Week 2)

### Task 2.1: Configuration Tests
**Priority**: P0
**Estimated Time**: 2 hours
**Dependencies**: Task 1.1

**Description**:
Test configuration loading and interpolation.

**File**: [tests/test_config.py](../tests/test_config.py)

**Test Cases**:
```python
def test_load_settings():
    """Test loading global settings"""

def test_load_tasks():
    """Test loading task definitions"""

def test_env_interpolation():
    """Test ${VAR} interpolation"""

def test_env_with_default():
    """Test ${VAR:-default} syntax"""

def test_missing_required_env():
    """Test error on missing required env var"""

def test_mcp_config_loading():
    """Test MCP server configuration"""
```

**Acceptance Criteria**:
- [ ] All test cases pass
- [ ] Edge cases covered
- [ ] Error messages validated
- [ ] Coverage > 80%

---

### Task 2.2: Database Model Tests
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 1.1

**Description**:
Test SQLAlchemy models and relationships.

**File**: [tests/test_models.py](../tests/test_models.py)

**Test Cases**:
```python
def test_task_creation():
    """Test creating a task"""

def test_task_validation():
    """Test task field validation"""

def test_execution_creation():
    """Test creating an execution"""

def test_execution_status_transitions():
    """Test status changes"""

def test_task_execution_relationship():
    """Test foreign key relationship"""

def test_execution_retry_logic():
    """Test retry scheduling"""
```

**Acceptance Criteria**:
- [ ] CRUD operations work
- [ ] Validations enforced
- [ ] Relationships work
- [ ] Cascade deletes work
- [ ] Indexes used (verify with EXPLAIN)

---

### Task 2.3: Executor Tests
**Priority**: P0
**Estimated Time**: 4 hours
**Dependencies**: Task 1.1

**Description**:
Test Claude CLI executor with mocks.

**File**: [tests/test_executor.py](../tests/test_executor.py)

**Test Cases**:
```python
def test_command_building():
    """Test Claude CLI command construction"""

def test_simple_execution():
    """Test executing simple prompt"""

def test_json_output_parsing():
    """Test JSON output parsing"""

def test_json_schema_validation():
    """Test schema validation"""

def test_timeout_handling():
    """Test timeout exception"""

def test_session_id_extraction():
    """Test extracting session ID"""

def test_resume_execution():
    """Test resume mode"""

def test_env_vars_passed():
    """Test environment variables passed to subprocess"""
```

**Acceptance Criteria**:
- [ ] Command built correctly
- [ ] Subprocess called with correct args
- [ ] Output parsed correctly
- [ ] Errors handled gracefully
- [ ] Mocks for external calls

---

### Task 2.4: Scheduler Tests
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 1.1

**Description**:
Test APScheduler wrapper.

**File**: [tests/test_scheduler.py](../tests/test_scheduler.py)

**Test Cases**:
```python
def test_scheduler_start_stop():
    """Test starting and stopping"""

def test_cron_trigger():
    """Test cron schedule triggers"""

def test_interval_trigger():
    """Test interval schedule triggers"""

def test_task_loading():
    """Test loading tasks from DB"""

def test_manual_trigger():
    """Test manually triggering task"""

def test_disabled_task_not_scheduled():
    """Test disabled tasks ignored"""

def test_reload_tasks():
    """Test reloading tasks"""
```

**Acceptance Criteria**:
- [ ] Scheduler starts cleanly
- [ ] Jobs scheduled correctly
- [ ] Triggers fire at expected times
- [ ] Manual trigger works
- [ ] Reload updates jobs

---

### Task 2.5: API Endpoint Tests
**Priority**: P0
**Estimated Time**: 5 hours
**Dependencies**: Task 1.1

**Description**:
Test all FastAPI endpoints.

**File**: [tests/test_api/](../tests/test_api/)

**Test Files**:
- `test_tasks_api.py` - Task CRUD
- `test_executions_api.py` - Execution history
- `test_daemon_api.py` - Daemon control
- `test_websocket.py` - WebSocket connections

**Test Cases**:
```python
# test_tasks_api.py
def test_list_tasks(client):
    """Test GET /api/tasks"""

def test_get_task(client, task_id):
    """Test GET /api/tasks/{id}"""

def test_create_task(client, task_data):
    """Test POST /api/tasks"""

def test_update_task(client, task_id, task_data):
    """Test PUT /api/tasks/{id}"""

def test_delete_task(client, task_id):
    """Test DELETE /api/tasks/{id}"""

def test_validation_error(client, invalid_data):
    """Test 400 on invalid data"""

# test_executions_api.py
def test_list_executions(client):
    """Test GET /api/executions"""

def test_trigger_execution(client, task_id):
    """Test POST /api/executions/run"""

def test_resume_execution(client, execution_id):
    """Test POST /api/executions/{id}/resume"""

# test_websocket.py
async def test_websocket_connect():
    """Test WebSocket connection"""

async def test_websocket_log_stream():
    """Test log streaming"""
```

**Acceptance Criteria**:
- [ ] All endpoints tested
- [ ] Status codes validated
- [ ] Response schemas validated
- [ ] Error cases covered
- [ ] Auth tests (when implemented)
- [ ] WebSocket tests work

---

## Phase 3: Frontend Testing (Week 3)

### Task 3.1: Component Unit Tests
**Priority**: P0
**Estimated Time**: 5 hours
**Dependencies**: Task 1.2

**Description**:
Test React components with Vitest.

**Files**:
- [web/src/components/__tests__/](../web/src/components/__tests__/)

**Components to Test**:
1. **TaskEditor**:
   - Form validation
   - Environment variable highlighting
   - Save/update actions

2. **ExecutionMonitor**:
   - WebSocket connection
   - Log display
   - Auto-scroll

3. **InteractiveRunner**:
   - Task selection
   - Env var input
   - Execute flow

4. **Dashboard**:
   - Stats calculation
   - Data fetching

**Acceptance Criteria**:
- [ ] Key components tested
- [ ] User interactions mocked
- [ ] Form validation tested
- [ ] Error handling tested
- [ ] Coverage > 70%

---

### Task 3.2: Integration Tests
**Priority**: P1
**Estimated Time**: 3 hours
**Dependencies**: Task 3.1

**Description**:
Test component integration with API.

**File**: [web/src/test/integration/](../web/src/test/integration/)

**Test Cases**:
```typescript
describe('Task Management Flow', () => {
  it('should create and execute task', async () => {
    // Create task
    // Verify in list
    // Execute task
    // View logs
  })

  it('should handle execution errors', async () => {
    // Trigger failing task
    // Show error message
    // Offer retry
  })
})

describe('Execution Monitoring', () => {
  it('should stream logs in real-time', async () => {
    // Connect to WebSocket
    // Receive logs
    // Display logs
  })
})
```

**Acceptance Criteria**:
- [ ] Multi-step flows tested
- [ ] API calls mocked
- [ ] WebSocket mocked
- [ ] Error scenarios covered

---

## Phase 4: E2E Testing (Week 4)

### Task 4.1: User Journey Tests
**Priority**: P0
**Estimated Time**: 5 hours
**Dependencies**: Task 1.3

**Description**:
End-to-end tests with Playwright.

**File**: [tests/e2e/journeys.spec.ts](../tests/e2e/journeys.spec.ts)

**Test Scenarios**:
```typescript
test('create and run task', async ({ page }) => {
  // Navigate to tasks page
  // Click "New Task"
  // Fill form
  // Save
  // Click "Run Now"
  // View execution logs
  // Verify completion
})

test('resume failed execution', async ({ page }) => {
  // Find failed execution
  // Click "Resume"
  // Select resume mode
  // Execute
  // Verify success
})

test('monitor running execution', async ({ page }) => {
  // Start task execution
  // Navigate to execution monitor
  // Verify logs streaming
  // Wait for completion
})

test('enable and disable task', async ({ page }) => {
  // Navigate to tasks
  // Disable task
  // Verify disabled
  // Enable task
  // Verify enabled
})
```

**Acceptance Criteria**:
- [ ] All journeys pass
- [ ] Tests run in CI
- [ ] Screenshots on failure
- [ ] Parallel execution works
- [ ] Cross-browser tested (Chrome, Firefox)

---

### Task 4.2: API Integration Tests
**Priority**: P1
**Estimated Time**: 3 hours
**Dependencies**: Task 2.5

**Description**:
Test API with real database (integration tests).

**File**: [tests/integration/test_api_integration.py](../tests/integration/test_api_integration.py)

**Test Cases**:
```python
def test_full_task_lifecycle():
    """Create task → Execute → View history"""
    # Create task via API
    # Trigger execution
    # Poll for completion
    # Verify in history

def test_concurrent_executions():
    """Test multiple tasks running simultaneously"""

def test_websocket_reconnect():
    """Test WebSocket reconnection logic"""

def test_database_transaction_rollback():
    """Test rollback on error"""
```

**Acceptance Criteria**:
- [ ] Integration tests pass
- [ ] Test database used
- [ ] Cleanup after tests
- [ ] Can run in parallel

---

## Phase 5: Performance & Load Testing (Week 5)

### Task 5.1: Load Testing
**Priority**: P1
**Estimated Time**: 3 hours
**Dependencies**: All features implemented

**Description**:
Test system under load with Locust.

**File**: [tests/load/locustfile.py](../tests/load/locustfile.py)

**Scenarios**:
```python
class TaskExecutionUser(HttpUser):
    def on_start(self):
        # Login (if auth)

    @task
    def create_task(self):
        # Create task

    @task(3)
    def view_executions(self):
        # View execution history

    @task(2)
    def trigger_execution(self):
        # Run task
```

**Load Profiles**:
- 10 concurrent users, 5 minutes
- 50 concurrent users, 10 minutes
- 100 concurrent users, 15 minutes

**Acceptance Criteria**:
- [ ] System handles 50 concurrent users
- [ ] Response time < 500ms (p95)
- [ ] No errors at normal load
- [ ] Graceful degradation at high load
- [ ] Database connection pool adequate

---

### Task 5.2: Stress Testing
**Priority**: P2
**Estimated Time**: 2 hours
**Dependencies**: Task 5.1

**Description**:
Find breaking points of the system.

**Tests**:
- Maximum concurrent executions
- Maximum WebSocket connections
- Database connection limit
- Disk space exhaustion

**Acceptance Criteria**:
- [ ] Breaking point identified
- [ ] Monitoring shows bottlenecks
- [ ] Recommendations documented
- [ ] Autoscaling thresholds defined

---

## Phase 6: Security Testing (Week 5)

### Task 6.1: Security Scanning
**Priority**: P0
**Estimated Time**: 2 hours
**Dependencies**: All features implemented

**Description**:
Automated security scanning.

**Tools**:
- **Bandit** - Python security linter
- **Safety** - Dependency vulnerability scanner
- **npm audit** - Frontend dependencies
- **Trivy** - Container vulnerabilities

**Acceptance Criteria**:
- [ ] Bandit scan passes
- [ ] Safety scan passes
- [ ] npm audit passes
- [ ] Container scan passes
- [ ] Critical vulnerabilities addressed

---

### Task 6.2: API Security Tests
**Priority**: P1
**Estimated Time**: 2 hours
**Dependencies**: Task 2.5

**Description**:
Test API security best practices.

**Tests**:
- SQL injection attempts
- XSS attempts
- CSRF protection (when auth added)
- Rate limiting
- Input validation
- Authentication bypass

**Acceptance Criteria**:
- [ ] SQL injection blocked
- [ ] XSS filtered
- [ ] Rate limiting works
- [ ] Input validation enforced
- [ ] Security report generated

---

## Phase 7: Documentation (Week 5)

### Task 7.1: Test Documentation
**Priority**: P1
**Estimated Time**: 2 hours
**Dependencies**: All tests

**Description**:
Document testing strategy and procedures.

**Documents**:
- [tests/README.md](../tests/README.md) - Test guide
- [docs/TESTING.md](../docs/TESTING.md) - Testing strategy

**Sections**:
- How to run tests
- Test structure
- Writing new tests
- CI/CD integration
- Troubleshooting

**Acceptance Criteria**:
- [ ] Test guide complete
- [ ] Examples provided
- [ ] CI instructions included
- [ ] Contributors can add tests

---

## Summary

### Test Coverage Goals
- **Backend**: > 80% code coverage
- **Frontend**: > 70% component coverage
- **E2E**: All critical paths covered
- **API**: 100% endpoint coverage

### Test Pyramid
```
        E2E Tests (10%)
       /             \
      /               \
     /    Integration (20%)
    /                   \
   /                     \
  /      Unit Tests (70%) \
 /_________________________\
```

### Test Execution Strategy

**Local Development**:
- Fast feedback (unit tests only)
- Run on file save (watch mode)

**Pre-commit**:
- Unit tests + linting
- Fast check (< 30 seconds)

**CI Pipeline**:
1. Lint (ruff, eslint)
2. Unit tests (pytest, vitest)
3. Integration tests
4. E2E tests (on main branch)
5. Security scans

**Pre-release**:
- Full test suite
- Load testing
- Security review

### Quality Gates
- [ ] All tests pass
- [ ] Coverage targets met
- [ ] No critical vulnerabilities
- [ ] Performance benchmarks pass
- [ ] Code review approved

---

## Next Steps

1. **Immediate**: Task 1.1 (Backend Test Framework)
2. **Week 1**: Complete Phase 1 (Infrastructure)
3. **Week 2**: Complete Phase 2 (Backend Tests)
4. **Week 3**: Complete Phase 3 (Frontend Tests)
5. **Week 4**: Complete Phase 4 (E2E Tests)
6. **Week 5**: Complete Phase 5-7 (Load, Security, Docs)

### Continuous Testing
- Tests run on every PR
- Failed tests block merge
- Coverage tracked over time
- Flaky tests identified and fixed
