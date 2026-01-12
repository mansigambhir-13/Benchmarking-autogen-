"""
AutoGen Master Agent - Lambda Compatible Version
"""

import os
import json
import tempfile
from typing import List, Dict, Any, Optional, Annotated, Literal
from datetime import datetime
import time
import sys

# Load environment variables from .env file (for local development)
try:
    from dotenv import load_dotenv
    load_dotenv()  # Load .env file if it exists
except ImportError:
    pass  # In Lambda, environment variables are already set

# Handle imports with fallbacks for Lambda environment
try:
    from autogen import (
        ConversableAgent,
        AssistantAgent, 
        UserProxyAgent,
        GroupChat,
        GroupChatManager,
        register_function
    )
    from autogen.coding import LocalCommandLineCodeExecutor
except ImportError as e:
    print(f"Warning: AutoGen import failed: {e}")
    print("Install with: pip install pyautogen[mathchat]==0.2.25")
    # For local development, you can add a fallback or raise
    if 'AWS_LAMBDA_FUNCTION_NAME' not in os.environ:
        raise


class AutoGenMasterAgentLambda:
    """
    Lambda-compatible Master Agent with AutoGen capabilities
    """
    
    def __init__(self, config_list: List[Dict] = None, work_dir: str = "/tmp/autogen_workspace", 
                 max_execution_time: int = 120):
        """Initialize the master agent with Lambda-compatible settings"""
        
        self.config_list = config_list or self._get_default_config()
        self.work_dir = work_dir
        self.max_execution_time = max_execution_time
        self.start_time = time.time()
        
        # Create work directory
        os.makedirs(self.work_dir, exist_ok=True)
        os.makedirs(f"{self.work_dir}/code", exist_ok=True)
        os.makedirs(f"{self.work_dir}/memory", exist_ok=True)
        
        # Initialize agents
        self._initialize_agents()
        
        # Register tools
        self._register_tools()
        
        # Setup conversation patterns
        self._setup_conversation_patterns()
        
        print("✅ Lambda-compatible AutoGen Agent initialized!")
    
    def _get_default_config(self) -> List[Dict]:
        """Get default LLM configuration for Lambda"""
        api_key = os.environ.get("OPENAI_API_KEY")
        
        # Check if API key is set and valid
        if not api_key or api_key == "your_openai_api_key_here":
            error_msg = """
            ⚠️  OpenAI API key not configured!
            
            Please do one of the following:
            
            Option 1: Create/edit .env file:
                1. Create a .env file in your project directory
                2. Add: OPENAI_API_KEY=your_actual_api_key_here
                3. Run the script again
            
            Option 2: Set environment variable (Windows PowerShell):
                $env:OPENAI_API_KEY = "your_actual_api_key_here"
            
            Option 3: Set environment variable (Windows CMD):
                set OPENAI_API_KEY=your_actual_api_key_here
            
            Get your API key from: https://platform.openai.com/api-keys
            """
            print(error_msg)
            raise ValueError("OpenAI API key not configured")
        
        return [
            {
                "model": os.environ.get("OPENAI_MODEL", "gpt-4"),
                "api_key": api_key,
                "temperature": 0.7,
                "timeout": 60,  # API timeout
                "max_retries": 2
                # Removed request_timeout as it's deprecated
            }
        ]
    
    def _check_timeout(self):
        """Check if execution is approaching timeout"""
        elapsed = time.time() - self.start_time
        if elapsed > self.max_execution_time - 10:  # 10 second buffer
            raise TimeoutError(f"Execution time limit approaching ({elapsed}s)")
    
    def _initialize_agents(self):
        """Initialize Lambda-compatible agents"""
        
        # Primary Assistant Agent
        self.primary_assistant = AssistantAgent(
            name="PrimaryAssistant",
            system_message="""You are a Lambda-deployed AI assistant.
            You can: engage in conversations, write and analyze code, use tools,
            work with other agents, and perform complex reasoning.
            Keep responses concise due to Lambda constraints.""",
            llm_config={
                "config_list": self.config_list,
                "cache_seed": 42,
                "temperature": 0.7,
                "timeout": 30,
            },
            max_consecutive_auto_reply=5,  # Reduced for Lambda
        )
        
        # User Proxy (no human input in Lambda)
        self.user_proxy = UserProxyAgent(
            name="UserProxy",
            human_input_mode="NEVER",  # No human input in Lambda
            max_consecutive_auto_reply=3,
            is_termination_msg=lambda x: "TERMINATE" in x.get("content", ""),
            code_execution_config={
                "executor": LocalCommandLineCodeExecutor(
                    work_dir=f"{self.work_dir}/code",
                    timeout=10,  # Short timeout for code execution
                ),
                "last_n_messages": 2,
            }
        )
        
        # Code Writer Agent
        self.code_writer = AssistantAgent(
            name="CodeWriter",
            system_message="Write clean, efficient Python code. Keep it simple and Lambda-compatible.",
            llm_config={"config_list": self.config_list}
        )
        
        # Code Executor Agent
        self.code_executor = UserProxyAgent(
            name="CodeExecutor",
            human_input_mode="NEVER",
            code_execution_config={
                "executor": LocalCommandLineCodeExecutor(
                    work_dir=f"{self.work_dir}/executed_code",
                    timeout=10
                )
            }
        )
        
        # Critic Agent
        self.critic = AssistantAgent(
            name="Critic",
            system_message="Provide brief, constructive feedback on outputs.",
            llm_config={"config_list": self.config_list}
        )
        
        # Planner Agent
        self.planner = AssistantAgent(
            name="Planner",
            system_message="Create concise plans for tasks. Break complex tasks into simple steps.",
            llm_config={"config_list": self.config_list}
        )
        
        # Researcher Agent
        self.researcher = AssistantAgent(
            name="Researcher",
            system_message="Gather and synthesize information efficiently.",
            llm_config={"config_list": self.config_list}
        )
    
    def _register_tools(self):
        """Register Lambda-safe tools"""
        
        # Calculator Tool
        def calculator(
            a: Annotated[float, "First number"],
            b: Annotated[float, "Second number"],
            operation: Annotated[Literal["+", "-", "*", "/"], "Operation"]
        ) -> float:
            """Simple calculator"""
            ops = {"+": lambda x,y: x+y, "-": lambda x,y: x-y, 
                   "*": lambda x,y: x*y, "/": lambda x,y: x/y if y!=0 else 0}
            return ops[operation](a, b)
        
        register_function(
            calculator,
            caller=self.primary_assistant,
            executor=self.user_proxy,
            name="calculator",
            description="Perform calculations"
        )
        
        # File Operations (Lambda /tmp only)
        def file_operations(
            action: Annotated[Literal["read", "write", "list"], "Action"],
            filepath: Annotated[str, "Relative path in /tmp"],
            content: Annotated[Optional[str], "Content for write"] = None
        ) -> str:
            """File operations in /tmp"""
            self._check_timeout()
            
            # Ensure path is within /tmp
            if not filepath.startswith("/tmp/"):
                filepath = os.path.join("/tmp", filepath)
            
            if action == "read":
                if os.path.exists(filepath):
                    with open(filepath, 'r') as f:
                        return f.read()[:1000]  # Limit size
                return "File not found"
            
            elif action == "write":
                # Check /tmp space
                if len(content or "") > 10000:  # 10KB limit per file
                    return "Content too large for Lambda"
                with open(filepath, 'w') as f:
                    f.write(content or "")
                return f"File written: {filepath}"
            
            elif action == "list":
                if os.path.exists("/tmp"):
                    files = os.listdir("/tmp")[:20]  # Limit listing
                    return f"Files in /tmp: {files}"
                return "No files found"
        
        register_function(
            file_operations,
            caller=self.primary_assistant,
            executor=self.user_proxy,
            name="file_operations",
            description="File operations in Lambda /tmp"
        )
        
        # Data Analysis Tool
        def analyze_data(
            data: Annotated[List[float], "Numbers to analyze"],
            operation: Annotated[Literal["mean", "sum", "min", "max"], "Analysis type"]
        ) -> float:
            """Basic data analysis"""
            ops = {
                "mean": lambda d: sum(d)/len(d) if d else 0,
                "sum": sum,
                "min": min,
                "max": max
            }
            return ops[operation](data) if data else 0
        
        register_function(
            analyze_data,
            caller=self.primary_assistant,
            executor=self.user_proxy,
            name="analyze_data",
            description="Analyze numerical data"
        )
    
    def _setup_conversation_patterns(self):
        """Setup Lambda-compatible conversation patterns"""
        
        # Simplified group chat
        self.group_chat = GroupChat(
            agents=[
                self.primary_assistant,
                self.code_writer,
                self.critic
            ],
            messages=[],
            max_round=5,  # Reduced for Lambda
            speaker_selection_method="auto"
        )
        
        self.group_chat_manager = GroupChatManager(
            groupchat=self.group_chat,
            llm_config={"config_list": self.config_list}
        )
    
    # === LAMBDA-SAFE DEMONSTRATIONS ===
    
    def demo_basic_conversation(self, message: str = None):
        """Basic conversation demo"""
        self._check_timeout()
        
        message = message or "Briefly explain what you can do in a Lambda environment."
        
        result = self.user_proxy.initiate_chat(
            self.primary_assistant,
            message=message,
            max_turns=2,
            silent=True
        )
        
        return self._extract_conversation(result)
    
    def demo_code_execution_lambda(self, task: str = None):
        """Lambda-safe code execution"""
        self._check_timeout()
        
        task = task or "Write a simple Python function to calculate factorial of 5"
        
        result = self.code_executor.initiate_chat(
            self.code_writer,
            message=task,
            max_turns=2,
            silent=True
        )
        
        return self._extract_conversation(result)
    
    def demo_tool_usage(self):
        """Demonstrate tool usage"""
        self._check_timeout()
        
        messages = [
            "Calculate (10 * 5) + (20 / 4)",
            "Save the result to /tmp/calc_result.txt",
            "Analyze the data [1, 2, 3, 4, 5] - find mean"
        ]
        
        results = []
        for msg in messages:
            self._check_timeout()
            result = self.user_proxy.initiate_chat(
                self.primary_assistant,
                message=msg,
                max_turns=1,
                silent=True
            )
            results.append(self._extract_conversation(result))
        
        return {"tool_demonstrations": results}
    
    def demo_group_chat(self, topic: str = None):
        """Group chat demo"""
        self._check_timeout()
        
        topic = topic or "Design a simple REST API endpoint"
        
        result = self.user_proxy.initiate_chat(
            self.group_chat_manager,
            message=f"Quick collaboration on: {topic}",
            max_turns=3,
            silent=True
        )
        
        return self._extract_conversation(result)
    
    def demo_reflection_pattern(self, task: str = None):
        """Reflection pattern demo"""
        self._check_timeout()
        
        task = task or "Write a short Python tip"
        
        # Simplified reflection
        result = self.user_proxy.initiate_chat(
            self.primary_assistant,
            message=task,
            max_turns=1,
            silent=True
        )
        
        # Get critique
        critique_result = self.user_proxy.initiate_chat(
            self.critic,
            message=f"Review this: {result.summary if hasattr(result, 'summary') else 'No output'}",
            max_turns=1,
            silent=True
        )
        
        return {
            "initial": self._extract_conversation(result),
            "critique": self._extract_conversation(critique_result)
        }
    
    def demo_react_pattern(self, question: str = None):
        """ReAct pattern demo"""
        self._check_timeout()
        
        question = question or "What is 15% of 200?"
        
        react_prompt = f"""
        Think step-by-step:
        Question: {question}
        Thought: What do I need to do?
        Action: What action to take
        Result: What is the answer?
        """
        
        result = self.user_proxy.initiate_chat(
            self.primary_assistant,
            message=react_prompt,
            max_turns=2,
            silent=True
        )
        
        return self._extract_conversation(result)
    
    def demo_sequential_chat(self):
        """Sequential chat demo"""
        self._check_timeout()
        
        results = []
        
        # Plan
        plan_result = self.user_proxy.initiate_chat(
            self.planner,
            message="Plan a simple data processing pipeline",
            max_turns=1,
            silent=True
        )
        results.append({"step": "planning", "output": self._extract_conversation(plan_result)})
        
        self._check_timeout()
        
        # Implement
        code_result = self.user_proxy.initiate_chat(
            self.code_writer,
            message="Implement the first step: data loading function",
            max_turns=1,
            silent=True
        )
        results.append({"step": "implementation", "output": self._extract_conversation(code_result)})
        
        return {"sequential_steps": results}
    
    def demo_memory_teachability_lambda(self):
        """Simplified memory demo for Lambda"""
        self._check_timeout()
        
        # Store some information
        info = "Lambda function timeout is 15 minutes max"
        
        store_result = self.user_proxy.initiate_chat(
            self.primary_assistant,
            message=f"Remember this: {info}",
            max_turns=1,
            silent=True
        )
        
        # Try to recall
        recall_result = self.user_proxy.initiate_chat(
            self.primary_assistant,
            message="What do you know about Lambda timeouts?",
            max_turns=1,
            silent=True
        )
        
        return {
            "stored": self._extract_conversation(store_result),
            "recalled": self._extract_conversation(recall_result)
        }
    
    def demo_advanced_reasoning(self):
        """Advanced reasoning demo"""
        self._check_timeout()
        
        task = """
        Calculate: What is 20% of 150?
        Then add 15 to the result.
        Show your work step by step.
        """
        
        result = self.user_proxy.initiate_chat(
            self.primary_assistant,
            message=task,
            max_turns=2,
            silent=True
        )
        
        return self._extract_conversation(result)
    
    def get_capabilities(self):
        """Return list of available capabilities"""
        return {
            "capabilities": [
                "Basic conversations",
                "Code writing and execution (Python)",
                "Tool usage (calculator, file ops, data analysis)",
                "Group chat collaboration",
                "Reflection and critique patterns",
                "ReAct reasoning",
                "Sequential workflows",
                "Advanced multi-step reasoning"
            ],
            "limitations": [
                "15-minute maximum execution time",
                "No Docker support",
                "No human-in-the-loop",
                "Limited to /tmp filesystem",
                "512MB /tmp storage limit",
                "No external API calls (except OpenAI)"
            ],
            "configuration": {
                "model": self.config_list[0].get("model"),
                "work_dir": self.work_dir,
                "max_execution_time": self.max_execution_time
            }
        }
    
    def _extract_conversation(self, result):
        """Extract conversation details from result"""
        try:
            if hasattr(result, 'chat_history'):
                return [{"role": msg.get("role"), "content": msg.get("content", "")} 
                        for msg in result.chat_history[-5:]]  # Last 5 messages
            elif hasattr(result, 'summary'):
                return {"summary": result.summary}
            else:
                return {"result": str(result)}
        except:
            return {"result": "Conversation completed"}
    
    def run_all_demos(self):
        """Run all Lambda-safe demos"""
        results = {}
        
        demos = [
            ("Basic Conversation", self.demo_basic_conversation),
            ("Code Execution", self.demo_code_execution_lambda),
            ("Tool Usage", self.demo_tool_usage),
            ("Group Chat", self.demo_group_chat),
            ("Reflection Pattern", self.demo_reflection_pattern),
            ("ReAct Pattern", self.demo_react_pattern),
            ("Sequential Chat", self.demo_sequential_chat),
            ("Advanced Reasoning", self.demo_advanced_reasoning)
        ]
        
        for name, demo_func in demos:
            try:
                self._check_timeout()
                results[name] = {
                    "status": "success",
                    "result": demo_func()
                }
            except TimeoutError as e:
                results[name] = {"status": "timeout", "error": str(e)}
                break  # Stop if timeout approaching
            except Exception as e:
                results[name] = {"status": "error", "error": str(e)}
        
        return results


if __name__ == "__main__":
    # Test locally
    agent = AutoGenMasterAgentLambda()
    result = agent.demo_basic_conversation()
    print(json.dumps(result, indent=2))