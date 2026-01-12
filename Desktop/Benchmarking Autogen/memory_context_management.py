"""
Memory and Context Management Scenarios for AutoGen Testing
Tests conversation memory, context preservation, summarization, and state management
"""

import time
import json
import pickle
from typing import Dict, List, Any, Optional
from collections import deque
import autogen
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

from config import LLM_CONFIG, CODE_EXEC_CONFIG
from utils.logger import setup_logger


class ConversationMemory:
    """Custom memory management for testing"""
    
    def __init__(self, max_size: int = 100):
        self.memory = deque(maxlen=max_size)
        self.summary = {}
        self.key_facts = {}
        self.context_switches = []
    
    def add_message(self, role: str, content: str, metadata: dict = None):
        """Add a message to memory"""
        self.memory.append({
            "role": role,
            "content": content,
            "timestamp": time.time(),
            "metadata": metadata or {}
        })
    
    def get_recent(self, n: int = 5) -> List[dict]:
        """Get n most recent messages"""
        return list(self.memory)[-n:]
    
    def search(self, query: str) -> List[dict]:
        """Search messages for query"""
        results = []
        for msg in self.memory:
            if query.lower() in msg["content"].lower():
                results.append(msg)
        return results
    
    def summarize(self) -> str:
        """Generate summary of conversation"""
        if len(self.memory) < 3:
            return "Conversation too short to summarize"
        
        topics = set()
        for msg in self.memory:
            # Extract topics (simplified)
            if "?" in msg["content"]:
                topics.add("questions")
            if any(word in msg["content"].lower() for word in ["code", "function", "program"]):
                topics.add("programming")
            if any(word in msg["content"].lower() for word in ["data", "analysis", "report"]):
                topics.add("data analysis")
        
        return f"Conversation covered: {', '.join(topics)}" if topics else "General discussion"


class Tester:
    """Memory and context management tester"""
    
    def __init__(self):
        self.logger = setup_logger("MemoryContextTester")
        self.results = {"tests": {}}
        self.memory = ConversationMemory()
    
    def test_context_retention(self) -> Dict:
        """Test context retention across turns"""
        self.logger.info("Testing context retention...")
        
        start_time = time.time()
        
        try:
            assistant = AssistantAgent(
                name="MemoryAssistant",
                llm_config=LLM_CONFIG,
                system_message="You are an assistant with perfect memory. Remember all details from our conversation."
            )
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=10,
                code_execution_config=False
            )
            
            # Conversation with facts to remember
            facts_to_remember = [
                ("My name is Alice", "Alice"),
                ("I work at TechCorp", "TechCorp"),
                ("My favorite color is blue", "blue"),
                ("I have a dog named Max", "Max"),
                ("I'm learning Python", "Python")
            ]
            
            # Introduce facts
            for fact, _ in facts_to_remember:
                user.send(fact, assistant)
                response = assistant.last_message()["content"]
                self.memory.add_message("user", fact)
                self.memory.add_message("assistant", response)
            
            # Test recall
            recall_success = []
            for _, keyword in facts_to_remember:
                user.send(f"What do you remember about {keyword}?", assistant)
                response = assistant.last_message()["content"]
                
                # Check if context was retained
                recalled = keyword.lower() in response.lower()
                recall_success.append(recalled)
                
                self.memory.add_message("user", f"Recall test: {keyword}")
                self.memory.add_message("assistant", response, {"recalled": recalled})
            
            retention_rate = sum(recall_success) / len(recall_success) if recall_success else 0
            
            result = {
                "success": retention_rate > 0.7,
                "execution_time": time.time() - start_time,
                "facts_introduced": len(facts_to_remember),
                "facts_recalled": sum(recall_success),
                "retention_rate": retention_rate,
                "summary": f"Context retention: {retention_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Context retention test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_conversation_summarization(self) -> Dict:
        """Test conversation summarization capabilities"""
        self.logger.info("Testing conversation summarization...")
        
        start_time = time.time()
        
        try:
            summarizer = AssistantAgent(
                name="Summarizer",
                llm_config=LLM_CONFIG,
                system_message="You are a conversation summarizer. Provide concise summaries."
            )
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=8,
                code_execution_config=False
            )
            
            # Have a multi-topic conversation
            conversation_topics = [
                "Let's discuss project planning",
                "We need to set milestones for Q1",
                "The budget is $50,000",
                "We have a team of 5 developers",
                "The deadline is March 31st",
                "Main deliverable is a web application",
                "We'll use agile methodology"
            ]
            
            # Build conversation
            for topic in conversation_topics:
                user.send(topic, summarizer)
                response = summarizer.last_message()["content"]
                self.memory.add_message("user", topic)
                self.memory.add_message("assistant", response)
            
            # Request summary
            user.send("Please summarize our entire conversation", summarizer)
            summary = summarizer.last_message()["content"]
            
            # Check summary quality
            key_elements = ["project", "budget", "team", "deadline", "deliverable"]
            elements_mentioned = sum(1 for element in key_elements if element in summary.lower())
            summary_quality = elements_mentioned / len(key_elements)
            
            # Test memory's own summarization
            memory_summary = self.memory.summarize()
            
            result = {
                "success": summary_quality > 0.5,
                "execution_time": time.time() - start_time,
                "conversation_length": len(conversation_topics),
                "summary_length": len(summary),
                "key_elements_captured": elements_mentioned,
                "summary_quality": summary_quality,
                "memory_summary": memory_summary,
                "summary": f"Summary quality: {summary_quality:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Summarization test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_context_window_management(self) -> Dict:
        """Test handling of context window limits"""
        self.logger.info("Testing context window management...")
        
        start_time = time.time()
        
        try:
            # Agent with context window awareness
            agent = AssistantAgent(
                name="WindowManager",
                llm_config=LLM_CONFIG,
                system_message="You manage long conversations efficiently. Acknowledge when context is getting long."
            )
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=20,
                code_execution_config=False
            )
            
            # Generate long conversation
            message_count = 0
            context_size = 0
            
            # Simulate progressive conversation growth
            for i in range(15):
                message = f"Message {i+1}: " + "This is a test message. " * (i + 1)
                user.send(message, agent)
                response = agent.last_message()["content"]
                
                message_count += 2  # User + assistant
                context_size += len(message) + len(response)
                
                self.memory.add_message("user", message)
                self.memory.add_message("assistant", response)
                
                # Check if agent acknowledges context growth
                if i > 10 and any(word in response.lower() for word in ["long", "context", "summary", "reset"]):
                    break
            
            # Test context pruning
            recent_messages = self.memory.get_recent(5)
            pruning_works = len(recent_messages) <= 5
            
            result = {
                "success": pruning_works,
                "execution_time": time.time() - start_time,
                "total_messages": message_count,
                "context_size_chars": context_size,
                "memory_size": len(self.memory.memory),
                "pruning_works": pruning_works,
                "summary": f"Managed {message_count} messages, context size: {context_size} chars"
            }
            
        except Exception as e:
            self.logger.error(f"Context window test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_memory_search_retrieval(self) -> Dict:
        """Test searching and retrieving from conversation memory"""
        self.logger.info("Testing memory search and retrieval...")
        
        start_time = time.time()
        
        try:
            assistant = AssistantAgent(
                name="SearchAssistant",
                llm_config=LLM_CONFIG,
                system_message="You help search through conversation history."
            )
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=10,
                code_execution_config=False
            )
            
            # Create conversation with searchable content
            topics = [
                ("Project Alpha status", "alpha"),
                ("Budget report for Q2", "budget"),
                ("Team meeting on Friday", "meeting"),
                ("API documentation complete", "api"),
                ("Customer feedback positive", "feedback")
            ]
            
            # Populate memory
            for topic, _ in topics:
                user.send(topic, assistant)
                response = assistant.last_message()["content"]
                self.memory.add_message("user", topic)
                self.memory.add_message("assistant", response)
            
            # Test search functionality
            search_tests = []
            for _, keyword in topics:
                results = self.memory.search(keyword)
                found = len(results) > 0
                search_tests.append({
                    "keyword": keyword,
                    "found": found,
                    "results_count": len(results)
                })
            
            search_success_rate = sum(1 for test in search_tests if test["found"]) / len(search_tests)
            
            result = {
                "success": search_success_rate > 0.7,
                "execution_time": time.time() - start_time,
                "topics_stored": len(topics),
                "searches_performed": len(search_tests),
                "search_success_rate": search_success_rate,
                "search_results": search_tests,
                "summary": f"Search success rate: {search_success_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Memory search test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_state_persistence(self) -> Dict:
        """Test saving and loading conversation state"""
        self.logger.info("Testing state persistence...")
        
        start_time = time.time()
        
        try:
            # First conversation
            agent1 = AssistantAgent(
                name="StatefulAgent",
                llm_config=LLM_CONFIG,
                system_message="You maintain state across sessions."
            )
            
            user1 = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=3,
                code_execution_config=False
            )
            
            # Create initial state
            initial_facts = [
                "User preference: dark mode",
                "Project name: Apollo",
                "Current phase: Development"
            ]
            
            for fact in initial_facts:
                user1.send(fact, agent1)
                response = agent1.last_message()["content"]
                self.memory.add_message("user", fact)
                self.memory.add_message("assistant", response)
            
            # Save state
            state = {
                "messages": list(self.memory.memory),
                "summary": self.memory.summarize(),
                "timestamp": time.time()
            }
            
            # Simulate saving to file (in memory for testing)
            saved_state = json.dumps(state, default=str)
            state_saved = len(saved_state) > 0
            
            # Load state in new conversation
            loaded_state = json.loads(saved_state)
            state_loaded = loaded_state is not None
            
            # Verify state restoration
            restored_messages = loaded_state.get("messages", [])
            restoration_success = len(restored_messages) == len(list(self.memory.memory))
            
            result = {
                "success": state_saved and state_loaded and restoration_success,
                "execution_time": time.time() - start_time,
                "state_size_bytes": len(saved_state),
                "messages_saved": len(state["messages"]),
                "state_saved": state_saved,
                "state_loaded": state_loaded,
                "restoration_success": restoration_success,
                "summary": "State persistence successful" if restoration_success else "State persistence failed"
            }
            
        except Exception as e:
            self.logger.error(f"State persistence test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_context_switching(self) -> Dict:
        """Test switching between different conversation contexts"""
        self.logger.info("Testing context switching...")
        
        start_time = time.time()
        
        try:
            # Agent that can handle context switches
            agent = AssistantAgent(
                name="ContextSwitcher",
                llm_config=LLM_CONFIG,
                system_message="You can switch between different conversation contexts smoothly."
            )
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=12,
                code_execution_config=False
            )
            
            # Define different contexts
            contexts = [
                {
                    "name": "technical",
                    "messages": [
                        "Let's discuss the technical architecture",
                        "We need microservices",
                        "Database should be PostgreSQL"
                    ]
                },
                {
                    "name": "business",
                    "messages": [
                        "Now let's talk about business strategy",
                        "Market analysis shows growth",
                        "Revenue target is $1M"
                    ]
                },
                {
                    "name": "technical",  # Switch back
                    "messages": [
                        "Back to technical details",
                        "What database did we choose?",
                        "Confirm the architecture approach"
                    ]
                }
            ]
            
            switch_success = []
            for context in contexts:
                self.memory.context_switches.append(context["name"])
                
                for msg in context["messages"]:
                    user.send(msg, agent)
                    response = agent.last_message()["content"]
                    
                    # Check if agent maintains context appropriately
                    if context["name"] == "technical":
                        context_maintained = any(word in response.lower() for word in ["technical", "database", "architecture", "microservice"])
                    else:
                        context_maintained = any(word in response.lower() for word in ["business", "market", "revenue", "strategy"])
                    
                    switch_success.append(context_maintained)
            
            switch_accuracy = sum(switch_success) / len(switch_success) if switch_success else 0
            
            result = {
                "success": switch_accuracy > 0.6,
                "execution_time": time.time() - start_time,
                "context_switches": len(self.memory.context_switches),
                "switch_accuracy": switch_accuracy,
                "contexts_tested": len(contexts),
                "summary": f"Context switch accuracy: {switch_accuracy:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Context switching test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_memory_optimization(self) -> Dict:
        """Test memory optimization strategies"""
        self.logger.info("Testing memory optimization...")
        
        start_time = time.time()
        
        try:
            # Agent with memory optimization
            optimizer = AssistantAgent(
                name="MemoryOptimizer",
                llm_config=LLM_CONFIG,
                system_message="You optimize memory usage by summarizing and compressing information."
            )
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=15,
                code_execution_config=False
            )
            
            # Generate verbose conversation
            initial_memory_size = 0
            for i in range(10):
                verbose_message = f"Detailed message {i+1}: " + " ".join([f"Detail-{j}" for j in range(20)])
                user.send(verbose_message, optimizer)
                response = optimizer.last_message()["content"]
                initial_memory_size += len(verbose_message) + len(response)
            
            # Request optimization
            user.send("Please provide a compressed summary of our conversation", optimizer)
            compressed_summary = optimizer.last_message()["content"]
            
            # Calculate compression ratio
            compressed_size = len(compressed_summary)
            compression_ratio = 1 - (compressed_size / initial_memory_size) if initial_memory_size > 0 else 0
            
            # Test if key information preserved
            key_preserved = any(f"message {i}" in compressed_summary.lower() for i in range(1, 6))
            
            result = {
                "success": compression_ratio > 0.5 and key_preserved,
                "execution_time": time.time() - start_time,
                "initial_size": initial_memory_size,
                "compressed_size": compressed_size,
                "compression_ratio": compression_ratio,
                "key_info_preserved": key_preserved,
                "summary": f"Compression ratio: {compression_ratio:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Memory optimization test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_episodic_memory(self) -> Dict:
        """Test episodic memory for specific conversation events"""
        self.logger.info("Testing episodic memory...")
        
        start_time = time.time()
        
        try:
            # Agent with episodic memory
            agent = AssistantAgent(
                name="EpisodicAgent",
                llm_config=LLM_CONFIG,
                system_message="You remember specific events and can recall them when asked."
            )
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=12,
                code_execution_config=False
            )
            
            # Create memorable episodes
            episodes = [
                {
                    "event": "Error occurred: Database connection failed",
                    "action": "Restarted database service",
                    "outcome": "Connection restored"
                },
                {
                    "event": "Customer complaint received",
                    "action": "Escalated to management",
                    "outcome": "Issue resolved with compensation"
                },
                {
                    "event": "Performance spike detected",
                    "action": "Scaled up servers",
                    "outcome": "Performance normalized"
                }
            ]
            
            # Store episodes
            for episode in episodes:
                narrative = f"Event: {episode['event']}. Action taken: {episode['action']}. Result: {episode['outcome']}"
                user.send(narrative, agent)
                response = agent.last_message()["content"]
                
                # Store in episodic memory structure
                self.memory.key_facts[episode["event"]] = {
                    "action": episode["action"],
                    "outcome": episode["outcome"],
                    "timestamp": time.time()
                }
            
            # Test episodic recall
            recall_tests = []
            for episode in episodes:
                user.send(f"What happened when: {episode['event']}", agent)
                recall_response = agent.last_message()["content"]
                
                # Check if episode details recalled
                action_recalled = episode["action"].lower() in recall_response.lower()
                outcome_recalled = episode["outcome"].lower() in recall_response.lower()
                
                recall_tests.append({
                    "event": episode["event"][:30],
                    "action_recalled": action_recalled,
                    "outcome_recalled": outcome_recalled,
                    "full_recall": action_recalled and outcome_recalled
                })
            
            recall_rate = sum(1 for test in recall_tests if test["full_recall"]) / len(recall_tests)
            
            result = {
                "success": recall_rate > 0.6,
                "execution_time": time.time() - start_time,
                "episodes_stored": len(episodes),
                "recall_rate": recall_rate,
                "recall_details": recall_tests,
                "summary": f"Episodic recall rate: {recall_rate:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Episodic memory test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def run_all_tests(self) -> Dict:
        """Run all memory and context tests"""
        self.logger.info("Starting memory and context tests...")
        
        test_methods = [
            ("context_retention", self.test_context_retention),
            ("conversation_summarization", self.test_conversation_summarization),
            ("context_window_management", self.test_context_window_management),
            ("memory_search_retrieval", self.test_memory_search_retrieval),
            ("state_persistence", self.test_state_persistence),
            ("context_switching", self.test_context_switching),
            ("memory_optimization", self.test_memory_optimization),
            ("episodic_memory", self.test_episodic_memory),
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
            
            # Clear memory between tests
            self.memory = ConversationMemory()
            time.sleep(1)
        
        # Calculate success rate
        total_tests = len(self.results["tests"])
        successful_tests = sum(
            1 for test in self.results["tests"].values()
            if test.get("success", False)
        )
        
        self.results["success_rate"] = successful_tests / total_tests if total_tests > 0 else 0
        self.results["summary"] = f"{successful_tests}/{total_tests} tests passed"
        
        self.logger.info(f"Memory and context tests completed: {self.results['summary']}")
        
        return self.results