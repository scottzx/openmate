#!/usr/bin/env python3
"""Comprehensive API test suite for OpenMate."""

import json
import sys
import time
from typing import Any, Dict

import requests

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

# Test results tracking
test_results = {
    "passed": [],
    "failed": [],
    "errors": [],
}


def test_health_check():
    """Test 1: Health check endpoint."""
    print("\n=== Test 1: Health Check ===")
    try:
        response = requests.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "openmate-api"
        test_results["passed"].append("Health check")
        print("✓ PASSED: Health check endpoint")
        return True
    except Exception as e:
        test_results["failed"].append(f"Health check: {str(e)}")
        print(f"✗ FAILED: {e}")
        return False


def test_swagger_docs():
    """Test 2: Swagger UI documentation."""
    print("\n=== Test 2: Swagger UI ===")
    try:
        response = requests.get(f"{BASE_URL}/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
        test_results["passed"].append("Swagger UI")
        print("✓ PASSED: Swagger UI accessible")
        return True
    except Exception as e:
        test_results["failed"].append(f"Swagger UI: {str(e)}")
        print(f"✗ FAILED: {e}")
        return False


def test_openapi_schema():
    """Test 3: OpenAPI schema."""
    print("\n=== Test 3: OpenAPI Schema ===")
    try:
        response = requests.get(f"{BASE_URL}/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "paths" in schema
        test_results["passed"].append("OpenAPI schema")
        print("✓ PASSED: OpenAPI schema accessible")
        return True
    except Exception as e:
        test_results["failed"].append(f"OpenAPI schema: {str(e)}")
        print(f"✗ FAILED: {e}")
        return False


def test_list_tasks_empty():
    """Test 4: List tasks (should be empty initially)."""
    print("\n=== Test 4: List Tasks (Empty) ===")
    try:
        response = requests.get(f"{API_BASE}/tasks")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"Found {len(data)} existing tasks")
        test_results["passed"].append("List tasks empty")
        print("✓ PASSED: List tasks endpoint works")
        return data
    except Exception as e:
        test_results["failed"].append(f"List tasks empty: {str(e)}")
        print(f"✗ FAILED: {e}")
        return []


def test_create_task():
    """Test 5: Create a new task."""
    print("\n=== Test 5: Create Task ===")
    task_data = {
        "name": "test_task",
        "description": "Test task created via API",
        "prompt": "Say hello world",
        "enabled": True,
        "schedule_type": "manual",
    }
    try:
        response = requests.post(f"{API_BASE}/tasks", json=task_data)
        if response.status_code == 201:
            data = response.json()
            assert "id" in data
            assert data["name"] == task_data["name"]
            test_results["passed"].append("Create task")
            print(f"✓ PASSED: Task created with ID {data['id']}")
            return data
        else:
            error_detail = response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text
            test_results["errors"].append(f"Create task returned {response.status_code}: {error_detail}")
            print(f"✗ ERROR: Create task returned {response.status_code}: {error_detail}")
            return None
    except Exception as e:
        test_results["errors"].append(f"Create task exception: {str(e)}")
        print(f"✗ ERROR: {e}")
        return None


def test_get_task(task_id: str):
    """Test 6: Get task by ID."""
    print(f"\n=== Test 6: Get Task {task_id} ===")
    try:
        response = requests.get(f"{API_BASE}/tasks/{task_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        test_results["passed"].append("Get task by ID")
        print("✓ PASSED: Get task by ID")
        return data
    except Exception as e:
        test_results["failed"].append(f"Get task by ID: {str(e)}")
        print(f"✗ FAILED: {e}")
        return None


def test_list_tasks_with_data():
    """Test 7: List tasks (should have at least one)."""
    print("\n=== Test 7: List Tasks (With Data) ===")
    try:
        response = requests.get(f"{API_BASE}/tasks")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        test_results["passed"].append("List tasks with data")
        print(f"✓ PASSED: Found {len(data)} task(s)")
        return data
    except Exception as e:
        test_results["failed"].append(f"List tasks with data: {str(e)}")
        print(f"✗ FAILED: {e}")
        return []


def test_update_task(task_id: str):
    """Test 8: Update task."""
    print(f"\n=== Test 8: Update Task {task_id} ===")
    update_data = {"description": "Updated description via API"}
    try:
        response = requests.put(f"{API_BASE}/tasks/{task_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["description"] == update_data["description"]
        test_results["passed"].append("Update task")
        print("✓ PASSED: Task updated successfully")
        return data
    except Exception as e:
        test_results["failed"].append(f"Update task: {str(e)}")
        print(f"✗ FAILED: {e}")
        return None


def test_enable_task(task_id: str):
    """Test 9: Enable task."""
    print(f"\n=== Test 9: Enable Task {task_id} ===")
    try:
        response = requests.post(f"{API_BASE}/tasks/{task_id}/enable")
        assert response.status_code == 200
        data = response.json()
        assert data.get("enabled") == True
        test_results["passed"].append("Enable task")
        print("✓ PASSED: Task enabled")
        return data
    except Exception as e:
        test_results["failed"].append(f"Enable task: {str(e)}")
        print(f"✗ FAILED: {e}")
        return None


def test_disable_task(task_id: str):
    """Test 10: Disable task."""
    print(f"\n=== Test 10: Disable Task {task_id} ===")
    try:
        response = requests.post(f"{API_BASE}/tasks/{task_id}/disable")
        assert response.status_code == 200
        data = response.json()
        assert data.get("enabled") == False
        test_results["passed"].append("Disable task")
        print("✓ PASSED: Task disabled")
        return data
    except Exception as e:
        test_results["failed"].append(f"Disable task: {str(e)}")
        print(f"✗ FAILED: {e}")
        return None


def test_list_executions():
    """Test 11: List executions."""
    print("\n=== Test 11: List Executions ===")
    try:
        response = requests.get(f"{API_BASE}/executions")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        test_results["passed"].append("List executions")
        print(f"✓ PASSED: Found {len(data)} execution(s)")
        return data
    except Exception as e:
        test_results["failed"].append(f"List executions: {str(e)}")
        print(f"✗ FAILED: {e}")
        return []


def test_trigger_execution(task_id: str):
    """Test 12: Trigger task execution."""
    print(f"\n=== Test 12: Trigger Execution for Task {task_id} ===")
    try:
        response = requests.post(f"{API_BASE}/executions/run", json={"task_id": task_id})
        if response.status_code in [200, 201, 202]:
            data = response.json()
            assert "execution_id" in data or "id" in data
            test_results["passed"].append("Trigger execution")
            execution_id = data.get("execution_id") or data.get("id")
            print(f"✓ PASSED: Execution triggered with ID {execution_id}")
            return data
        else:
            error_detail = response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text
            test_results["errors"].append(f"Trigger execution returned {response.status_code}: {error_detail}")
            print(f"✗ ERROR: Trigger execution returned {response.status_code}: {error_detail}")
            return None
    except Exception as e:
        test_results["errors"].append(f"Trigger execution exception: {str(e)}")
        print(f"✗ ERROR: {e}")
        return None


def test_get_execution(execution_id: str):
    """Test 13: Get execution details."""
    print(f"\n=== Test 13: Get Execution {execution_id} ===")
    try:
        response = requests.get(f"{API_BASE}/executions/{execution_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == execution_id
        test_results["passed"].append("Get execution by ID")
        print("✓ PASSED: Get execution by ID")
        return data
    except Exception as e:
        test_results["failed"].append(f"Get execution by ID: {str(e)}")
        print(f"✗ FAILED: {e}")
        return None


def test_daemon_status():
    """Test 14: Get daemon status."""
    print("\n=== Test 14: Daemon Status ===")
    try:
        response = requests.get(f"{API_BASE}/daemon/status")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        test_results["passed"].append("Daemon status")
        print(f"✓ PASSED: Daemon status is {data.get('status')}")
        return data
    except Exception as e:
        test_results["failed"].append(f"Daemon status: {str(e)}")
        print(f"✗ FAILED: {e}")
        return None


def test_delete_task(task_id: str):
    """Test 15: Delete task."""
    print(f"\n=== Test 15: Delete Task {task_id} ===")
    try:
        response = requests.delete(f"{API_BASE}/tasks/{task_id}")
        assert response.status_code == 200 or response.status_code == 204
        test_results["passed"].append("Delete task")
        print("✓ PASSED: Task deleted")

        # Verify deletion
        verify_response = requests.get(f"{API_BASE}/tasks/{task_id}")
        assert verify_response.status_code == 404
        print("✓ VERIFIED: Task no longer exists")
        return True
    except Exception as e:
        test_results["failed"].append(f"Delete task: {str(e)}")
        print(f"✗ FAILED: {e}")
        return False


def test_error_handling():
    """Test 16: Error handling - invalid task ID."""
    print("\n=== Test 16: Error Handling - Invalid Task ID ===")
    try:
        fake_id = "non-existent-id-12345"
        response = requests.get(f"{API_BASE}/tasks/{fake_id}")
        assert response.status_code == 404
        test_results["passed"].append("Error handling - 404")
        print("✓ PASSED: Correctly returns 404 for invalid task ID")
        return True
    except Exception as e:
        test_results["failed"].append(f"Error handling: {str(e)}")
        print(f"✗ FAILED: {e}")
        return False


def test_invalid_data():
    """Test 17: Invalid data submission."""
    print("\n=== Test 17: Invalid Data Submission ===")
    try:
        invalid_task = {"name": "", "prompt": ""}  # Missing required fields
        response = requests.post(f"{API_BASE}/tasks", json=invalid_task)
        # Should return 422 or 400 for validation error
        assert response.status_code in [400, 422]
        test_results["passed"].append("Invalid data rejection")
        print("✓ PASSED: Correctly rejects invalid data")
        return True
    except Exception as e:
        test_results["failed"].append(f"Invalid data: {str(e)}")
        print(f"✗ FAILED: {e}")
        return False


def print_summary():
    """Print test summary."""
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Total Passed: {len(test_results['passed'])}")
    print(f"Total Failed: {len(test_results['failed'])}")
    print(f"Total Errors: {len(test_results['errors'])}")

    if test_results["passed"]:
        print("\n✓ PASSED TESTS:")
        for test in test_results["passed"]:
            print(f"  - {test}")

    if test_results["failed"]:
        print("\n✗ FAILED TESTS:")
        for test in test_results["failed"]:
            print(f"  - {test}")

    if test_results["errors"]:
        print("\n✗ ERRORS:")
        for error in test_results["errors"]:
            print(f"  - {error}")

    print("\n" + "=" * 60)


def main():
    """Run all tests."""
    print("OpenMate API Test Suite")
    print("=" * 60)
    print(f"Testing API at: {BASE_URL}")
    print("=" * 60)

    # Basic endpoint tests
    test_health_check()
    test_swagger_docs()
    test_openapi_schema()

    # Task management tests
    existing_tasks = test_list_tasks_empty()
    created_task = test_create_task()

    if created_task:
        task_id = created_task.get("id")
        test_get_task(task_id)
        test_list_tasks_with_data()
        test_update_task(task_id)
        test_enable_task(task_id)
        test_disable_task(task_id)

        # Execution tests
        test_list_executions()
        execution = test_trigger_execution(task_id)

        if execution:
            execution_id = execution.get("execution_id") or execution.get("id")
            if execution_id:
                time.sleep(1)  # Give it a moment
                test_get_execution(execution_id)

        # Cleanup
        test_delete_task(task_id)

    # Daemon tests
    test_daemon_status()

    # Error handling tests
    test_error_handling()
    test_invalid_data()

    # Print summary
    print_summary()

    # Return exit code
    total_issues = len(test_results["failed"]) + len(test_results["errors"])
    sys.exit(0 if total_issues == 0 else 1)


if __name__ == "__main__":
    main()
