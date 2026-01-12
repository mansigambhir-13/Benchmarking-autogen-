"""
AutoGen Agent - Interactive Capability Explorer
Explore each capability with live examples
"""

import json
import os
import sys
from lambda_function import lambda_handler

# Check API key
if not os.environ.get('OPENAI_API_KEY'):
    api_key = input("Enter your OpenAI API key: ").strip()
    os.environ['OPENAI_API_KEY'] = api_key

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_menu():
    print("\n" + "="*60)
    print("AUTOGEN AGENT - CAPABILITY EXPLORER")
    print("="*60)
    print("\nSelect a capability to explore:\n")
    print("1. 🔍 Health Check - System Status")
    print("2. 📋 List Capabilities - See All Features")
    print("3. 💬 Basic Conversation - Chat with Assistant")
    print("4. 💻 Code Generation - Generate Python Code")
    print("5. 👥 Group Chat - Multi-Agent Discussion")
    print("6. 🔄 Reflection Pattern - Iterative Improvement")
    print("7. 🛠️ Tool Usage - Calculator & Analysis")
    print("8. 📊 Sequential Workflow - Plan→Code→Review")
    print("9. 🧠 ReAct Pattern - Think Then Act")
    print("10. 💾 Memory Demo - Store & Recall")
    print("11. 🎯 Advanced Reasoning - Complex Problems")
    print("12. 🎭 Custom Input - Try Your Own")
    print("0. ❌ Exit")
    print("\n" + "="*60)

def demo_health_check():
    print("\n🔍 HEALTH CHECK")
    print("-"*40)
    response = lambda_handler({"action": "health_check"}, None)
    result = json.loads(response['body'])
    print(json.dumps(result, indent=2))

def demo_capabilities():
    print("\n📋 CAPABILITIES LIST")
    print("-"*40)
    response = lambda_handler({"action": "get_capabilities"}, None)
    result = json.loads(response['body'])
    
    print(f"Framework: {result['framework']}")
    print(f"\nAgents ({len(result['agents'])}):")
    for agent in result['agents']:
        print(f"  • {agent}")
    print(f"\nActions ({len(result['capabilities'])}):")
    for cap in result['capabilities']:
        print(f"  • {cap}")

def demo_conversation():
    print("\n💬 BASIC CONVERSATION")
    print("-"*40)
    message = input("Enter your message (or press Enter for default): ").strip()
    if not message:
        message = "What are the key benefits of serverless computing?"
    
    event = {
        "action": "demo_basic_conversation",
        "parameters": {"message": message}
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    print(f"\nYou: {message}")
    final_response = result.get('result', {}).get('final_response', '')
    print(f"\nAssistant: {final_response}")

def demo_code_generation():
    print("\n💻 CODE GENERATION")
    print("-"*40)
    task = input("What code do you want to generate? (or press Enter for default): ").strip()
    if not task:
        task = "Create a Python function to check if a number is prime"
    
    event = {
        "action": "demo_code_execution",
        "parameters": {"task": task}
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    print(f"\nTask: {task}")
    print(f"\nGenerated Code:\n{result.get('code', '')}")

def demo_group_chat():
    print("\n👥 GROUP CHAT")
    print("-"*40)
    topic = input("Enter discussion topic (or press Enter for default): ").strip()
    if not topic:
        topic = "Design a REST API for a blog platform"
    
    event = {
        "action": "demo_group_chat",
        "parameters": {"topic": topic}
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    print(f"\nTopic: {topic}")
    print("\nGroup Discussion:")
    for msg in result.get('discussion', [])[:3]:
        print(f"\n[Round {msg['round']}] {msg['agent']}:")
        print(f"{msg['response'][:200]}...")

def demo_reflection():
    print("\n🔄 REFLECTION PATTERN")
    print("-"*40)
    task = input("What should we create and improve? (or press Enter for default): ").strip()
    if not task:
        task = "Write a tweet about the importance of AI safety"
    
    event = {
        "action": "demo_reflection_pattern",
        "parameters": {"task": task}
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    print(f"\nTask: {task}")
    print(f"\n1. Initial:\n{result.get('initial', '')}")
    print(f"\n2. Critique:\n{result.get('critique', '')[:200]}...")
    print(f"\n3. Improved:\n{result.get('improved', '')}")

def demo_tools():
    print("\n🛠️ TOOL USAGE")
    print("-"*40)
    response = lambda_handler({"action": "demo_tool_usage"}, None)
    result = json.loads(response['body'])
    
    for tool, output in result.get('results', {}).items():
        print(f"\n{tool.upper()}:")
        print(output)

def demo_sequential():
    print("\n📊 SEQUENTIAL WORKFLOW")
    print("-"*40)
    response = lambda_handler({"action": "demo_sequential_chat"}, None)
    result = json.loads(response['body'])
    
    print(f"Workflow: {result.get('workflow', '')}")
    for step in result.get('steps', []):
        print(f"\n{step['step'].upper()}:")
        print(f"{step['output'][:300]}...")

def demo_react():
    print("\n🧠 REACT PATTERN")
    print("-"*40)
    question = input("Enter a question to reason about (or press Enter for default): ").strip()
    if not question:
        question = "If I save $500 per month with 7% annual return, how much will I have in 10 years?"
    
    event = {
        "action": "demo_react_pattern",
        "parameters": {"question": question}
    }
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    
    print(f"\nQuestion: {question}")
    print(f"\nThinking: {result.get('thought', '')[:300]}...")
    print(f"\nAnswer: {result.get('answer', '')}")

def demo_memory():
    print("\n💾 MEMORY DEMONSTRATION")
    print("-"*40)
    response = lambda_handler({"action": "demo_memory_teachability"}, None)
    result = json.loads(response['body'])
    
    print(f"Storing: {result.get('stored', '')}")
    print(f"\nRecalling: {result.get('recalled', '')}")

def demo_reasoning():
    print("\n🎯 ADVANCED REASONING")
    print("-"*40)
    response = lambda_handler({"action": "demo_advanced_reasoning"}, None)
    result = json.loads(response['body'])
    
    print(f"Problem: {result.get('problem', '')}")
    print(f"\nReasoning:\n{result.get('reasoning', '')}")

def custom_input():
    print("\n🎭 CUSTOM INPUT")
    print("-"*40)
    print("Available actions:")
    actions = [
        "demo_basic_conversation",
        "demo_code_execution",
        "demo_group_chat",
        "demo_reflection_pattern",
        "demo_tool_usage",
        "demo_sequential_chat",
        "demo_react_pattern",
        "demo_memory_teachability",
        "demo_advanced_reasoning"
    ]
    for i, action in enumerate(actions, 1):
        print(f"{i}. {action}")
    
    action_num = input("\nSelect action number: ").strip()
    try:
        action = actions[int(action_num) - 1]
    except:
        print("Invalid selection")
        return
    
    params = {}
    if action in ["demo_basic_conversation", "demo_code_execution", "demo_group_chat", 
                  "demo_reflection_pattern", "demo_react_pattern"]:
        param_name = "message" if "conversation" in action else \
                     "task" if "code" in action or "reflection" in action else \
                     "topic" if "group" in action else "question"
        param_value = input(f"Enter {param_name}: ").strip()
        if param_value:
            params = {param_name: param_value}
    
    event = {"action": action}
    if params:
        event["parameters"] = params
    
    response = lambda_handler(event, None)
    result = json.loads(response['body'])
    print("\nResult:")
    print(json.dumps(result, indent=2)[:2000])

def main():
    while True:
        print_menu()
        choice = input("\nEnter your choice (0-12): ").strip()
        
        try:
            if choice == '0':
                print("\nExiting... Goodbye!")
                break
            elif choice == '1':
                demo_health_check()
            elif choice == '2':
                demo_capabilities()
            elif choice == '3':
                demo_conversation()
            elif choice == '4':
                demo_code_generation()
            elif choice == '5':
                demo_group_chat()
            elif choice == '6':
                demo_reflection()
            elif choice == '7':
                demo_tools()
            elif choice == '8':
                demo_sequential()
            elif choice == '9':
                demo_react()
            elif choice == '10':
                demo_memory()
            elif choice == '11':
                demo_reasoning()
            elif choice == '12':
                custom_input()
            else:
                print("Invalid choice. Please try again.")
        except Exception as e:
            print(f"\nError: {e}")
        
        input("\n[Press Enter to continue...]")

if __name__ == "__main__":
    print("Welcome to the AutoGen Agent Interactive Explorer!")
    print("This tool lets you test each capability of your Lambda agent.")
    main()