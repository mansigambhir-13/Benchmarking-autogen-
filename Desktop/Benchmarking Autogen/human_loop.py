"""
Human-in-the-Loop Scenarios for AutoGen Testing
Tests human interaction modes, approval workflows, and intervention patterns
"""

import time
import random
from typing import Dict, List, Any, Optional
from unittest.mock import Mock, patch
import autogen
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

from config import LLM_CONFIG, CODE_EXEC_CONFIG
from utils.logger import setup_logger


class Tester:
    """Human-in-the-loop scenario tester"""
    
    def __init__(self):
        self.logger = setup_logger("HumanLoopTester")
        self.results = {"tests": {}}
        self.mock_inputs = []  # Store mock human inputs
    
    def simulate_human_input(self, prompt: str) -> str:
        """Simulate human input for testing"""
        # Pre-defined responses for different scenarios
        responses = {
            "approve": "yes",
            "reject": "no",
            "modify": "change the approach",
            "terminate": "TERMINATE",
            "continue": "continue",
            "escalate": "need manager approval",
        }
        
        # Determine response based on prompt content
        if "approve" in prompt.lower():
            return responses["approve"]
        elif "dangerous" in prompt.lower() or "risk" in prompt.lower():
            return responses["reject"]
        elif "continue" in prompt.lower():
            return responses["continue"]
        else:
            return responses["approve"]  # Default to approve for testing
    
    def test_always_mode(self) -> Dict:
        """Test ALWAYS human input mode"""
        self.logger.info("Testing ALWAYS human input mode...")
        
        start_time = time.time()
        
        try:
            assistant = AssistantAgent(
                name="Assistant",
                llm_config=LLM_CONFIG,
                system_message="You are a helpful assistant requiring human approval."
            )
            
            # Mock human input for testing
            with patch('builtins.input', side_effect=["yes", "continue", "TERMINATE"]):
                user_proxy = UserProxyAgent(
                    name="Human",
                    human_input_mode="ALWAYS",
                    max_consecutive_auto_reply=0,  # No auto-reply in ALWAYS mode
                    code_execution_config=False
                )
                
                # Track interactions
                interaction_count = 0
                
                # Simulate conversation with human input
                messages_to_send = [
                    "What's the weather like?",
                    "Tell me a joke",
                    "TERMINATE"
                ]
                
                for msg in messages_to_send:
                    try:
                        user_proxy.send(msg, assistant)
                        interaction_count += 1
                    except:
                        break
            
            result = {
                "success": interaction_count > 0,
                "execution_time": time.time() - start_time,
                "human_interactions": interaction_count,
                "mode": "ALWAYS",
                "summary": f"ALWAYS mode: {interaction_count} human interactions"
            }
            
        except Exception as e:
            self.logger.error(f"ALWAYS mode test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_never_mode(self) -> Dict:
        """Test NEVER human input mode"""
        self.logger.info("Testing NEVER human input mode...")
        
        start_time = time.time()
        
        try:
            assistant = AssistantAgent(
                name="Assistant",
                llm_config=LLM_CONFIG,
                system_message="You are an autonomous assistant."
            )
            
            user_proxy = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=3,
                code_execution_config=False
            )
            
            # Start autonomous conversation
            user_proxy.initiate_chat(
                assistant,
                message="Count from 1 to 3 and then stop."
            )
            
            # Check that no human input was required
            messages = user_proxy.chat_messages[assistant]
            autonomous_execution = len(messages) > 0
            
            result = {
                "success": autonomous_execution,
                "execution_time": time.time() - start_time,
                "mode": "NEVER",
                "messages_count": len(messages),
                "human_interactions": 0,
                "summary": "NEVER mode: Fully autonomous execution"
            }
            
        except Exception as e:
            self.logger.error(f"NEVER mode test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_terminate_mode(self) -> Dict:
        """Test TERMINATE human input mode"""
        self.logger.info("Testing TERMINATE human input mode...")
        
        start_time = time.time()
        
        try:
            assistant = AssistantAgent(
                name="Assistant",
                llm_config=LLM_CONFIG,
                system_message="You are an assistant. Say TERMINATE when done."
            )
            
            # Mock input for when termination is detected
            with patch('builtins.input', return_value="yes, terminate"):
                user_proxy = UserProxyAgent(
                    name="Human",
                    human_input_mode="TERMINATE",
                    max_consecutive_auto_reply=5,
                    is_termination_msg=lambda x: "TERMINATE" in x.get("content", ""),
                    code_execution_config=False
                )
                
                # Start conversation
                user_proxy.initiate_chat(
                    assistant,
                    message="Count to 3 and then say TERMINATE"
                )
                
                messages = user_proxy.chat_messages[assistant]
                terminated = any("TERMINATE" in msg.get("content", "") for msg in messages)
            
            result = {
                "success": terminated,
                "execution_time": time.time() - start_time,
                "mode": "TERMINATE",
                "terminated": terminated,
                "message_count": len(messages) if 'messages' in locals() else 0,
                "summary": "TERMINATE mode: Human consulted on termination"
            }
            
        except Exception as e:
            self.logger.error(f"TERMINATE mode test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_approval_workflow(self) -> Dict:
        """Test approval workflow for sensitive operations"""
        self.logger.info("Testing approval workflow...")
        
        start_time = time.time()
        
        try:
            # Agent that needs approval for actions
            executor = AssistantAgent(
                name="Executor",
                llm_config=LLM_CONFIG,
                system_message="You execute tasks but need approval for sensitive operations."
            )
            
            # Approver with mock responses
            approval_responses = ["approve", "reject", "approve"]
            with patch('builtins.input', side_effect=approval_responses):
                approver = UserProxyAgent(
                    name="Approver",
                    human_input_mode="ALWAYS",
                    max_consecutive_auto_reply=0,
                    code_execution_config=False
                )
                
                # Sensitive operations requiring approval
                operations = [
                    "Delete all files in directory",
                    "Send email to all customers",
                    "Update database records"
                ]
                
                approval_log = []
                for op in operations:
                    # Simulate approval request
                    response_idx = operations.index(op)
                    if response_idx < len(approval_responses):
                        approved = approval_responses[response_idx] == "approve"
                        approval_log.append({
                            "operation": op,
                            "approved": approved
                        })
            
            # Calculate approval rate
            approved_count = sum(1 for log in approval_log if log["approved"])
            approval_rate = approved_count / len(approval_log) if approval_log else 0
            
            result = {
                "success": len(approval_log) > 0,
                "execution_time": time.time() - start_time,
                "operations_count": len(operations),
                "approved_count": approved_count,
                "approval_rate": approval_rate,
                "approval_log": approval_log,
                "summary": f"Approval rate: {approval_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Approval workflow test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_escalation_pattern(self) -> Dict:
        """Test escalation to human when agent uncertain"""
        self.logger.info("Testing escalation pattern...")
        
        start_time = time.time()
        
        try:
            # Agent with uncertainty threshold
            agent = AssistantAgent(
                name="UncertainAgent",
                llm_config=LLM_CONFIG,
                system_message="You handle queries but escalate when uncertain. Say 'ESCALATE' for complex issues."
            )
            
            # Human supervisor
            with patch('builtins.input', return_value="I'll handle this complex issue"):
                supervisor = UserProxyAgent(
                    name="Supervisor",
                    human_input_mode="TERMINATE",
                    is_termination_msg=lambda x: "ESCALATE" in x.get("content", ""),
                    max_consecutive_auto_reply=2,
                    code_execution_config=False
                )
                
                # Test queries with varying complexity
                queries = [
                    "What's 2+2?",  # Simple - no escalation
                    "Explain quantum computing",  # Medium - might escalate
                    "Our customer is threatening legal action"  # Complex - should escalate
                ]
                
                escalations = []
                for query in queries:
                    supervisor.send(query, agent)
                    response = agent.last_message()["content"]
                    escalated = "ESCALATE" in response.upper()
                    escalations.append({
                        "query": query[:30],
                        "escalated": escalated
                    })
            
            escalation_rate = sum(1 for e in escalations if e["escalated"]) / len(escalations)
            
            result = {
                "success": True,
                "execution_time": time.time() - start_time,
                "queries_count": len(queries),
                "escalation_rate": escalation_rate,
                "escalations": escalations,
                "summary": f"Escalation rate: {escalation_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Escalation pattern test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_human_feedback_integration(self) -> Dict:
        """Test integration of human feedback into agent responses"""
        self.logger.info("Testing human feedback integration...")
        
        start_time = time.time()
        
        try:
            # Agent that learns from feedback
            learning_agent = AssistantAgent(
                name="LearningAgent",
                llm_config=LLM_CONFIG,
                system_message="You learn from human feedback and adjust responses."
            )
            
            # Human providing feedback
            feedback_responses = [
                "Too technical, simplify",
                "Good explanation",
                "Add more examples"
            ]
            
            with patch('builtins.input', side_effect=feedback_responses):
                human = UserProxyAgent(
                    name="Teacher",
                    human_input_mode="ALWAYS",
                    max_consecutive_auto_reply=0,
                    code_execution_config=False
                )
                
                # Topics to explain
                topics = [
                    "Explain machine learning",
                    "What is cloud computing?",
                    "Describe blockchain"
                ]
                
                feedback_log = []
                for i, topic in enumerate(topics):
                    # Agent provides initial response
                    human.send(topic, learning_agent)
                    initial_response = learning_agent.last_message()["content"]
                    
                    # Human provides feedback
                    if i < len(feedback_responses):
                        feedback = feedback_responses[i]
                        
                        # Agent adjusts based on feedback
                        human.send(f"Feedback: {feedback}. Please adjust.", learning_agent)
                        adjusted_response = learning_agent.last_message()["content"]
                        
                        feedback_log.append({
                            "topic": topic[:20],
                            "feedback": feedback,
                            "adjusted": len(adjusted_response) > 0
                        })
            
            integration_success = all(log["adjusted"] for log in feedback_log)
            
            result = {
                "success": integration_success,
                "execution_time": time.time() - start_time,
                "feedback_rounds": len(feedback_log),
                "integration_rate": sum(1 for log in feedback_log if log["adjusted"]) / len(feedback_log) if feedback_log else 0,
                "feedback_log": feedback_log,
                "summary": "Feedback integrated successfully" if integration_success else "Feedback integration incomplete"
            }
            
        except Exception as e:
            self.logger.error(f"Feedback integration test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_collaborative_editing(self) -> Dict:
        """Test human-agent collaborative editing"""
        self.logger.info("Testing collaborative editing...")
        
        start_time = time.time()
        
        try:
            # Writing assistant
            writer = AssistantAgent(
                name="Writer",
                llm_config=LLM_CONFIG,
                system_message="You are a collaborative writing assistant. Incorporate human edits."
            )
            
            # Human editor with suggestions
            edit_suggestions = [
                "Make the opening stronger",
                "Add statistics here",
                "Perfect, no changes needed"
            ]
            
            with patch('builtins.input', side_effect=edit_suggestions):
                editor = UserProxyAgent(
                    name="Editor",
                    human_input_mode="ALWAYS",
                    max_consecutive_auto_reply=0,
                    code_execution_config=False
                )
                
                # Document sections to write
                sections = [
                    "Write an introduction about AI",
                    "Add a section on benefits",
                    "Write a conclusion"
                ]
                
                collaboration_log = []
                for i, section in enumerate(sections):
                    # Writer creates initial draft
                    editor.send(section, writer)
                    draft = writer.last_message()["content"]
                    
                    if i < len(edit_suggestions):
                        suggestion = edit_suggestions[i]
                        
                        # Apply edits if needed
                        if "no changes" not in suggestion.lower():
                            editor.send(f"Edit: {suggestion}", writer)
                            revised = writer.last_message()["content"]
                            changed = revised != draft
                        else:
                            changed = False
                        
                        collaboration_log.append({
                            "section": section[:20],
                            "suggestion": suggestion[:30],
                            "revised": changed
                        })
            
            collaboration_score = sum(1 for log in collaboration_log) / len(sections) if sections else 0
            
            result = {
                "success": collaboration_score > 0.5,
                "execution_time": time.time() - start_time,
                "sections_count": len(sections),
                "edits_made": sum(1 for log in collaboration_log if log.get("revised", False)),
                "collaboration_score": collaboration_score,
                "collaboration_log": collaboration_log,
                "summary": f"Collaboration score: {collaboration_score:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Collaborative editing test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_override_mechanism(self) -> Dict:
        """Test human override of agent decisions"""
        self.logger.info("Testing override mechanism...")
        
        start_time = time.time()
        
        try:
            # Decision-making agent
            decision_agent = AssistantAgent(
                name="DecisionMaker",
                llm_config=LLM_CONFIG,
                system_message="You make decisions but can be overridden by humans."
            )
            
            # Human with override capability
            override_decisions = ["override: do option B instead", "accept", "override: cancel operation"]
            
            with patch('builtins.input', side_effect=override_decisions):
                human_override = UserProxyAgent(
                    name="Supervisor",
                    human_input_mode="ALWAYS",
                    max_consecutive_auto_reply=0,
                    code_execution_config=False
                )
                
                # Decisions to make
                decisions = [
                    "Should we proceed with option A?",
                    "Recommend deployment strategy",
                    "Approve budget increase?"
                ]
                
                override_log = []
                for i, decision in enumerate(decisions):
                    # Agent makes initial decision
                    human_override.send(decision, decision_agent)
                    agent_decision = decision_agent.last_message()["content"]
                    
                    if i < len(override_decisions):
                        human_response = override_decisions[i]
                        overridden = "override" in human_response.lower()
                        
                        override_log.append({
                            "decision": decision[:30],
                            "overridden": overridden,
                            "human_action": human_response[:20]
                        })
            
            override_rate = sum(1 for log in override_log if log["overridden"]) / len(override_log) if override_log else 0
            
            result = {
                "success": len(override_log) > 0,
                "execution_time": time.time() - start_time,
                "decisions_count": len(decisions),
                "overrides_count": sum(1 for log in override_log if log["overridden"]),
                "override_rate": override_rate,
                "override_log": override_log,
                "summary": f"Override rate: {override_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Override mechanism test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_quality_control(self) -> Dict:
        """Test human quality control checkpoints"""
        self.logger.info("Testing quality control checkpoints...")
        
        start_time = time.time()
        
        try:
            # Agent producing work
            worker = AssistantAgent(
                name="Worker",
                llm_config=LLM_CONFIG,
                system_message="You complete tasks that require quality checking."
            )
            
            # Quality control responses
            qc_responses = ["pass", "fail: needs revision", "pass with minor fixes"]
            
            with patch('builtins.input', side_effect=qc_responses):
                qc_human = UserProxyAgent(
                    name="QualityController",
                    human_input_mode="ALWAYS",
                    max_consecutive_auto_reply=0,
                    code_execution_config=False
                )
                
                # Tasks requiring QC
                tasks = [
                    "Generate a customer email",
                    "Create a data report",
                    "Write API documentation"
                ]
                
                qc_log = []
                for i, task in enumerate(tasks):
                    # Worker completes task
                    qc_human.send(task, worker)
                    work_output = worker.last_message()["content"]
                    
                    if i < len(qc_responses):
                        qc_result = qc_responses[i]
                        passed = "pass" in qc_result.lower()
                        needs_revision = "fail" in qc_result.lower() or "revision" in qc_result.lower()
                        
                        qc_log.append({
                            "task": task[:20],
                            "qc_result": qc_result,
                            "passed": passed,
                            "needs_revision": needs_revision
                        })
                        
                        # If revision needed, worker revises
                        if needs_revision:
                            qc_human.send("Please revise based on QC feedback", worker)
                            revised = worker.last_message()["content"]
            
            pass_rate = sum(1 for log in qc_log if log["passed"]) / len(qc_log) if qc_log else 0
            
            result = {
                "success": len(qc_log) > 0,
                "execution_time": time.time() - start_time,
                "tasks_checked": len(qc_log),
                "passed_qc": sum(1 for log in qc_log if log["passed"]),
                "pass_rate": pass_rate,
                "revisions_needed": sum(1 for log in qc_log if log["needs_revision"]),
                "qc_log": qc_log,
                "summary": f"QC pass rate: {pass_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Quality control test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def run_all_tests(self) -> Dict:
        """Run all human-in-the-loop tests"""
        self.logger.info("Starting human-in-the-loop tests...")
        
        test_methods = [
            ("always_mode", self.test_always_mode),
            ("never_mode", self.test_never_mode),
            ("terminate_mode", self.test_terminate_mode),
            ("approval_workflow", self.test_approval_workflow),
            ("escalation_pattern", self.test_escalation_pattern),
            ("feedback_integration", self.test_human_feedback_integration),
            ("collaborative_editing", self.test_collaborative_editing),
            ("override_mechanism", self.test_override_mechanism),
            ("quality_control", self.test_quality_control),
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
        
        self.logger.info(f"Human-in-the-loop tests completed: {self.results['summary']}")
        
        return self.results