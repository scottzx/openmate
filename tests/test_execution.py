#!/usr/bin/env python3
"""Test script to execute a task with Claude CLI."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from openmate.core.config import ConfigLoader
from openmate.core.scheduler import TaskScheduler
from openmate.models.database import init_db, get_session
from openmate.models.crud import TaskRepository


async def main():
    """Main test function."""
    print("🚀 OpenMate Execution Test")
    print("=" * 60)

    # Load configuration
    print("\n1️⃣  Loading configuration...")
    config_loader = ConfigLoader()
    settings = config_loader.load_settings()
    print(f"   ✓ Loaded settings from config/settings.yaml")

    # Initialize database
    print("\n2️⃣  Initializing database...")
    await init_db(
        database_url=settings.database.url,
        echo=settings.database.echo
    )
    print(f"   ✓ Database: {settings.database.url}")

    # Initialize scheduler
    print("\n3️⃣  Initializing scheduler...")
    scheduler = TaskScheduler(
        db_session_factory=get_session,
        mcp_config_path=settings.mcp.config_path,
        max_concurrent=settings.scheduler.max_workers,
    )
    print(f"   ✓ Scheduler created (max_workers={settings.scheduler.max_workers})")

    # Start scheduler
    print("\n4️⃣  Starting scheduler...")
    await scheduler.start()
    print("   ✓ Scheduler started")

    # Create a simple test task
    print("\n5️⃣  Creating test task...")
    async with get_session() as session:
        task_repo = TaskRepository(session)

        # Check if task already exists
        existing = await task_repo.get("test_time_task")

        if existing:
            print("   ✓ Task already exists, using it")
            task = existing
        else:
            task_data = {
                "id": "test_time_task",
                "name": "Tell me the time",
                "description": "Test task to get current time",
                "enabled": True,
                "schedule_type": "none",  # Manual only
                "schedule_expression": "",
                "system_prompt": "You are a helpful assistant.",
                "user_prompt_template": "告诉我当前的时间",
                "output_format": "json",
                "timeout": 60,
                "max_retries": 3,
                "retry_delay": 60,
                "retry_on_failure": True,
                "required_env_vars": [],
            }

            task = await task_repo.create(task_data)
            print(f"   ✓ Created task: {task.id}")

    # Trigger execution
    print("\n6️⃣  Triggering task execution...")
    print(f"   Task: {task.name}")
    print(f"   Prompt: {task.user_prompt_template}")

    execution = await scheduler.trigger_task(task.id)
    print(f"\n   ✓ Execution created: {execution.id}")
    print(f"   Status: {execution.status.value}")

    # Wait a bit and check result
    print("\n7️⃣  Waiting for execution to complete...")
    await asyncio.sleep(2)

    # Fetch updated execution
    async with get_session() as session:
        from openmate.models.crud import ExecutionRepository
        exec_repo = ExecutionRepository(session)
        execution = await exec_repo.get(execution.id)

    print(f"\n   Final Status: {execution.status.value}")

    if execution.claude_session_id:
        print(f"\n🔑 Session ID: {execution.claude_session_id}")

    if execution.request_uuid:
        print(f"🆔 Request UUID: {execution.request_uuid}")

    # API Metrics
    if execution.duration_ms is not None:
        print(f"\n⏱️  Duration:")
        print(f"   - Total: {execution.duration_ms}ms")
        if execution.duration_api_ms:
            print(f"   - API: {execution.duration_api_ms}ms")

    if execution.num_turns is not None:
        print(f"\n🔄 Turns: {execution.num_turns}")

    if execution.total_cost_usd is not None:
        print(f"\n💰 Cost: ${execution.total_cost_usd:.6f}")

    if execution.usage_stats:
        print(f"\n📊 Token Usage:")
        import json
        print(json.dumps(execution.usage_stats, indent=3))

    if execution.output_text:
        print(f"\n📤 Result:")
        print("-" * 60)
        print(execution.output_text)
        print("-" * 60)

    if execution.error_message:
        print(f"\n❌ Error: {execution.error_message}")

    # Cleanup
    print("\n8️⃣  Stopping scheduler...")
    await scheduler.stop()
    print("   ✓ Scheduler stopped")

    print("\n✅ Test complete!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
