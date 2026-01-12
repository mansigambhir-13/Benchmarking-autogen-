"""
Group Chat Scenarios for AutoGen Testing
Tests group chat dynamics and speaker selection patterns
"""

import time
import random
from typing import Dict, List, Any
import autogen
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

from config import LLM_CONFIG, CODE_EXEC_CONFIG
from utils.logger import setup_logger


class Tester:
    """Group chat scenario tester"""
    
    def __init__(self):
        self.logger = setup_logger("GroupChatTester")
        self.results = {"tests": {}}
    
    def test_basic_group_chat(self) -> Dict:
        """Test basic group chat with multiple agents"""
        self.logger.info("Testing basic group chat...")
        
        start_time = time.time()
        
        try:
            # Create diverse agents
            agents = [
                UserProxyAgent(
                    name="User",
                    human_input_mode="NEVER",
                    max_consecutive_auto_reply=2,
                    code_execution_config=False,
                ),
                AssistantAgent(
                    name="Assistant",
                    llm_config=LLM_CONFIG,
                    system_message="You are a helpful assistant."
                ),
                AssistantAgent(
                    name="Expert",
                    llm_config=LLM_CONFIG,
                    system_message="You are a subject matter expert."
                ),
                AssistantAgent(
                    name="Critic",
                    llm_config=LLM_CONFIG,
                    system_message="You are a critical reviewer."
                ),
            ]
            
            # Create group chat
            group_chat = GroupChat(
                agents=agents,
                messages=[],
                max_round=5,
                speaker_selection_method="auto"
            )
            
            manager = GroupChatManager(
                groupchat=group_chat,
                llm_config=LLM_CONFIG
            )
            
            # Start conversation
            agents[0].initiate_chat(
                manager,
                message="Let's discuss the best programming language for beginners."
            )
            
            # Analyze conversation
            message_count = len(group_chat.messages)
            unique_speakers = len(set(msg.get("name", "") for msg in group_chat.messages))
            
            success = message_count >= 3 and unique_speakers >= 2
            
            result = {
                "success": success,
                "execution_time": time.time() - start_time,
                "total_messages": message_count,
                "unique_speakers": unique_speakers,
                "agents_count": len(agents),
                "summary": f"{unique_speakers}/{len(agents)} agents participated"
            }
            
        except Exception as e:
            self.logger.error(f"Basic group chat failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_speaker_selection_methods(self) -> Dict:
        """Test different speaker selection methods"""
        self.logger.info("Testing speaker selection methods...")
        
        start_time = time.time()
        results = {}
        
        # Test different selection methods
        methods = ["auto", "manual", "round_robin", "random"]
        
        for method in methods:
            try:
                agents = [
                    UserProxyAgent(
                        name="Moderator",
                        human_input_mode="NEVER",
                        max_consecutive_auto_reply=1,
                        code_execution_config=False,
                    ),
                    AssistantAgent(
                        name=f"Agent1",
                        llm_config=LLM_CONFIG,
                        system_message="You are Agent 1."
                    ),
                    AssistantAgent(
                        name=f"Agent2",
                        llm_config=LLM_CONFIG,
                        system_message="You are Agent 2."
                    ),
                ]
                
                group_chat = GroupChat(
                    agents=agents,
                    messages=[],
                    max_round=4,
                    speaker_selection_method=method
                )
                
                manager = GroupChatManager(
                    groupchat=group_chat,
                    llm_config=LLM_CONFIG
                )
                
                # For manual mode, provide speaker selection function
                if method == "manual":
                    def select_speaker(agents, messages):
                        # Simple rotation for testing
                        if len(messages) % 2 == 0:
                            return agents[1]
                        return agents[2]
                    group_chat.speaker_selection_method = select_speaker
                
                agents[0].initiate_chat(
                    manager,
                    message=f"Testing {method} selection. Each agent introduce yourself."
                )
                
                # Analyze speaker pattern
                speakers = [msg.get("name", "") for msg in group_chat.messages]
                unique_pattern = len(set(speakers)) > 1
                
                results[method] = {
                    "success": True,
                    "message_count": len(group_chat.messages),
                    "unique_speakers": len(set(speakers)),
                    "pattern_valid": unique_pattern
                }
                
            except Exception as e:
                self.logger.error(f"Selection method {method} failed: {str(e)}")
                results[method] = {
                    "success": False,
                    "error": str(e)[:50]
                }
        
        # Overall success if most methods work
        successful_methods = sum(1 for r in results.values() if r.get("success", False))
        
        return {
            "success": successful_methods >= 2,
            "execution_time": time.time() - start_time,
            "methods_tested": len(methods),
            "successful_methods": successful_methods,
            "details": results,
            "summary": f"{successful_methods}/{len(methods)} selection methods working"
        }
    
    def test_max_rounds_enforcement(self) -> Dict:
        """Test max rounds limit in group chat"""
        self.logger.info("Testing max rounds enforcement...")
        
        start_time = time.time()
        max_rounds = 3
        
        try:
            agents = [
                UserProxyAgent(
                    name="User",
                    human_input_mode="NEVER",
                    max_consecutive_auto_reply=10,  # Higher than max_rounds
                    code_execution_config=False,
                ),
                AssistantAgent(
                    name="Talker1",
                    llm_config=LLM_CONFIG,
                    system_message="You love to talk. Always ask follow-up questions."
                ),
                AssistantAgent(
                    name="Talker2",
                    llm_config=LLM_CONFIG,
                    system_message="You also love to talk. Always respond with questions."
                ),
            ]
            
            group_chat = GroupChat(
                agents=agents,
                messages=[],
                max_round=max_rounds,
                speaker_selection_method="round_robin"
            )
            
            manager = GroupChatManager(
                groupchat=group_chat,
                llm_config=LLM_CONFIG
            )
            
            agents[0].initiate_chat(
                manager,
                message="Start a conversation that could go on forever."
            )
            
            # Check if rounds were limited
            actual_rounds = len(group_chat.messages)
            limit_enforced = actual_rounds <= max_rounds * len(agents)
            
            result = {
                "success": limit_enforced,
                "execution_time": time.time() - start_time,
                "max_rounds_set": max_rounds,
                "actual_messages": actual_rounds,
                "limit_enforced": limit_enforced,
                "summary": f"Limited to {actual_rounds} messages (max: {max_rounds * len(agents)})"
            }
            
        except Exception as e:
            self.logger.error(f"Max rounds test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_dynamic_agent_addition(self) -> Dict:
        """Test adding agents dynamically to group chat"""
        self.logger.info("Testing dynamic agent addition...")
        
        start_time = time.time()
        
        try:
            # Start with minimal agents
            initial_agents = [
                UserProxyAgent(
                    name="Coordinator",
                    human_input_mode="NEVER",
                    max_consecutive_auto_reply=2,
                    code_execution_config=False,
                ),
                AssistantAgent(
                    name="InitialAgent",
                    llm_config=LLM_CONFIG,
                    system_message="You are the initial agent."
                ),
            ]
            
            group_chat = GroupChat(
                agents=initial_agents,
                messages=[],
                max_round=6,
                speaker_selection_method="auto"
            )
            
            manager = GroupChatManager(
                groupchat=group_chat,
                llm_config=LLM_CONFIG
            )
            
            # Start conversation
            initial_agents[0].initiate_chat(
                manager,
                message="Let's start with just us."
            )
            
            initial_message_count = len(group_chat.messages)
            
            # Add new agent dynamically
            new_agent = AssistantAgent(
                name="NewAgent",
                llm_config=LLM_CONFIG,
                system_message="You are a newly added agent. Introduce yourself."
            )
            
            # Add to group chat
            group_chat.agents.append(new_agent)
            
            # Continue conversation with new agent
            initial_agents[0].send(
                "A new agent has joined. NewAgent, please introduce yourself.",
                manager
            )
            
            # Check if new agent participated
            final_messages = group_chat.messages
            new_agent_participated = any(
                msg.get("name") == "NewAgent" for msg in final_messages[initial_message_count:]
            )
            
            result = {
                "success": new_agent_participated,
                "execution_time": time.time() - start_time,
                "initial_agents": len(initial_agents),
                "final_agents": len(group_chat.agents),
                "new_agent_participated": new_agent_participated,
                "summary": "Dynamic addition successful" if new_agent_participated else "New agent didn't participate"
            }
            
        except Exception as e:
            self.logger.error(f"Dynamic addition test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_role_based_discussion(self) -> Dict:
        """Test role-based discussion in group chat"""
        self.logger.info("Testing role-based discussion...")
        
        start_time = time.time()
        
        try:
            # Create agents with specific roles
            agents = [
                UserProxyAgent(
                    name="ProjectManager",
                    human_input_mode="NEVER",
                    max_consecutive_auto_reply=1,
                    code_execution_config=False,
                ),
                AssistantAgent(
                    name="Designer",
                    llm_config=LLM_CONFIG,
                    system_message="You are a UI/UX designer. Focus on user experience and visual design."
                ),
                AssistantAgent(
                    name="Developer",
                    llm_config=LLM_CONFIG,
                    system_message="You are a software developer. Focus on technical implementation."
                ),
                AssistantAgent(
                    name="QA",
                    llm_config=LLM_CONFIG,
                    system_message="You are a QA engineer. Focus on testing and quality assurance."
                ),
            ]
            
            group_chat = GroupChat(
                agents=agents,
                messages=[],
                max_round=6,
                speaker_selection_method="auto"
            )
            
            manager = GroupChatManager(
                groupchat=group_chat,
                llm_config=LLM_CONFIG
            )
            
            # Start role-based discussion
            agents[0].initiate_chat(
                manager,
                message="Team, we need to design a new mobile app feature. Designer, start with your ideas."
            )
            
            # Analyze role adherence
            messages = group_chat.messages
            role_keywords = {
                "Designer": ["design", "user", "interface", "experience", "visual"],
                "Developer": ["code", "implement", "technical", "api", "database"],
                "QA": ["test", "quality", "bug", "verify", "validation"]
            }
            
            role_adherence_scores = {}
            for role, keywords in role_keywords.items():
                role_messages = [msg for msg in messages if msg.get("name") == role]
                if role_messages:
                    adherence = sum(
                        any(keyword in msg["content"].lower() for keyword in keywords)
                        for msg in role_messages
                    ) / len(role_messages)
                    role_adherence_scores[role] = adherence
            
            avg_adherence = sum(role_adherence_scores.values()) / len(role_adherence_scores) if role_adherence_scores else 0
            
            result = {
                "success": avg_adherence > 0.5,
                "execution_time": time.time() - start_time,
                "roles_count": len(agents),
                "messages_count": len(messages),
                "avg_role_adherence": avg_adherence,
                "role_scores": role_adherence_scores,
                "summary": f"Role adherence: {avg_adherence:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Role-based discussion failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_consensus_in_group(self) -> Dict:
        """Test consensus building in group chat"""
        self.logger.info("Testing consensus building in group...")
        
        start_time = time.time()
        
        try:
            agents = [
                UserProxyAgent(
                    name="Facilitator",
                    human_input_mode="NEVER",
                    max_consecutive_auto_reply=2,
                    code_execution_config=False,
                ),
                AssistantAgent(
                    name="Advocate1",
                    llm_config=LLM_CONFIG,
                    system_message="You advocate for option A. Be persuasive but open to discussion."
                ),
                AssistantAgent(
                    name="Advocate2",
                    llm_config=LLM_CONFIG,
                    system_message="You advocate for option B. Be persuasive but open to discussion."
                ),
                AssistantAgent(
                    name="Mediator",
                    llm_config=LLM_CONFIG,
                    system_message="You are a mediator. Help the group reach consensus."
                ),
            ]
            
            group_chat = GroupChat(
                agents=agents,
                messages=[],
                max_round=8,
                speaker_selection_method="auto"
            )
            
            manager = GroupChatManager(
                groupchat=group_chat,
                llm_config=LLM_CONFIG
            )
            
            agents[0].initiate_chat(
                manager,
                message="Team, we need to decide: Should we prioritize feature A or feature B? Let's discuss and reach consensus."
            )
            
            # Check for consensus indicators
            messages = group_chat.messages
            consensus_keywords = ["agree", "consensus", "settled", "decided", "conclusion", "unanimous"]
            
            consensus_reached = any(
                any(keyword in msg["content"].lower() for keyword in consensus_keywords)
                for msg in messages[-3:]  # Check last few messages
            )
            
            result = {
                "success": consensus_reached,
                "execution_time": time.time() - start_time,
                "messages_count": len(messages),
                "consensus_reached": consensus_reached,
                "summary": "Consensus reached" if consensus_reached else "No clear consensus"
            }
            
        except Exception as e:
            self.logger.error(f"Consensus test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_silent_agent_handling(self) -> Dict:
        """Test handling of agents that don't respond"""
        self.logger.info("Testing silent agent handling...")
        
        start_time = time.time()
        
        try:
            # Create mix of responsive and "silent" agents
            agents = [
                UserProxyAgent(
                    name="Moderator",
                    human_input_mode="NEVER",
                    max_consecutive_auto_reply=1,
                    code_execution_config=False,
                ),
                AssistantAgent(
                    name="ActiveAgent",
                    llm_config=LLM_CONFIG,
                    system_message="You are an active participant. Always respond."
                ),
                AssistantAgent(
                    name="SilentAgent",
                    llm_config=LLM_CONFIG,
                    max_consecutive_auto_reply=0,  # Won't auto-reply
                    system_message="You rarely speak."
                ),
                AssistantAgent(
                    name="BackupAgent",
                    llm_config=LLM_CONFIG,
                    system_message="You step in when others don't respond."
                ),
            ]
            
            group_chat = GroupChat(
                agents=agents,
                messages=[],
                max_round=5,
                speaker_selection_method="round_robin"
            )
            
            manager = GroupChatManager(
                groupchat=group_chat,
                llm_config=LLM_CONFIG
            )
            
            agents[0].initiate_chat(
                manager,
                message="Let's have a discussion. Everyone should participate."
            )
            
            # Check conversation flow despite silent agent
            messages = group_chat.messages
            conversation_continued = len(messages) >= 3
            
            # Check speaker diversity
            speakers = [msg.get("name", "") for msg in messages]
            unique_speakers = len(set(speakers))
            
            result = {
                "success": conversation_continued,
                "execution_time": time.time() - start_time,
                "total_messages": len(messages),
                "unique_speakers": unique_speakers,
                "silent_agent_handled": conversation_continued,
                "summary": "Handled silent agent gracefully" if conversation_continued else "Conversation stalled"
            }
            
        except Exception as e:
            self.logger.error(f"Silent agent test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def run_all_tests(self) -> Dict:
        """Run all group chat tests"""
        self.logger.info("Starting group chat tests...")
        
        test_methods = [
            ("basic_group_chat", self.test_basic_group_chat),
            ("speaker_selection", self.test_speaker_selection_methods),
            ("max_rounds", self.test_max_rounds_enforcement),
            ("dynamic_agents", self.test_dynamic_agent_addition),
            ("role_based", self.test_role_based_discussion),
            ("consensus", self.test_consensus_in_group),
            ("silent_agent", self.test_silent_agent_handling),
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
        
        self.logger.info(f"Group chat tests completed: {self.results['summary']}")
        
        return self.results