#!/usr/bin/env python3
"""
Test script for AutoGen Lambda Agent
"""

import json
import boto3
import time
from typing import Dict, Any

# Configuration
FUNCTION_NAME = "autogen-agent"  # Update with your function name
REGION = "us-east-1"  # Update with your region

# Initialize Lambda client
lambda_client = boto3.client('lambda', region_name=REGION)


def invoke_lambda(action: str, parameters: Dict = None) -> Dict[str, Any]:
    """Invoke the Lambda function with given action and parameters"""
    
    payload = {
        "action": action,
        "parameters": parameters or {}
    }
    
    print(f"📤 Invoking Lambda with action: {action}")
    print(f"   Parameters: {json.dumps(parameters, indent=2) if parameters else 'None'}")
    
    try:
        response = lambda_client.invoke(
            FunctionName=FUNCTION_NAME,
            InvocationType='RequestResponse',
            Payload=json.dumps(payload)
        )
        
        # Parse response
        response_payload = json.loads(response['Payload'].read().decode('utf-8'))
        
        if response['StatusCode'] == 200:
            print(f"✅ Success!")
            if 'body' in response_payload:
                body = json.loads(response_payload['body'])
                return body
            return response_payload
        else:
            print(f"❌ Error: Status Code {response['StatusCode']}")
            return response_payload
            
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return {"error": str(e)}


def test_basic_capabilities():
    """Test basic AutoGen capabilities"""
    print("\n" + "="*60)
    print("🧪 AUTOGEN LAMBDA AGENT - TEST SUITE")
    print("="*60)
    
    tests = [
        {
            "name": "Health Check",
            "action": "health_check",
            "parameters": None
        },
        {
            "name": "Get Capabilities",
            "action": "get_capabilities",
            "parameters": None
        },
        {
            "name": "Basic Conversation",
            "action": "demo_basic_conversation",
            "parameters": {
                "message": "What is Lambda and how does it work?"
            }
        },
        {
            "name": "Code Execution",
            "action": "demo_code_execution",
            "parameters": {
                "task": "Write a function to reverse a string"
            }
        },
        {
            "name": "Tool Usage",
            "action": "demo_tool_usage",
            "parameters": None
        },
        {
            "name": "ReAct Pattern",
            "action": "demo_react_pattern",
            "parameters": {
                "question": "What is 25% of 80?"
            }
        }
    ]
    
    results = []
    
    for test in tests:
        print(f"\n📝 Test: {test['name']}")
        print("-" * 40)
        
        start_time = time.time()
        result = invoke_lambda(test['action'], test['parameters'])
        execution_time = time.time() - start_time
        
        results.append({
            "test": test['name'],
            "action": test['action'],
            "execution_time": f"{execution_time:.2f}s",
            "success": "error" not in result,
            "result": result
        })
        
        # Print summary
        if "error" not in result:
            print(f"   Execution time: {execution_time:.2f}s")
            if isinstance(result, dict) and 'result' in result:
                print(f"   Result preview: {str(result['result'])[:200]}...")
        else:
            print(f"   Error: {result.get('error', 'Unknown error')}")
        
        # Small delay between tests
        time.sleep(1)
    
    return results


def test_via_api_gateway(api_url: str):
    """Test via API Gateway endpoint"""
    import requests
    
    print("\n📡 Testing via API Gateway")
    print(f"   URL: {api_url}")
    
    payload = {
        "action": "health_check"
    }
    
    try:
        response = requests.post(api_url, json=payload)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        return response.json()
    except Exception as e:
        print(f"   Error: {str(e)}")
        return {"error": str(e)}


def generate_report(results):
    """Generate test report"""
    print("\n" + "="*60)
    print("📊 TEST REPORT")
    print("="*60)
    
    total = len(results)
    successful = sum(1 for r in results if r['success'])
    
    print(f"\n✅ Successful: {successful}/{total}")
    print(f"❌ Failed: {total - successful}/{total}")
    
    print("\n📋 Test Summary:")
    for result in results:
        status = "✅" if result['success'] else "❌"
        print(f"   {status} {result['test']}: {result['execution_time']}")
    
    # Calculate average execution time
    exec_times = [float(r['execution_time'][:-1]) for r in results if r['success']]
    if exec_times:
        avg_time = sum(exec_times) / len(exec_times)
        print(f"\n⏱️  Average execution time: {avg_time:.2f}s")
    
    # Save detailed report
    report_file = f"test_report_{int(time.time())}.json"
    with open(report_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Detailed report saved to: {report_file}")


if __name__ == "__main__":
    # Run tests
    results = test_basic_capabilities()
    
    # Generate report
    generate_report(results)
    
    # Optional: Test via API Gateway
    # api_url = "https://your-api-id.execute-api.region.amazonaws.com/dev/agent"
    # test_via_api_gateway(api_url)
    
    print("\n🎉 Testing complete!")