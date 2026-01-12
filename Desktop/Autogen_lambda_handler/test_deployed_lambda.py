"""
AWS Lambda AutoGen Agent - Complete Capability Tester
Test all capabilities of your deployed Lambda function
"""

import boto3
import json
import time
from datetime import datetime
from typing import Dict, Any, List

class LambdaAgentTester:
    def __init__(self, function_name: str, region: str = 'us-east-1'):
        """Initialize the Lambda tester"""
        self.function_name = function_name
        self.region = region
        self.lambda_client = boto3.client('lambda', region_name=region)
        self.test_results = []
        
    def invoke_lambda(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Invoke Lambda function and return parsed response"""
        try:
            response = self.lambda_client.invoke(
                FunctionName=self.function_name,
                InvocationType='RequestResponse',
                Payload=json.dumps(payload)
            )
            
            # Parse response
            response_payload = json.loads(response['Payload'].read().decode('utf-8'))
            
            if 'statusCode' in response_payload:
                body = json.loads(response_payload.get('body', '{}'))
                return {
                    'success': response_payload['statusCode'] == 200,
                    'status_code': response_payload['statusCode'],
                    'data': body,
                    'latency': response.get('ResponseMetadata', {}).get('HTTPHeaders', {}).get('x-amzn-request-id', 'N/A')
                }
            else:
                return {
                    'success': True,
                    'data': response_payload
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def test_health_check(self):
        """Test 1: Health Check"""
        print("\n" + "="*60)
        print("TEST 1: HEALTH CHECK")
        print("="*60)
        
        start_time = time.time()
        result = self.invoke_lambda({"action": "health_check"})
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            print(f"✅ Status: {data.get('status', 'N/A')}")
            print(f"✅ API Configured: {data.get('api_configured', False)}")
            print(f"✅ Agents Ready: {data.get('agents_ready', False)}")
            print(f"✅ Version: {data.get('version', 'N/A')}")
            print(f"⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Health Check',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_capabilities(self):
        """Test 2: Get Capabilities"""
        print("\n" + "="*60)
        print("TEST 2: GET CAPABILITIES")
        print("="*60)
        
        start_time = time.time()
        result = self.invoke_lambda({"action": "get_capabilities"})
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            print(f"✅ Framework: {data.get('framework', 'N/A')}")
            print(f"✅ Version: {data.get('version', 'N/A')}")
            
            agents = data.get('agents', [])
            print(f"\n📋 Available Agents ({len(agents)}):")
            for agent in agents:
                print(f"   • {agent}")
            
            capabilities = data.get('capabilities', [])
            print(f"\n📋 Available Actions ({len(capabilities)}):")
            for cap in capabilities:
                print(f"   • {cap}")
            
            print(f"\n⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Get Capabilities',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_basic_conversation(self):
        """Test 3: Basic Conversation"""
        print("\n" + "="*60)
        print("TEST 3: BASIC CONVERSATION")
        print("="*60)
        
        test_message = "What are the main advantages of serverless computing?"
        print(f"📝 Input: {test_message}")
        
        start_time = time.time()
        result = self.invoke_lambda({
            "action": "demo_basic_conversation",
            "parameters": {"message": test_message}
        })
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            conversation = data.get('result', {}).get('conversation', [])
            final_response = data.get('result', {}).get('final_response', '')
            
            print(f"\n💬 Response: {final_response[:500]}...")
            print(f"⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Basic Conversation',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_code_generation(self):
        """Test 4: Code Generation"""
        print("\n" + "="*60)
        print("TEST 4: CODE GENERATION")
        print("="*60)
        
        task = "Create a Python function to validate email addresses"
        print(f"📝 Task: {task}")
        
        start_time = time.time()
        result = self.invoke_lambda({
            "action": "demo_code_execution",
            "parameters": {"task": task}
        })
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            code = data.get('code', '')
            
            print(f"\n💻 Generated Code:")
            print("-"*40)
            print(code[:800] + "..." if len(code) > 800 else code)
            print("-"*40)
            print(f"⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Code Generation',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_group_chat(self):
        """Test 5: Group Chat"""
        print("\n" + "="*60)
        print("TEST 5: GROUP CHAT (Multi-Agent)")
        print("="*60)
        
        topic = "Design a REST API for a task management system"
        print(f"📝 Topic: {topic}")
        
        start_time = time.time()
        result = self.invoke_lambda({
            "action": "demo_group_chat",
            "parameters": {"topic": topic}
        })
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            discussion = data.get('discussion', [])
            
            print(f"\n👥 Group Discussion ({len(discussion)} messages):")
            for i, msg in enumerate(discussion[:3]):
                print(f"\n[Round {msg.get('round', '')}] {msg.get('agent', '')}:")
                response = msg.get('response', '')
                print(f"{response[:200]}..." if len(response) > 200 else response)
            
            if len(discussion) > 3:
                print(f"\n... and {len(discussion) - 3} more messages")
            
            print(f"\n⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Group Chat',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_reflection_pattern(self):
        """Test 6: Reflection Pattern"""
        print("\n" + "="*60)
        print("TEST 6: REFLECTION PATTERN")
        print("="*60)
        
        task = "Write a compelling tagline for an AI-powered fitness app"
        print(f"📝 Task: {task}")
        
        start_time = time.time()
        result = self.invoke_lambda({
            "action": "demo_reflection_pattern",
            "parameters": {"task": task}
        })
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            
            print(f"\n1️⃣ Initial Version:")
            print(f"{data.get('initial', 'N/A')[:300]}")
            
            print(f"\n2️⃣ Critique:")
            print(f"{data.get('critique', 'N/A')[:300]}")
            
            print(f"\n3️⃣ Improved Version:")
            print(f"{data.get('improved', 'N/A')[:300]}")
            
            print(f"\n⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Reflection Pattern',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_tool_usage(self):
        """Test 7: Tool Usage"""
        print("\n" + "="*60)
        print("TEST 7: TOOL USAGE")
        print("="*60)
        
        start_time = time.time()
        result = self.invoke_lambda({"action": "demo_tool_usage"})
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            tools = data.get('tools_demonstrated', [])
            results = data.get('results', {})
            
            print(f"🛠️ Tools Demonstrated: {', '.join(tools)}")
            
            for tool, output in results.items():
                print(f"\n{tool.upper()}:")
                print(output[:300] + "..." if len(output) > 300 else output)
            
            print(f"\n⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Tool Usage',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_sequential_chat(self):
        """Test 8: Sequential Chat"""
        print("\n" + "="*60)
        print("TEST 8: SEQUENTIAL WORKFLOW")
        print("="*60)
        
        start_time = time.time()
        result = self.invoke_lambda({"action": "demo_sequential_chat"})
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            workflow = data.get('workflow', '')
            steps = data.get('steps', [])
            
            print(f"📊 Workflow: {workflow}")
            
            for step in steps:
                print(f"\n{step.get('step', '').upper()}:")
                output = step.get('output', '')
                print(output[:300] + "..." if len(output) > 300 else output)
            
            print(f"\n⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Sequential Chat',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_react_pattern(self):
        """Test 9: ReAct Pattern"""
        print("\n" + "="*60)
        print("TEST 9: REACT PATTERN (Reasoning + Acting)")
        print("="*60)
        
        question = "If a car depreciates 15% per year, what's a $30,000 car worth after 5 years?"
        print(f"📝 Question: {question}")
        
        start_time = time.time()
        result = self.invoke_lambda({
            "action": "demo_react_pattern",
            "parameters": {"question": question}
        })
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            
            print(f"\n🧠 Thought Process:")
            thought = data.get('thought', '')
            print(thought[:400] + "..." if len(thought) > 400 else thought)
            
            print(f"\n💡 Answer:")
            print(data.get('answer', 'N/A'))
            
            print(f"\n⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'ReAct Pattern',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_memory(self):
        """Test 10: Memory & Teachability"""
        print("\n" + "="*60)
        print("TEST 10: MEMORY & TEACHABILITY")
        print("="*60)
        
        start_time = time.time()
        result = self.invoke_lambda({"action": "demo_memory_teachability"})
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            
            print(f"💾 Information Stored:")
            print(data.get('stored', 'N/A'))
            
            print(f"\n🔍 Information Recalled:")
            print(data.get('recalled', 'N/A'))
            
            print(f"\n⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Memory & Teachability',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def test_advanced_reasoning(self):
        """Test 11: Advanced Reasoning"""
        print("\n" + "="*60)
        print("TEST 11: ADVANCED REASONING")
        print("="*60)
        
        start_time = time.time()
        result = self.invoke_lambda({"action": "demo_advanced_reasoning"})
        latency = time.time() - start_time
        
        if result['success']:
            data = result['data']
            
            print(f"🎯 Problem:")
            print(data.get('problem', 'N/A'))
            
            print(f"\n📐 Step-by-Step Reasoning:")
            reasoning = data.get('reasoning', '')
            print(reasoning[:600] + "..." if len(reasoning) > 600 else reasoning)
            
            print(f"\n⏱️  Response Time: {latency:.2f} seconds")
        else:
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
        self.test_results.append({
            'test': 'Advanced Reasoning',
            'success': result['success'],
            'latency': latency
        })
        
        return result
    
    def run_all_tests(self):
        """Run all capability tests"""
        print("\n" + "="*80)
        print(" AWS LAMBDA AUTOGEN AGENT - COMPLETE CAPABILITY TEST SUITE")
        print("="*80)
        print(f"\n📍 Function: {self.function_name}")
        print(f"📍 Region: {self.region}")
        print(f"📍 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        # Run all tests
        tests = [
            self.test_health_check,
            self.test_capabilities,
            self.test_basic_conversation,
            self.test_code_generation,
            self.test_group_chat,
            self.test_reflection_pattern,
            self.test_tool_usage,
            self.test_sequential_chat,
            self.test_react_pattern,
            self.test_memory,
            self.test_advanced_reasoning
        ]
        
        for test_func in tests:
            try:
                test_func()
                time.sleep(1)  # Small delay between tests
            except Exception as e:
                print(f"\n❌ Test failed with error: {e}")
                self.test_results.append({
                    'test': test_func.__name__,
                    'success': False,
                    'error': str(e)
                })
        
        # Print summary
        self.print_summary()
        
        # Save results
        self.save_results()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*80)
        print(" TEST SUMMARY")
        print("="*80)
        
        total_tests = len(self.test_results)
        successful = sum(1 for r in self.test_results if r.get('success', False))
        
        print(f"\n📊 Results: {successful}/{total_tests} tests passed")
        
        print("\n📋 Test Details:")
        for result in self.test_results:
            status = "✅" if result.get('success', False) else "❌"
            latency = result.get('latency', 0)
            print(f"   {status} {result['test']}: {latency:.2f}s")
        
        # Calculate statistics
        latencies = [r.get('latency', 0) for r in self.test_results if r.get('success', False)]
        if latencies:
            avg_latency = sum(latencies) / len(latencies)
            max_latency = max(latencies)
            min_latency = min(latencies)
            
            print(f"\n⏱️  Performance Statistics:")
            print(f"   • Average Response Time: {avg_latency:.2f}s")
            print(f"   • Fastest Response: {min_latency:.2f}s")
            print(f"   • Slowest Response: {max_latency:.2f}s")
        
        if successful == total_tests:
            print(f"\n🎉 SUCCESS: All capabilities working perfectly!")
        elif successful > 0:
            print(f"\n⚠️  PARTIAL SUCCESS: {successful}/{total_tests} capabilities working")
        else:
            print(f"\n❌ FAILURE: No capabilities working - check configuration")
    
    def save_results(self):
        """Save test results to file"""
        filename = f"lambda_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        report = {
            'function_name': self.function_name,
            'region': self.region,
            'timestamp': datetime.now().isoformat(),
            'test_results': self.test_results,
            'summary': {
                'total_tests': len(self.test_results),
                'successful': sum(1 for r in self.test_results if r.get('success', False)),
                'failed': sum(1 for r in self.test_results if not r.get('success', False))
            }
        }
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n💾 Results saved to: {filename}")


def main():
    """Main execution"""
    print("\n" + "="*80)
    print(" AWS LAMBDA AUTOGEN AGENT TESTER")
    print("="*80)
    
    # Get Lambda function details
    function_name = input("\nEnter Lambda function name (e.g., autogen_final_agent): ").strip()
    if not function_name:
        function_name = "autogen_final_agent"
    
    region = input("Enter AWS region (default: us-east-1): ").strip()
    if not region:
        region = "us-east-1"
    
    print(f"\n🚀 Starting tests for: {function_name} in {region}")
    
    # Create tester and run tests
    tester = LambdaAgentTester(function_name, region)
    
    print("\nSelect test mode:")
    print("1. Run ALL tests (comprehensive)")
    print("2. Run individual tests (selective)")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "1":
        tester.run_all_tests()
    else:
        while True:
            print("\nSelect a test:")
            print("1. Health Check")
            print("2. Get Capabilities")
            print("3. Basic Conversation")
            print("4. Code Generation")
            print("5. Group Chat")
            print("6. Reflection Pattern")
            print("7. Tool Usage")
            print("8. Sequential Chat")
            print("9. ReAct Pattern")
            print("10. Memory & Teachability")
            print("11. Advanced Reasoning")
            print("0. Exit")
            
            test_choice = input("\nEnter choice: ").strip()
            
            if test_choice == "0":
                break
            
            test_map = {
                "1": tester.test_health_check,
                "2": tester.test_capabilities,
                "3": tester.test_basic_conversation,
                "4": tester.test_code_generation,
                "5": tester.test_group_chat,
                "6": tester.test_reflection_pattern,
                "7": tester.test_tool_usage,
                "8": tester.test_sequential_chat,
                "9": tester.test_react_pattern,
                "10": tester.test_memory,
                "11": tester.test_advanced_reasoning
            }
            
            if test_choice in test_map:
                test_map[test_choice]()
            else:
                print("Invalid choice")


if __name__ == "__main__":
    main()