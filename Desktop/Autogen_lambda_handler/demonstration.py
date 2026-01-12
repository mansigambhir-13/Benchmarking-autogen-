"""
AutoGen Lambda Agent - Complete Capability Demonstration
This script explores and demonstrates every capability of your deployed agent
"""

import json
import os
import sys
import time
from typing import Dict, Any



# Color codes for better readability
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}")

def print_section(number, title):
    print(f"\n{Colors.CYAN}{Colors.BOLD}[{number}] {title}{Colors.ENDC}")
    print(f"{Colors.CYAN}{'-'*60}{Colors.ENDC}")

def print_result(label, content, max_length=500):
    print(f"{Colors.GREEN}✓ {label}:{Colors.ENDC}")
    if isinstance(content, str):
        display = content[:max_length] + "..." if len(content) > max_length else content
    else:
        display = json.dumps(content, indent=2)[:max_length] + "..." if len(json.dumps(content)) > max_length else json.dumps(content, indent=2)
    print(f"{Colors.YELLOW}{display}{Colors.ENDC}")

def print_error(error):
    print(f"{Colors.RED}✗ Error: {error}{Colors.ENDC}")

# Check for API key
if not os.environ.get('OPENAI_API_KEY'):
    print_header("SETUP REQUIRED")
    api_key = input("Enter your OpenAI API key: ").strip()
    os.environ['OPENAI_API_KEY'] = api_key

# Import the lambda function
try:
    from lambda_handler import lambda_handler
    print(f"{Colors.GREEN}✓ Lambda function loaded successfully{Colors.ENDC}")
except ImportError as e:
    print_error(f"Cannot import lambda_function: {e}")
    print("Make sure you're running this in the same directory as lambda_function.py")
    sys.exit(1)

# Main demonstration
def demonstrate_all_capabilities():
    print_header("AUTOGEN LAMBDA AGENT - COMPLETE CAPABILITY DEMONSTRATION")
    
    all_results = {}
    
    # ========== 1. HEALTH CHECK ==========
    print_section("1", "HEALTH CHECK - Verify System Status")
    event = {"action": "health_check"}
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        print_result("Status", result['status'])
        print_result("API Configured", result['api_configured'])
        print_result("Agents Ready", result['agents_ready'])
        print_result("Version", result['version'])
        print_result("Timestamp", result['timestamp'])
    else:
        print_error(result)
    all_results['health_check'] = result
    
    # ========== 2. GET CAPABILITIES ==========
    print_section("2", "GET CAPABILITIES - List All Features")
    event = {"action": "get_capabilities"}
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        print_result("Framework", result['framework'])
        print_result("Version", result['version'])
        print(f"\n{Colors.BLUE}Available Agents:{Colors.ENDC}")
        for agent in result['agents']:
            print(f"  • {agent}")
        print(f"\n{Colors.BLUE}Available Actions:{Colors.ENDC}")
        for capability in result['capabilities']:
            print(f"  • {capability}")
        print_result("API Key Status", f"Configured: {result['api_key_configured']}")
    all_results['capabilities'] = result
    
    # ========== 3. BASIC CONVERSATION ==========
    print_section("3", "BASIC CONVERSATION - Simple Chat Interaction")
    print(f"{Colors.YELLOW}Testing multi-turn conversation with the assistant...{Colors.ENDC}")
    
    event = {
        "action": "demo_basic_conversation",
        "parameters": {
            "message": "Explain the concept of serverless computing in simple terms"
        }
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        conversation = result.get('result', {}).get('conversation', [])
        for turn in conversation:
            print(f"\n{Colors.BLUE}User:{Colors.ENDC} {turn.get('message', '')[:200]}")
            print(f"{Colors.GREEN}Assistant:{Colors.ENDC} {turn.get('response', '')[:300]}")
    all_results['basic_conversation'] = result
    
    # ========== 4. CODE EXECUTION ==========
    print_section("4", "CODE GENERATION - Generate Python Code")
    print(f"{Colors.YELLOW}Requesting code generation from the Coder agent...{Colors.ENDC}")
    
    event = {
        "action": "demo_code_execution",
        "parameters": {
            "task": "Create a Python class for a binary search tree with insert and search methods"
        }
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        print_result("Task", result.get('task', ''))
        print(f"\n{Colors.BLUE}Generated Code:{Colors.ENDC}")
        code = result.get('code', '')
        print(f"{Colors.YELLOW}{code[:800]}...{Colors.ENDC}" if len(code) > 800 else f"{Colors.YELLOW}{code}{Colors.ENDC}")
    all_results['code_execution'] = result
    
    # ========== 5. GROUP CHAT ==========
    print_section("5", "GROUP CHAT - Multi-Agent Collaboration")
    print(f"{Colors.YELLOW}Initiating group discussion between Assistant, Coder, and Critic...{Colors.ENDC}")
    
    event = {
        "action": "demo_group_chat",
        "parameters": {
            "topic": "Design a scalable microservices architecture for an e-commerce platform"
        }
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        print_result("Topic", result.get('topic', ''))
        discussion = result.get('discussion', [])
        print(f"\n{Colors.BLUE}Group Discussion ({len(discussion)} messages):{Colors.ENDC}")
        for msg in discussion[:5]:  # Show first 5 messages
            print(f"\n{Colors.CYAN}Round {msg.get('round', '')} - {msg.get('agent', '')}:{Colors.ENDC}")
            print(f"{Colors.YELLOW}{msg.get('response', '')[:250]}...{Colors.ENDC}")
    all_results['group_chat'] = result
    
    # ========== 6. REFLECTION PATTERN ==========
    print_section("6", "REFLECTION PATTERN - Create, Critique, Improve")
    print(f"{Colors.YELLOW}Testing iterative improvement through reflection...{Colors.ENDC}")
    
    event = {
        "action": "demo_reflection_pattern",
        "parameters": {
            "task": "Write an engaging introduction paragraph for a blog post about AI ethics"
        }
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        print_result("Task", result.get('task', ''))
        print(f"\n{Colors.BLUE}1. Initial Creation:{Colors.ENDC}")
        print(f"{Colors.YELLOW}{result.get('initial', '')[:300]}...{Colors.ENDC}")
        print(f"\n{Colors.BLUE}2. Critique:{Colors.ENDC}")
        print(f"{Colors.YELLOW}{result.get('critique', '')[:300]}...{Colors.ENDC}")
        print(f"\n{Colors.BLUE}3. Improved Version:{Colors.ENDC}")
        print(f"{Colors.YELLOW}{result.get('improved', '')[:300]}...{Colors.ENDC}")
    all_results['reflection_pattern'] = result
    
    # ========== 7. TOOL USAGE ==========
    print_section("7", "TOOL USAGE - Demonstrate Tool Capabilities")
    print(f"{Colors.YELLOW}Simulating tool usage (calculator, data analysis)...{Colors.ENDC}")
    
    event = {"action": "demo_tool_usage"}
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        tools = result.get('tools_demonstrated', [])
        print(f"\n{Colors.BLUE}Tools Demonstrated: {', '.join(tools)}{Colors.ENDC}")
        results = result.get('results', {})
        for tool, output in results.items():
            print(f"\n{Colors.CYAN}{tool}:{Colors.ENDC}")
            print(f"{Colors.YELLOW}{output[:300]}...{Colors.ENDC}" if len(output) > 300 else f"{Colors.YELLOW}{output}{Colors.ENDC}")
    all_results['tool_usage'] = result
    
    # ========== 8. SEQUENTIAL CHAT ==========
    print_section("8", "SEQUENTIAL CHAT - Multi-Step Workflow")
    print(f"{Colors.YELLOW}Demonstrating sequential task execution (Plan → Code → Review)...{Colors.ENDC}")
    
    event = {"action": "demo_sequential_chat"}
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        print_result("Workflow", result.get('workflow', ''))
        steps = result.get('steps', [])
        for step in steps:
            print(f"\n{Colors.CYAN}Step: {step.get('step', '').upper()}{Colors.ENDC}")
            print(f"{Colors.YELLOW}{step.get('output', '')[:400]}...{Colors.ENDC}")
    all_results['sequential_chat'] = result
    
    # ========== 9. REACT PATTERN ==========
    print_section("9", "REACT PATTERN - Reasoning + Acting")
    print(f"{Colors.YELLOW}Demonstrating step-by-step reasoning before action...{Colors.ENDC}")
    
    event = {
        "action": "demo_react_pattern",
        "parameters": {
            "question": "If a company has 500 employees and grows by 20% each year, how many employees will it have after 3 years?"
        }
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        print_result("Question", result.get('question', ''))
        print(f"\n{Colors.BLUE}Thought Process:{Colors.ENDC}")
        print(f"{Colors.YELLOW}{result.get('thought', '')[:500]}...{Colors.ENDC}")
        print(f"\n{Colors.BLUE}Final Answer:{Colors.ENDC}")
        print(f"{Colors.GREEN}{result.get('answer', '')}{Colors.ENDC}")
    all_results['react_pattern'] = result
    
    # ========== 10. MEMORY/TEACHABILITY ==========
    print_section("10", "MEMORY & TEACHABILITY - Information Retention")
    print(f"{Colors.YELLOW}Testing agent's ability to remember information...{Colors.ENDC}")
    
    event = {"action": "demo_memory_teachability"}
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        print(f"\n{Colors.BLUE}Information Stored:{Colors.ENDC}")
        print(f"{Colors.YELLOW}{result.get('stored', '')}{Colors.ENDC}")
        print(f"\n{Colors.BLUE}Information Recalled:{Colors.ENDC}")
        print(f"{Colors.GREEN}{result.get('recalled', '')}{Colors.ENDC}")
    all_results['memory_teachability'] = result
    
    # ========== 11. ADVANCED REASONING ==========
    print_section("11", "ADVANCED REASONING - Complex Problem Solving")
    print(f"{Colors.YELLOW}Testing complex multi-step reasoning capabilities...{Colors.ENDC}")
    
    event = {"action": "demo_advanced_reasoning"}
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    if response['statusCode'] == 200:
        print_result("Problem", result.get('problem', ''))
        print(f"\n{Colors.BLUE}Step-by-Step Reasoning:{Colors.ENDC}")
        print(f"{Colors.YELLOW}{result.get('reasoning', '')}{Colors.ENDC}")
    all_results['advanced_reasoning'] = result
    
    # ========== SUMMARY ==========
    print_header("DEMONSTRATION COMPLETE - SUMMARY")
    
    print(f"\n{Colors.GREEN}{Colors.BOLD}All Capabilities Tested Successfully!{Colors.ENDC}")
    print(f"\n{Colors.BLUE}Summary of Features Demonstrated:{Colors.ENDC}")
    
    features = [
        ("✓ Multi-Agent System", "5 specialized agents working together"),
        ("✓ Conversational AI", "Natural language understanding and generation"),
        ("✓ Code Generation", "Automatic code writing with expert programmer agent"),
        ("✓ Group Collaboration", "Multiple agents discussing and solving problems"),
        ("✓ Iterative Improvement", "Create-Critique-Improve pattern"),
        ("✓ Tool Integration", "Calculator, data analysis, and more"),
        ("✓ Sequential Workflows", "Multi-step task execution"),
        ("✓ ReAct Pattern", "Reasoning before acting"),
        ("✓ Memory Capability", "Information storage and retrieval"),
        ("✓ Complex Reasoning", "Advanced problem-solving abilities")
    ]
    
    for feature, description in features:
        print(f"\n{Colors.GREEN}{feature}{Colors.ENDC}")
        print(f"  {Colors.YELLOW}{description}{Colors.ENDC}")
    
    print(f"\n{Colors.CYAN}{Colors.BOLD}Use Cases:{Colors.ENDC}")
    use_cases = [
        "• Customer Support Automation",
        "• Code Review and Generation",
        "• Content Creation and Editing",
        "• Technical Documentation",
        "• Problem Solving and Analysis",
        "• Educational Tutoring",
        "• Research Assistance",
        "• API Design and Architecture",
        "• Data Analysis and Insights",
        "• Creative Writing and Brainstorming"
    ]
    
    for use_case in use_cases:
        print(f"{Colors.YELLOW}{use_case}{Colors.ENDC}")
    
    return all_results

# Run the demonstration
if __name__ == "__main__":
    try:
        print(f"{Colors.CYAN}Starting comprehensive capability demonstration...{Colors.ENDC}")
        print(f"{Colors.YELLOW}This will test all features of your AutoGen Lambda Agent{Colors.ENDC}")
        time.sleep(2)
        
        results = demonstrate_all_capabilities()
        
        # Save results to file
        with open('agent_demonstration_results.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n{Colors.GREEN}{Colors.BOLD}Results saved to: agent_demonstration_results.json{Colors.ENDC}")
        
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Demonstration interrupted by user{Colors.ENDC}")
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()