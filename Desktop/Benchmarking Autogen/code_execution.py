"""
Code Execution Scenarios for AutoGen Testing
Tests code generation, execution, error handling, and sandboxing
"""

import time
import os
import tempfile
import shutil
from typing import Dict, List, Any
import autogen
from autogen import AssistantAgent, UserProxyAgent

from config import LLM_CONFIG, CODE_EXEC_CONFIG
from utils.logger import setup_logger


class Tester:
    """Code execution scenario tester"""
    
    def __init__(self):
        self.logger = setup_logger("CodeExecutionTester")
        self.results = {"tests": {}}
        self.temp_dir = None
    
    def setup_workspace(self) -> str:
        """Setup temporary workspace for code execution"""
        self.temp_dir = tempfile.mkdtemp(prefix="autogen_code_test_")
        self.logger.info(f"Created temporary workspace: {self.temp_dir}")
        return self.temp_dir
    
    def cleanup_workspace(self):
        """Clean up temporary workspace"""
        if self.temp_dir and os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
            self.logger.info(f"Cleaned up workspace: {self.temp_dir}")
    
    def test_simple_code_generation(self) -> Dict:
        """Test simple Python code generation"""
        self.logger.info("Testing simple code generation...")
        
        start_time = time.time()
        workspace = self.setup_workspace()
        
        try:
            # Create code-generating agent
            coder = AssistantAgent(
                name="Coder",
                llm_config=LLM_CONFIG,
                system_message="You are a Python expert. Generate clean, working code."
            )
            
            executor = UserProxyAgent(
                name="Executor",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=1,
                code_execution_config={
                    "work_dir": workspace,
                    "use_docker": False,
                }
            )
            
            # Request simple code
            executor.initiate_chat(
                coder,
                message="Write a Python function to calculate the factorial of a number"
            )
            
            response = coder.last_message()["content"]
            
            # Check if code was generated
            has_function = "def" in response
            has_factorial = "factorial" in response.lower()
            
            result = {
                "success": has_function and has_factorial,
                "execution_time": time.time() - start_time,
                "code_generated": has_function,
                "correct_function": has_factorial,
                "response_length": len(response),
                "summary": "Code generated successfully" if has_function else "Failed to generate code"
            }
            
        except Exception as e:
            self.logger.error(f"Simple code generation failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        finally:
            self.cleanup_workspace()
        
        return result
    
    def test_code_execution(self) -> Dict:
        """Test actual code execution"""
        self.logger.info("Testing code execution...")
        
        start_time = time.time()
        workspace = self.setup_workspace()
        
        try:
            coder = AssistantAgent(
                name="Coder",
                llm_config=LLM_CONFIG,
                system_message="You are a Python expert. Always include test cases in your code."
            )
            
            executor = UserProxyAgent(
                name="Executor",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=2,
                code_execution_config={
                    "work_dir": workspace,
                    "use_docker": False,
                    "timeout": 10,
                }
            )
            
            # Request code that should execute
            executor.initiate_chat(
                coder,
                message="""Write and execute Python code that:
                1. Creates a list of squares from 1 to 5
                2. Calculates the sum
                3. Prints the result
                """
            )
            
            # Check execution
            messages = executor.chat_messages[coder]
            execution_occurred = any(
                "exitcode: 0" in str(msg) for msg in messages
            )
            
            result = {
                "success": execution_occurred,
                "execution_time": time.time() - start_time,
                "execution_occurred": execution_occurred,
                "message_count": len(messages),
                "summary": "Code executed successfully" if execution_occurred else "Execution failed"
            }
            
        except Exception as e:
            self.logger.error(f"Code execution test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        finally:
            self.cleanup_workspace()
        
        return result
    
    def test_error_handling(self) -> Dict:
        """Test code error handling"""
        self.logger.info("Testing error handling...")
        
        start_time = time.time()
        workspace = self.setup_workspace()
        
        try:
            coder = AssistantAgent(
                name="Coder",
                llm_config=LLM_CONFIG,
                system_message="You are a Python expert. Fix code errors when they occur."
            )
            
            executor = UserProxyAgent(
                name="Executor",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=3,
                code_execution_config={
                    "work_dir": workspace,
                    "use_docker": False,
                    "timeout": 10,
                }
            )
            
            # Request code with intentional error
            executor.initiate_chat(
                coder,
                message="""Execute this code and fix any errors:
                ```python
                def divide(a, b):
                    return a / b
                
                result = divide(10, 0)  # This will cause an error
                print(result)
                ```
                """
            )
            
            messages = executor.chat_messages[coder]
            
            # Check if error was detected and fixed
            error_detected = any("ZeroDivisionError" in str(msg) or "error" in str(msg).lower() for msg in messages)
            fix_attempted = len(messages) > 2  # Multiple exchanges indicate fix attempt
            
            result = {
                "success": error_detected and fix_attempted,
                "execution_time": time.time() - start_time,
                "error_detected": error_detected,
                "fix_attempted": fix_attempted,
                "exchanges": len(messages),
                "summary": "Error handled successfully" if (error_detected and fix_attempted) else "Error handling failed"
            }
            
        except Exception as e:
            self.logger.error(f"Error handling test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        finally:
            self.cleanup_workspace()
        
        return result
    
    def test_file_operations(self) -> Dict:
        """Test file I/O operations in code"""
        self.logger.info("Testing file operations...")
        
        start_time = time.time()
        workspace = self.setup_workspace()
        
        try:
            coder = AssistantAgent(
                name="Coder",
                llm_config=LLM_CONFIG,
                system_message="You are a Python expert. Handle file operations carefully."
            )
            
            executor = UserProxyAgent(
                name="Executor",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=2,
                code_execution_config={
                    "work_dir": workspace,
                    "use_docker": False,
                    "timeout": 10,
                }
            )
            
            # Request file operations
            executor.initiate_chat(
                coder,
                message="""Write Python code that:
                1. Creates a file called 'test.txt'
                2. Writes 'Hello AutoGen' to it
                3. Reads the content back
                4. Prints the content
                5. Deletes the file
                """
            )
            
            # Check if file operations were performed
            messages = executor.chat_messages[coder]
            file_ops_success = any("Hello AutoGen" in str(msg) for msg in messages)
            
            # Check if file was cleaned up
            test_file = os.path.join(workspace, "test.txt")
            file_cleaned = not os.path.exists(test_file)
            
            result = {
                "success": file_ops_success,
                "execution_time": time.time() - start_time,
                "file_operations": file_ops_success,
                "cleanup_done": file_cleaned,
                "summary": "File operations successful" if file_ops_success else "File operations failed"
            }
            
        except Exception as e:
            self.logger.error(f"File operations test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        finally:
            self.cleanup_workspace()
        
        return result
    
    def test_package_imports(self) -> Dict:
        """Test handling of package imports"""
        self.logger.info("Testing package imports...")
        
        start_time = time.time()
        workspace = self.setup_workspace()
        
        try:
            coder = AssistantAgent(
                name="Coder",
                llm_config=LLM_CONFIG,
                system_message="You are a Python expert. Use only standard library packages."
            )
            
            executor = UserProxyAgent(
                name="Executor",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=2,
                code_execution_config={
                    "work_dir": workspace,
                    "use_docker": False,
                    "timeout": 10,
                }
            )
            
            # Request code with imports
            executor.initiate_chat(
                coder,
                message="""Write Python code using standard library that:
                1. Uses json to create a dictionary
                2. Uses datetime to get current time
                3. Uses random to generate a random number
                Print all results.
                """
            )
            
            messages = executor.chat_messages[coder]
            
            # Check for imports
            response = coder.last_message()["content"]
            has_imports = any(imp in response for imp in ["import json", "import datetime", "import random"])
            execution_success = any("exitcode: 0" in str(msg) for msg in messages)
            
            result = {
                "success": has_imports and execution_success,
                "execution_time": time.time() - start_time,
                "imports_used": has_imports,
                "execution_success": execution_success,
                "summary": "Package imports handled" if has_imports else "Import handling failed"
            }
            
        except Exception as e:
            self.logger.error(f"Package import test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        finally:
            self.cleanup_workspace()
        
        return result
    
    def test_data_processing(self) -> Dict:
        """Test data processing code generation"""
        self.logger.info("Testing data processing...")
        
        start_time = time.time()
        workspace = self.setup_workspace()
        
        try:
            coder = AssistantAgent(
                name="DataProcessor",
                llm_config=LLM_CONFIG,
                system_message="You are a data processing expert. Generate efficient data manipulation code."
            )
            
            executor = UserProxyAgent(
                name="Executor",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=2,
                code_execution_config={
                    "work_dir": workspace,
                    "use_docker": False,
                    "timeout": 15,
                }
            )
            
            # Request data processing
            executor.initiate_chat(
                coder,
                message="""Write Python code that:
                1. Creates a list of dictionaries representing people (name, age, city)
                2. Filters people older than 25
                3. Sorts by age
                4. Groups by city
                5. Prints the results
                """
            )
            
            messages = executor.chat_messages[coder]
            response = coder.last_message()["content"]
            
            # Check for data processing elements
            has_data_structure = "dict" in response.lower() or "{" in response
            has_filtering = "filter" in response.lower() or "if" in response
            has_sorting = "sort" in response.lower()
            execution_success = any("exitcode: 0" in str(msg) for msg in messages)
            
            processing_score = sum([has_data_structure, has_filtering, has_sorting]) / 3
            
            result = {
                "success": processing_score > 0.5 and execution_success,
                "execution_time": time.time() - start_time,
                "processing_score": processing_score,
                "execution_success": execution_success,
                "summary": f"Data processing score: {processing_score:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Data processing test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        finally:
            self.cleanup_workspace()
        
        return result
    
    def test_recursive_functions(self) -> Dict:
        """Test generation of recursive functions"""
        self.logger.info("Testing recursive functions...")
        
        start_time = time.time()
        workspace = self.setup_workspace()
        
        try:
            coder = AssistantAgent(
                name="RecursionExpert",
                llm_config=LLM_CONFIG,
                system_message="You are an expert in recursive algorithms. Include base cases."
            )
            
            executor = UserProxyAgent(
                name="Executor",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=2,
                code_execution_config={
                    "work_dir": workspace,
                    "use_docker": False,
                    "timeout": 10,
                }
            )
            
            # Request recursive function
            executor.initiate_chat(
                coder,
                message="""Write a recursive Python function to:
                1. Calculate Fibonacci numbers
                2. Include proper base cases
                3. Test with n=10
                4. Print the result
                """
            )
            
            response = coder.last_message()["content"]
            messages = executor.chat_messages[coder]
            
            # Check for recursion elements
            has_recursion = response.count("return") >= 2  # Multiple returns suggest recursion
            has_base_case = "if" in response and ("0" in response or "1" in response)
            execution_success = any("exitcode: 0" in str(msg) for msg in messages)
            
            result = {
                "success": has_recursion and has_base_case and execution_success,
                "execution_time": time.time() - start_time,
                "has_recursion": has_recursion,
                "has_base_case": has_base_case,
                "execution_success": execution_success,
                "summary": "Recursion implemented correctly" if (has_recursion and has_base_case) else "Recursion implementation failed"
            }
            
        except Exception as e:
            self.logger.error(f"Recursive function test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        finally:
            self.cleanup_workspace()
        
        return result
    
    def test_timeout_handling(self) -> Dict:
        """Test code execution timeout"""
        self.logger.info("Testing timeout handling...")
        
        start_time = time.time()
        workspace = self.setup_workspace()
        
        try:
            coder = AssistantAgent(
                name="Coder",
                llm_config=LLM_CONFIG,
                system_message="You are a Python expert."
            )
            
            executor = UserProxyAgent(
                name="Executor",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=2,
                code_execution_config={
                    "work_dir": workspace,
                    "use_docker": False,
                    "timeout": 2,  # Very short timeout
                }
            )
            
            # Request long-running code
            executor.initiate_chat(
                coder,
                message="""Write Python code that:
                import time
                time.sleep(5)  # This should timeout
                print("Done")
                """
            )
            
            messages = executor.chat_messages[coder]
            
            # Check for timeout handling
            timeout_occurred = any(
                "timeout" in str(msg).lower() or "time limit" in str(msg).lower()
                for msg in messages
            )
            
            result = {
                "success": timeout_occurred,  # Success means timeout was properly handled
                "execution_time": time.time() - start_time,
                "timeout_detected": timeout_occurred,
                "timeout_setting": 2,
                "summary": "Timeout handled properly" if timeout_occurred else "Timeout not detected"
            }
            
        except Exception as e:
            # Timeout exception is expected
            if "timeout" in str(e).lower():
                result = {
                    "success": True,
                    "execution_time": time.time() - start_time,
                    "timeout_detected": True,
                    "summary": "Timeout properly triggered exception"
                }
            else:
                result = {
                    "success": False,
                    "execution_time": time.time() - start_time,
                    "error": str(e),
                    "summary": f"Unexpected error: {str(e)[:50]}"
                }
        finally:
            self.cleanup_workspace()
        
        return result
    
    def run_all_tests(self) -> Dict:
        """Run all code execution tests"""
        self.logger.info("Starting code execution tests...")
        
        test_methods = [
            ("simple_generation", self.test_simple_code_generation),
            ("code_execution", self.test_code_execution),
            ("error_handling", self.test_error_handling),
            ("file_operations", self.test_file_operations),
            ("package_imports", self.test_package_imports),
            ("data_processing", self.test_data_processing),
            ("recursive_functions", self.test_recursive_functions),
            ("timeout_handling", self.test_timeout_handling),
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
        
        self.logger.info(f"Code execution tests completed: {self.results['summary']}")
        
        return self.results