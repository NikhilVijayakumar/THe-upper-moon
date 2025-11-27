# src.moon.client_demo
"""
Client demonstration for Pravaha API.
Shows how to interact with both streaming and non-streaming endpoints.
"""
import asyncio
import httpx
import json
from typing import AsyncIterator


# Server configuration
BASE_URL = "http://localhost:8000"
API_PREFIX = "/api"


async def test_health_check():
    """Test the health endpoint"""
    print("\n" + "="*60)
    print("Testing Health Check Endpoint")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")


async def test_utility_endpoint(task_name: str):
    """Test a non-streaming utility endpoint"""
    print("\n" + "="*60)
    print(f"Testing Utility Endpoint: {task_name}")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}{API_PREFIX}/run/utility",
            json={"task_name": task_name}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")


async def test_streaming_endpoint(task_name: str):
    """Test a streaming application endpoint with SSE"""
    print("\n" + "="*60)
    print(f"Testing Streaming Endpoint: {task_name}")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        async with client.stream(
            "POST",
            f"{BASE_URL}{API_PREFIX}/run/application/stream",
            json={"task_name": task_name},
            timeout=30.0
        ) as response:
            print(f"Status: {response.status_code}")
            print(f"Content-Type: {response.headers.get('content-type')}")
            print("\nStreaming response:")
            print("-" * 60)
            
            # Read and parse SSE stream
            full_response = []
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:].strip()  # Remove "data: " prefix
                    if data == "[DONE]":
                        print("\n[Stream Complete]")
                        break
                    full_response.append(data)
                    print(data, end="", flush=True)
            
            print("\n" + "-" * 60)
            print(f"Total chunks received: {len(full_response)}")


async def test_enum_endpoints():
    """Test the enum discovery endpoints"""
    print("\n" + "="*60)
    print("Testing Enum Discovery Endpoints")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        # Get utility types
        response = await client.get(f"{BASE_URL}{API_PREFIX}/enums/util-types")
        util_types = response.json()
        print(f"\nAvailable Utility Types: {util_types}")
        
        # Get application types
        response = await client.get(f"{BASE_URL}{API_PREFIX}/enums/application-types")
        app_types = response.json()
        print(f"Available Application Types: {app_types}")
        
        # Get execution targets
        response = await client.get(f"{BASE_URL}{API_PREFIX}/enums/execution-targets")
        exec_targets = response.json()
        print(f"Available Execution Targets: {exec_targets}")


async def main():
    """Run all demonstrations"""
    print("\n" + "🚀" * 30)
    print("Pravaha Client Demonstration")
    print("🚀" * 30)
    
    try:
        # Test health check
        await test_health_check()
        
        # Test enum endpoints
        await test_enum_endpoints()
        
        # Test all utility endpoints
        await test_utility_endpoint("get_version")
        await test_utility_endpoint("health_check")
        await test_utility_endpoint("get_status")
        await test_utility_endpoint("validate_config")
        
        # Test all streaming endpoints
        await test_streaming_endpoint("chat")
        await test_streaming_endpoint("summarize")
        await test_streaming_endpoint("generate_code")
        await test_streaming_endpoint("translate")
        
        print("\n" + "✅" * 30)
        print("All tests completed successfully!")
        print("✅" * 30 + "\n")
        
    except httpx.ConnectError:
        print("\n❌ Error: Could not connect to server!")
        print("Make sure the server is running: python -m src.moon.server")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
