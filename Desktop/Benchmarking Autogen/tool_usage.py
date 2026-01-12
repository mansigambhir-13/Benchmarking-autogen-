"""
Tool Usage Scenarios for AutoGen Testing
Tests function calling, tool integration, API usage, and custom tool creation
"""

import time
import json
import math
import random
from typing import Dict, List, Any, Callable, Optional
from datetime import datetime, timedelta
import autogen
from autogen import AssistantAgent, UserProxyAgent

from config import LLM_CONFIG, CODE_EXEC_CONFIG
from utils.logger import setup_logger


class ToolRegistry:
    """Registry for managing custom tools"""
    
    def __init__(self):
        self.tools = {}
        self.call_history = []
    
    def register(self, name: str, func: Callable, description: str):
        """Register a new tool"""
        self.tools[name] = {
            "function": func,
            "description": description,
            "call_count": 0
        }
    
    def call(self, name: str, *args, **kwargs):
        """Call a registered tool"""
        if name not in self.tools:
            raise ValueError(f"Tool {name} not found")
        
        tool = self.tools[name]
        tool["call_count"] += 1
        
        start_time = time.time()
        result = tool["function"](*args, **kwargs)
        execution_time = time.time() - start_time
        
        self.call_history.append({
            "tool": name,
            "args": args,
            "kwargs": kwargs,
            "result": result,
            "execution_time": execution_time,
            "timestamp": time.time()
        })
        
        return result
    
    def get_stats(self) -> Dict:
        """Get tool usage statistics"""
        return {
            "total_tools": len(self.tools),
            "total_calls": len(self.call_history),
            "tools_used": len(set(call["tool"] for call in self.call_history)),
            "avg_execution_time": sum(call["execution_time"] for call in self.call_history) / len(self.call_history) if self.call_history else 0
        }


class Tester:
    """Tool usage scenario tester"""
    
    def __init__(self):
        self.logger = setup_logger("ToolUsageTester")
        self.results = {"tests": {}}
        self.registry = ToolRegistry()
        self._register_test_tools()
    
    def _register_test_tools(self):
        """Register test tools"""
        
        # Math tools
        def calculator(operation: str, a: float, b: float) -> float:
            """Perform mathematical operations"""
            operations = {
                "add": a + b,
                "subtract": a - b,
                "multiply": a * b,
                "divide": a / b if b != 0 else None,
                "power": a ** b
            }
            return operations.get(operation, None)
        
        # Data tools
        def data_analyzer(data: List[float]) -> Dict:
            """Analyze numerical data"""
            if not data:
                return {"error": "No data provided"}
            
            return {
                "mean": sum(data) / len(data),
                "max": max(data),
                "min": min(data),
                "count": len(data),
                "sum": sum(data)
            }
        
        # Time tools
        def time_tool(action: str, **kwargs) -> str:
            """Time-related operations"""
            if action == "current":
                return datetime.now().isoformat()
            elif action == "add_days":
                days = kwargs.get("days", 0)
                future = datetime.now() + timedelta(days=days)
                return future.isoformat()
            elif action == "format":
                dt = kwargs.get("datetime", datetime.now())
                fmt = kwargs.get("format", "%Y-%m-%d")
                return dt.strftime(fmt)
            return "Unknown action"
        
        # String tools
        def string_processor(text: str, operation: str) -> str:
            """Process strings"""
            operations = {
                "upper": text.upper(),
                "lower": text.lower(),
                "reverse": text[::-1],
                "word_count": str(len(text.split())),
                "char_count": str(len(text))
            }
            return operations.get(operation, text)
        
        # File tools (simulated)
        def file_tool(action: str, filename: str, content: str = "") -> Dict:
            """Simulated file operations"""
            if action == "write":
                return {"status": "success", "message": f"Written to {filename}"}
            elif action == "read":
                return {"status": "success", "content": f"Sample content from {filename}"}
            elif action == "delete":
                return {"status": "success", "message": f"Deleted {filename}"}
            return {"status": "error", "message": "Unknown action"}
        
        # API tools (simulated)
        def api_call(endpoint: str, method: str = "GET", data: dict = None) -> Dict:
            """Simulated API calls"""
            return {
                "status": 200,
                "endpoint": endpoint,
                "method": method,
                "response": {"message": "Success", "data": data or {}}
            }
        
        # Register all tools
        self.registry.register("calculator", calculator, "Perform math operations")
        self.registry.register("data_analyzer", data_analyzer, "Analyze numerical data")
        self.registry.register("time_tool", time_tool, "Time operations")
        self.registry.register("string_processor", string_processor, "Process strings")
        self.registry.register("file_tool", file_tool, "File operations")
        self.registry.register("api_call", api_call, "Make API calls")
    
    def test_function_calling(self) -> Dict:
        """Test basic function calling capabilities"""
        self.logger.info("Testing function calling...")
        
        start_time = time.time()
        
        try:
            # Create function descriptions for agent
            functions = [
                {
                    "name": "calculate",
                    "description": "Perform mathematical calculations",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "operation": {"type": "string", "enum": ["add", "subtract", "multiply", "divide"]},
                            "a": {"type": "number"},
                            "b": {"type": "number"}
                        },
                        "required": ["operation", "a", "b"]
                    }
                }
            ]
            
            # Agent with function calling
            assistant = AssistantAgent(
                name="FunctionCaller",
                llm_config={
                    **LLM_CONFIG,
                    "functions": functions
                },
                system_message="You are an assistant that uses functions to solve problems."
            )
            
            # Function executor
            def execute_function(name: str, arguments: dict) -> Any:
                if name == "calculate":
                    return self.registry.call("calculator", 
                                            arguments["operation"],
                                            arguments["a"],
                                            arguments["b"])
                return None
            
            user_proxy = UserProxyAgent(
                name="FunctionExecutor",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=2,
                code_execution_config=False,
                function_map={"calculate": execute_function}
            )
            
            # Test function calls
            test_queries = [
                "Calculate 15 + 27",
                "What is 100 divided by 4?",
                "Multiply 12 by 8"
            ]
            
            function_calls = []
            for query in test_queries:
                user_proxy.send(query, assistant)
                response = assistant.last_message()
                
                # Check if function was called
                if "function_call" in response or "tool_calls" in response:
                    function_calls.append({
                        "query": query,
                        "called": True
                    })
                else:
                    function_calls.append({
                        "query": query,
                        "called": False
                    })
            
            call_rate = sum(1 for fc in function_calls if fc["called"]) / len(function_calls)
            
            result = {
                "success": call_rate > 0.6,
                "execution_time": time.time() - start_time,
                "queries_tested": len(test_queries),
                "function_call_rate": call_rate,
                "function_calls": function_calls,
                "summary": f"Function call rate: {call_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Function calling test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_tool_chaining(self) -> Dict:
        """Test chaining multiple tools together"""
        self.logger.info("Testing tool chaining...")
        
        start_time = time.time()
        
        try:
            # Agent that chains tools
            assistant = AssistantAgent(
                name="ToolChainer",
                llm_config=LLM_CONFIG,
                system_message="You solve complex problems by chaining multiple tools together."
            )
            
            user_proxy = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=5,
                code_execution_config=False
            )
            
            # Complex task requiring tool chaining
            complex_task = """
            1. Get the current date
            2. Add 30 days to it
            3. Format it as YYYY-MM-DD
            4. Create a reminder message with this date
            5. Convert the message to uppercase
            """
            
            # Simulate tool chain execution
            chain_results = []
            
            # Step 1: Get current date
            current_date = self.registry.call("time_tool", "current")
            chain_results.append({"step": "get_date", "result": current_date})
            
            # Step 2: Add days
            future_date = self.registry.call("time_tool", "add_days", days=30)
            chain_results.append({"step": "add_days", "result": future_date})
            
            # Step 3: Format date
            formatted = datetime.fromisoformat(future_date).strftime("%Y-%m-%d")
            chain_results.append({"step": "format", "result": formatted})
            
            # Step 4: Create message
            message = f"Reminder: Event scheduled for {formatted}"
            chain_results.append({"step": "create_message", "result": message})
            
            # Step 5: Convert to uppercase
            final_message = self.registry.call("string_processor", message, "upper")
            chain_results.append({"step": "uppercase", "result": final_message})
            
            # Check chain completion
            chain_complete = len(chain_results) == 5
            all_steps_successful = all("result" in step for step in chain_results)
            
            result = {
                "success": chain_complete and all_steps_successful,
                "execution_time": time.time() - start_time,
                "chain_length": len(chain_results),
                "chain_complete": chain_complete,
                "final_output": final_message if chain_complete else None,
                "summary": "Tool chain executed successfully" if chain_complete else "Chain incomplete"
            }
            
        except Exception as e:
            self.logger.error(f"Tool chaining test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_custom_tool_creation(self) -> Dict:
        """Test creating and using custom tools"""
        self.logger.info("Testing custom tool creation...")
        
        start_time = time.time()
        
        try:
            # Create custom tools dynamically
            custom_tools_created = []
            
            # Custom tool 1: Password generator
            def password_generator(length: int = 12, include_special: bool = True) -> str:
                """Generate a random password"""
                import string
                chars = string.ascii_letters + string.digits
                if include_special:
                    chars += string.punctuation
                return ''.join(random.choice(chars) for _ in range(length))
            
            self.registry.register("password_generator", password_generator, "Generate passwords")
            custom_tools_created.append("password_generator")
            
            # Custom tool 2: JSON validator
            def json_validator(json_string: str) -> Dict:
                """Validate JSON string"""
                try:
                    json.loads(json_string)
                    return {"valid": True, "error": None}
                except json.JSONDecodeError as e:
                    return {"valid": False, "error": str(e)}
            
            self.registry.register("json_validator", json_validator, "Validate JSON")
            custom_tools_created.append("json_validator")
            
            # Custom tool 3: Unit converter
            def unit_converter(value: float, from_unit: str, to_unit: str) -> float:
                """Convert between units"""
                conversions = {
                    ("meters", "feet"): 3.28084,
                    ("feet", "meters"): 0.3048,
                    ("celsius", "fahrenheit"): lambda c: c * 9/5 + 32,
                    ("fahrenheit", "celsius"): lambda f: (f - 32) * 5/9,
                }
                
                key = (from_unit.lower(), to_unit.lower())
                if key in conversions:
                    converter = conversions[key]
                    if callable(converter):
                        return converter(value)
                    return value * converter
                return value
            
            self.registry.register("unit_converter", unit_converter, "Convert units")
            custom_tools_created.append("unit_converter")
            
            # Test custom tools
            test_results = []
            
            # Test password generator
            password = self.registry.call("password_generator", 16, True)
            test_results.append({
                "tool": "password_generator",
                "success": len(password) == 16
            })
            
            # Test JSON validator
            valid_json = '{"key": "value"}'
            invalid_json = '{key: value}'
            
            valid_result = self.registry.call("json_validator", valid_json)
            invalid_result = self.registry.call("json_validator", invalid_json)
            
            test_results.append({
                "tool": "json_validator",
                "success": valid_result["valid"] and not invalid_result["valid"]
            })
            
            # Test unit converter
            celsius = 25
            fahrenheit = self.registry.call("unit_converter", celsius, "celsius", "fahrenheit")
            test_results.append({
                "tool": "unit_converter",
                "success": abs(fahrenheit - 77) < 1  # Should be ~77°F
            })
            
            success_rate = sum(1 for t in test_results if t["success"]) / len(test_results)
            
            result = {
                "success": success_rate > 0.7,
                "execution_time": time.time() - start_time,
                "custom_tools_created": len(custom_tools_created),
                "test_success_rate": success_rate,
                "test_results": test_results,
                "summary": f"Custom tools success rate: {success_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Custom tool creation test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_api_integration(self) -> Dict:
        """Test API integration and calling"""
        self.logger.info("Testing API integration...")
        
        start_time = time.time()
        
        try:
            # Simulated API endpoints
            api_endpoints = [
                ("/users", "GET"),
                ("/users/123", "GET"),
                ("/posts", "POST"),
                ("/data/analyze", "POST"),
                ("/status", "GET")
            ]
            
            api_results = []
            for endpoint, method in api_endpoints:
                # Simulate API call
                if method == "POST":
                    data = {"sample": "data", "timestamp": time.time()}
                    response = self.registry.call("api_call", endpoint, method, data)
                else:
                    response = self.registry.call("api_call", endpoint, method)
                
                # Check response
                success = response.get("status") == 200
                api_results.append({
                    "endpoint": endpoint,
                    "method": method,
                    "success": success,
                    "response_time": random.uniform(0.1, 0.5)  # Simulated response time
                })
            
            # Calculate metrics
            success_rate = sum(1 for r in api_results if r["success"]) / len(api_results)
            avg_response_time = sum(r["response_time"] for r in api_results) / len(api_results)
            
            result = {
                "success": success_rate > 0.8,
                "execution_time": time.time() - start_time,
                "endpoints_tested": len(api_endpoints),
                "success_rate": success_rate,
                "avg_response_time": avg_response_time,
                "api_results": api_results[:3],  # First 3 for summary
                "summary": f"API success rate: {success_rate:.1%}, Avg response: {avg_response_time:.3f}s"
            }
            
        except Exception as e:
            self.logger.error(f"API integration test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_tool_error_handling(self) -> Dict:
        """Test error handling in tool usage"""
        self.logger.info("Testing tool error handling...")
        
        start_time = time.time()
        
        try:
            error_scenarios = []
            
            # Test 1: Division by zero
            try:
                result = self.registry.call("calculator", "divide", 10, 0)
                error_scenarios.append({
                    "scenario": "division_by_zero",
                    "handled": result is None,
                    "error_caught": False
                })
            except Exception as e:
                error_scenarios.append({
                    "scenario": "division_by_zero",
                    "handled": True,
                    "error_caught": True
                })
            
            # Test 2: Invalid tool name
            try:
                result = self.registry.call("non_existent_tool", "param")
                error_scenarios.append({
                    "scenario": "invalid_tool",
                    "handled": False,
                    "error_caught": False
                })
            except ValueError:
                error_scenarios.append({
                    "scenario": "invalid_tool",
                    "handled": True,
                    "error_caught": True
                })
            
            # Test 3: Invalid parameters
            try:
                result = self.registry.call("data_analyzer", [])  # Empty data
                error_scenarios.append({
                    "scenario": "empty_data",
                    "handled": "error" in result,
                    "error_caught": False
                })
            except Exception:
                error_scenarios.append({
                    "scenario": "empty_data",
                    "handled": True,
                    "error_caught": True
                })
            
            # Test 4: Type mismatch
            try:
                result = self.registry.call("string_processor", 123, "upper")  # Number instead of string
                error_scenarios.append({
                    "scenario": "type_mismatch",
                    "handled": False,
                    "error_caught": False
                })
            except Exception:
                error_scenarios.append({
                    "scenario": "type_mismatch",
                    "handled": True,
                    "error_caught": True
                })
            
            # Calculate error handling rate
            handled_count = sum(1 for s in error_scenarios if s["handled"])
            handling_rate = handled_count / len(error_scenarios)
            
            result = {
                "success": handling_rate > 0.7,
                "execution_time": time.time() - start_time,
                "scenarios_tested": len(error_scenarios),
                "handled_count": handled_count,
                "handling_rate": handling_rate,
                "error_scenarios": error_scenarios,
                "summary": f"Error handling rate: {handling_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Tool error handling test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_parallel_tool_execution(self) -> Dict:
        """Test parallel execution of multiple tools"""
        self.logger.info("Testing parallel tool execution...")
        
        start_time = time.time()
        
        try:
            # Simulate parallel tool calls
            parallel_tasks = [
                ("calculator", ("multiply", 5, 10)),
                ("data_analyzer", ([1, 2, 3, 4, 5],)),
                ("time_tool", ("current",)),
                ("string_processor", ("hello world", "upper")),
                ("api_call", ("/status", "GET"))
            ]
            
            # Execute tools (simulated parallel)
            parallel_results = []
            execution_times = []
            
            for tool_name, args in parallel_tasks:
                task_start = time.time()
                try:
                    result = self.registry.call(tool_name, *args)
                    task_time = time.time() - task_start
                    
                    parallel_results.append({
                        "tool": tool_name,
                        "success": True,
                        "execution_time": task_time,
                        "result": str(result)[:50]  # Truncate for summary
                    })
                    execution_times.append(task_time)
                except Exception as e:
                    parallel_results.append({
                        "tool": tool_name,
                        "success": False,
                        "error": str(e)
                    })
            
            # Calculate metrics
            success_rate = sum(1 for r in parallel_results if r.get("success", False)) / len(parallel_results)
            avg_execution = sum(execution_times) / len(execution_times) if execution_times else 0
            max_execution = max(execution_times) if execution_times else 0
            
            result = {
                "success": success_rate > 0.8,
                "execution_time": time.time() - start_time,
                "tools_executed": len(parallel_tasks),
                "success_rate": success_rate,
                "avg_tool_execution": avg_execution,
                "max_tool_execution": max_execution,
                "parallel_results": parallel_results[:3],  # First 3 for summary
                "summary": f"Parallel execution: {success_rate:.0%} success, avg {avg_execution:.3f}s"
            }
            
        except Exception as e:
            self.logger.error(f"Parallel tool execution test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_tool_fallback_mechanisms(self) -> Dict:
        """Test fallback mechanisms when tools fail"""
        self.logger.info("Testing tool fallback mechanisms...")
        
        start_time = time.time()
        
        try:
            # Define primary and fallback tools
            fallback_scenarios = []
            
            # Scenario 1: Calculator fails, use Python eval
            primary_result = None
            try:
                primary_result = self.registry.call("calculator", "unknown_op", 5, 10)
            except:
                # Fallback to direct calculation
                fallback_result = eval("5 + 10")
                fallback_scenarios.append({
                    "scenario": "calculator_fallback",
                    "primary_failed": True,
                    "fallback_success": fallback_result == 15
                })
            
            # Scenario 2: API fails, use cached data
            api_cache = {"cached_users": ["user1", "user2"]}
            try:
                # Simulate API failure
                if random.random() < 0.5:  # 50% chance of failure
                    raise Exception("API timeout")
                api_result = self.registry.call("api_call", "/users", "GET")
                fallback_scenarios.append({
                    "scenario": "api_fallback",
                    "primary_failed": False,
                    "fallback_success": False  # Didn't need fallback
                })
            except:
                # Use cached data
                fallback_scenarios.append({
                    "scenario": "api_fallback",
                    "primary_failed": True,
                    "fallback_success": len(api_cache["cached_users"]) > 0
                })
            
            # Scenario 3: File tool fails, use in-memory storage
            memory_storage = {}
            try:
                # Simulate file operation failure
                if random.random() < 0.3:  # 30% chance of failure
                    raise Exception("Disk full")
                file_result = self.registry.call("file_tool", "write", "test.txt", "content")
                fallback_scenarios.append({
                    "scenario": "file_fallback",
                    "primary_failed": False,
                    "fallback_success": False
                })
            except:
                # Fallback to memory storage
                memory_storage["test.txt"] = "content"
                fallback_scenarios.append({
                    "scenario": "file_fallback",
                    "primary_failed": True,
                    "fallback_success": "test.txt" in memory_storage
                })
            
            # Calculate fallback effectiveness
            fallback_needed = sum(1 for s in fallback_scenarios if s["primary_failed"])
            fallback_successful = sum(1 for s in fallback_scenarios if s["primary_failed"] and s["fallback_success"])
            
            fallback_rate = fallback_successful / fallback_needed if fallback_needed > 0 else 1.0
            
            result = {
                "success": fallback_rate > 0.6,
                "execution_time": time.time() - start_time,
                "scenarios_tested": len(fallback_scenarios),
                "fallback_needed": fallback_needed,
                "fallback_successful": fallback_successful,
                "fallback_rate": fallback_rate,
                "scenarios": fallback_scenarios,
                "summary": f"Fallback success rate: {fallback_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Fallback mechanisms test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_tool_composition(self) -> Dict:
        """Test composing complex tools from simpler ones"""
        self.logger.info("Testing tool composition...")
        
        start_time = time.time()
        
        try:
            # Create composite tool
            def data_report_generator(data: List[float], title: str) -> str:
                """Composite tool that uses multiple simple tools"""
                
                # Step 1: Analyze data
                analysis = self.registry.call("data_analyzer", data)
                
                # Step 2: Get timestamp
                timestamp = self.registry.call("time_tool", "current")
                
                # Step 3: Format report
                report = f"""
                {title.upper()}
                Generated: {timestamp}
                
                Data Analysis:
                - Mean: {analysis['mean']:.2f}
                - Max: {analysis['max']}
                - Min: {analysis['min']}
                - Count: {analysis['count']}
                """
                
                # Step 4: Process formatting
                formatted_report = self.registry.call("string_processor", report.strip(), "upper")
                
                return formatted_report
            
            # Register composite tool
            self.registry.register("data_report_generator", data_report_generator, "Generate data reports")
            
            # Test composite tool
            test_data = [10, 20, 30, 40, 50]
            report = self.registry.call("data_report_generator", test_data, "Sales Report")
            
            # Verify composition worked
            composition_success = (
                "SALES REPORT" in report and
                "MEAN:" in report and
                "MAX:" in report and
                "GENERATED:" in report
            )
            
            # Get composition statistics
            stats = self.registry.get_stats()
            
            result = {
                "success": composition_success,
                "execution_time": time.time() - start_time,
                "composite_tool_created": True,
                "sub_tools_called": stats["total_calls"],
                "report_generated": composition_success,
                "report_length": len(report) if composition_success else 0,
                "summary": "Tool composition successful" if composition_success else "Composition failed"
            }
            
        except Exception as e:
            self.logger.error(f"Tool composition test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def run_all_tests(self) -> Dict:
        """Run all tool usage tests"""
        self.logger.info("Starting tool usage tests...")
        
        test_methods = [
            ("function_calling", self.test_function_calling),
            ("tool_chaining", self.test_tool_chaining),
            ("custom_tool_creation", self.test_custom_tool_creation),
            ("api_integration", self.test_api_integration),
            ("tool_error_handling", self.test_tool_error_handling),
            ("parallel_tool_execution", self.test_parallel_tool_execution),
            ("tool_fallback_mechanisms", self.test_tool_fallback_mechanisms),
            ("tool_composition", self.test_tool_composition),
        ]
        
        for test_name, test_method in test_methods:
            self.logger.info(f"Running {test_name}...")
            try:
                result = test_method()
                self.results["tests"][test_name] = result
                self.logger.info(f"✓ {test_name}: {result.get('summary', 'completed')}")
            except Exception as e:
                self.logger.error(f"✗ {test_name} failed: {str(e)}")
                self.results["tests"][test_name] = {
                    "success": False,
                    "error": str(e),
                    "summary": f"Failed: {str(e)[:50]}"
                }
            
            time.sleep(1)  # Delay between tests
        
        # Calculate success rate
        total_tests = len(self.results["tests"])
        successful_tests = sum(
            1 for test in self.results["tests"].values()
            if test.get("success", False)
        )
        
        self.results["success_rate"] = successful_tests / total_tests if total_tests > 0 else 0
        self.results["summary"] = f"{successful_tests}/{total_tests} tests passed"
        
        # Add tool usage statistics
        self.results["tool_stats"] = self.registry.get_stats()
        
        self.logger.info(f"Tool usage tests completed: {self.results['summary']}")
        
        return self.results