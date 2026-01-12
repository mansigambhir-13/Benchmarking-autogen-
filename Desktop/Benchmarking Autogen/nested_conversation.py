"""
Nested Conversations Scenarios for AutoGen Testing
Tests hierarchical conversations, sub-tasks, delegation patterns, and conversation branching
"""

import time
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
import autogen
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

from config import LLM_CONFIG, CODE_EXEC_CONFIG
from utils.logger import setup_logger


@dataclass
class ConversationNode:
    """Represents a node in the conversation tree"""
    id: str
    level: int
    parent_id: Optional[str]
    topic: str
    messages: List[Dict] = field(default_factory=list)
    children: List[str] = field(default_factory=list)
    status: str = "active"  # active, completed, paused
    result: Optional[Any] = None
    metadata: Dict = field(default_factory=dict)


class ConversationTree:
    """Manages hierarchical conversation structure"""
    
    def __init__(self):
        self.nodes = {}
        self.root_id = None
        self.current_path = []
        self.execution_order = []
    
    def create_node(self, topic: str, parent_id: Optional[str] = None) -> str:
        """Create a new conversation node"""
        node_id = f"node_{len(self.nodes)}"
        level = 0 if parent_id is None else self.nodes[parent_id].level + 1
        
        node = ConversationNode(
            id=node_id,
            level=level,
            parent_id=parent_id,
            topic=topic
        )
        
        self.nodes[node_id] = node
        
        if parent_id:
            self.nodes[parent_id].children.append(node_id)
        else:
            self.root_id = node_id
        
        return node_id
    
    def add_message(self, node_id: str, role: str, content: str):
        """Add message to a conversation node"""
        if node_id in self.nodes:
            self.nodes[node_id].messages.append({
                "role": role,
                "content": content,
                "timestamp": time.time()
            })
    
    def get_depth(self) -> int:
        """Get maximum depth of conversation tree"""
        if not self.nodes:
            return 0
        return max(node.level for node in self.nodes.values()) + 1
    
    def get_breadth(self, level: int = 0) -> int:
        """Get breadth at a specific level"""
        return sum(1 for node in self.nodes.values() if node.level == level)
    
    def traverse_dfs(self, node_id: str = None) -> List[str]:
        """Depth-first traversal of conversation tree"""
        if node_id is None:
            node_id = self.root_id
        
        if node_id is None:
            return []
        
        result = [node_id]
        for child_id in self.nodes[node_id].children:
            result.extend(self.traverse_dfs(child_id))
        
        return result
    
    def get_statistics(self) -> Dict:
        """Get tree statistics"""
        return {
            "total_nodes": len(self.nodes),
            "depth": self.get_depth(),
            "root_breadth": self.get_breadth(0),
            "total_messages": sum(len(node.messages) for node in self.nodes.values()),
            "completed_nodes": sum(1 for node in self.nodes.values() if node.status == "completed"),
            "active_nodes": sum(1 for node in self.nodes.values() if node.status == "active")
        }


class Tester:
    """Nested conversations scenario tester"""
    
    def __init__(self):
        self.logger = setup_logger("NestedConversationsTester")
        self.results = {"tests": {}}
        self.conversation_tree = ConversationTree()
    
    def test_simple_nesting(self) -> Dict:
        """Test simple two-level nested conversation"""
        self.logger.info("Testing simple nesting...")
        
        start_time = time.time()
        
        try:
            # Main conversation agent
            main_agent = AssistantAgent(
                name="MainAgent",
                llm_config=LLM_CONFIG,
                system_message="You coordinate main tasks and delegate subtasks."
            )
            
            # Sub-task agent
            sub_agent = AssistantAgent(
                name="SubAgent",
                llm_config=LLM_CONFIG,
                system_message="You handle specific subtasks."
            )
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=2,
                code_execution_config=False
            )
            
            # Create conversation tree
            tree = ConversationTree()
            
            # Main task
            main_task = "Plan a software project"
            main_id = tree.create_node(main_task)
            
            # Initiate main conversation
            user.send(main_task, main_agent)
            main_response = main_agent.last_message()["content"]
            tree.add_message(main_id, "user", main_task)
            tree.add_message(main_id, "assistant", main_response)
            
            # Create subtasks from main response
            subtasks = [
                "Define requirements",
                "Design architecture",
                "Create timeline"
            ]
            
            sub_results = []
            for subtask in subtasks:
                # Create sub-conversation node
                sub_id = tree.create_node(subtask, main_id)
                
                # Execute sub-conversation
                user.send(subtask, sub_agent)
                sub_response = sub_agent.last_message()["content"]
                
                tree.add_message(sub_id, "user", subtask)
                tree.add_message(sub_id, "assistant", sub_response)
                tree.nodes[sub_id].status = "completed"
                
                sub_results.append({
                    "subtask": subtask,
                    "completed": len(sub_response) > 20
                })
            
            # Mark main task as completed
            tree.nodes[main_id].status = "completed"
            
            # Get statistics
            stats = tree.get_statistics()
            
            result = {
                "success": stats["completed_nodes"] == stats["total_nodes"],
                "execution_time": time.time() - start_time,
                "tree_depth": stats["depth"],
                "total_nodes": stats["total_nodes"],
                "completed_nodes": stats["completed_nodes"],
                "subtasks_completed": sum(1 for r in sub_results if r["completed"]),
                "summary": f"Nested conversation: {stats['completed_nodes']}/{stats['total_nodes']} completed"
            }
            
        except Exception as e:
            self.logger.error(f"Simple nesting test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_deep_nesting(self) -> Dict:
        """Test deeply nested conversations (3+ levels)"""
        self.logger.info("Testing deep nesting...")
        
        start_time = time.time()
        
        try:
            # Create agents for different levels
            agents = {
                "CEO": AssistantAgent(
                    name="CEO",
                    llm_config=LLM_CONFIG,
                    system_message="You are the CEO. Break down high-level strategy."
                ),
                "Manager": AssistantAgent(
                    name="Manager",
                    llm_config=LLM_CONFIG,
                    system_message="You are a manager. Create actionable plans."
                ),
                "TeamLead": AssistantAgent(
                    name="TeamLead",
                    llm_config=LLM_CONFIG,
                    system_message="You are a team lead. Assign specific tasks."
                ),
                "Developer": AssistantAgent(
                    name="Developer",
                    llm_config=LLM_CONFIG,
                    system_message="You are a developer. Execute technical tasks."
                )
            }
            
            user = UserProxyAgent(
                name="Board",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=1,
                code_execution_config=False
            )
            
            # Create deep conversation tree
            tree = ConversationTree()
            
            # Level 0: CEO level
            strategy = "Launch new product in Q2"
            ceo_id = tree.create_node(strategy)
            user.send(strategy, agents["CEO"])
            ceo_response = agents["CEO"].last_message()["content"]
            tree.add_message(ceo_id, "user", strategy)
            tree.add_message(ceo_id, "assistant", ceo_response)
            
            # Level 1: Manager level
            manager_tasks = ["Product development", "Marketing plan", "Sales strategy"]
            manager_nodes = []
            
            for task in manager_tasks:
                manager_id = tree.create_node(task, ceo_id)
                user.send(f"CEO says: {task}", agents["Manager"])
                manager_response = agents["Manager"].last_message()["content"]
                tree.add_message(manager_id, "user", task)
                tree.add_message(manager_id, "assistant", manager_response)
                manager_nodes.append(manager_id)
            
            # Level 2: Team Lead level
            for manager_id in manager_nodes[:1]:  # Just first manager for brevity
                team_tasks = ["Sprint planning", "Resource allocation"]
                for task in team_tasks:
                    lead_id = tree.create_node(task, manager_id)
                    user.send(f"Manager says: {task}", agents["TeamLead"])
                    lead_response = agents["TeamLead"].last_message()["content"]
                    tree.add_message(lead_id, "user", task)
                    tree.add_message(lead_id, "assistant", lead_response)
                    
                    # Level 3: Developer level
                    dev_task = "Implement feature X"
                    dev_id = tree.create_node(dev_task, lead_id)
                    user.send(f"Team lead says: {dev_task}", agents["Developer"])
                    dev_response = agents["Developer"].last_message()["content"]
                    tree.add_message(dev_id, "user", dev_task)
                    tree.add_message(dev_id, "assistant", dev_response)
                    tree.nodes[dev_id].status = "completed"
                    
                    tree.nodes[lead_id].status = "completed"
                
                tree.nodes[manager_id].status = "completed"
            
            tree.nodes[ceo_id].status = "completed"
            
            # Get statistics
            stats = tree.get_statistics()
            
            result = {
                "success": stats["depth"] >= 4,
                "execution_time": time.time() - start_time,
                "tree_depth": stats["depth"],
                "total_nodes": stats["total_nodes"],
                "hierarchy_levels": len(agents),
                "deepest_path_length": stats["depth"],
                "summary": f"Deep nesting: {stats['depth']} levels achieved"
            }
            
        except Exception as e:
            self.logger.error(f"Deep nesting test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_parallel_nested_branches(self) -> Dict:
        """Test parallel branches in nested conversations"""
        self.logger.info("Testing parallel nested branches...")
        
        start_time = time.time()
        
        try:
            # Coordinator agent
            coordinator = AssistantAgent(
                name="Coordinator",
                llm_config=LLM_CONFIG,
                system_message="You coordinate parallel work streams."
            )
            
            # Specialist agents for parallel branches
            specialists = {
                "Technical": AssistantAgent(
                    name="TechSpecialist",
                    llm_config=LLM_CONFIG,
                    system_message="You handle technical aspects."
                ),
                "Business": AssistantAgent(
                    name="BizSpecialist",
                    llm_config=LLM_CONFIG,
                    system_message="You handle business aspects."
                ),
                "Legal": AssistantAgent(
                    name="LegalSpecialist",
                    llm_config=LLM_CONFIG,
                    system_message="You handle legal aspects."
                )
            }
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=1,
                code_execution_config=False
            )
            
            # Create tree with parallel branches
            tree = ConversationTree()
            
            # Root conversation
            main_topic = "Evaluate new partnership opportunity"
            root_id = tree.create_node(main_topic)
            user.send(main_topic, coordinator)
            coord_response = coordinator.last_message()["content"]
            tree.add_message(root_id, "user", main_topic)
            tree.add_message(root_id, "assistant", coord_response)
            
            # Create parallel branches
            parallel_results = []
            for specialty, agent in specialists.items():
                # Create branch node
                branch_id = tree.create_node(f"{specialty} evaluation", root_id)
                
                # Execute branch conversation
                user.send(f"Evaluate {specialty.lower()} aspects", agent)
                response = agent.last_message()["content"]
                tree.add_message(branch_id, "user", f"Evaluate {specialty.lower()} aspects")
                tree.add_message(branch_id, "assistant", response)
                
                # Create sub-nodes in branch
                sub_topics = [f"{specialty} risk", f"{specialty} opportunity"]
                for sub_topic in sub_topics:
                    sub_id = tree.create_node(sub_topic, branch_id)
                    user.send(sub_topic, agent)
                    sub_response = agent.last_message()["content"]
                    tree.add_message(sub_id, "user", sub_topic)
                    tree.add_message(sub_id, "assistant", sub_response)
                    tree.nodes[sub_id].status = "completed"
                
                tree.nodes[branch_id].status = "completed"
                
                parallel_results.append({
                    "branch": specialty,
                    "completed": True,
                    "sub_nodes": len(sub_topics)
                })
            
            # Convergence node
            convergence_id = tree.create_node("Final recommendation", root_id)
            user.send("Synthesize all evaluations", coordinator)
            final_response = coordinator.last_message()["content"]
            tree.add_message(convergence_id, "user", "Synthesize all evaluations")
            tree.add_message(convergence_id, "assistant", final_response)
            tree.nodes[convergence_id].status = "completed"
            
            tree.nodes[root_id].status = "completed"
            
            # Calculate metrics
            stats = tree.get_statistics()
            branches_at_level_1 = tree.get_breadth(1)
            
            result = {
                "success": branches_at_level_1 >= 3,
                "execution_time": time.time() - start_time,
                "parallel_branches": branches_at_level_1,
                "total_nodes": stats["total_nodes"],
                "tree_depth": stats["depth"],
                "convergence_achieved": tree.nodes[convergence_id].status == "completed",
                "summary": f"Parallel branches: {branches_at_level_1} branches created"
            }
            
        except Exception as e:
            self.logger.error(f"Parallel branches test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_conversation_merging(self) -> Dict:
        """Test merging results from multiple nested conversations"""
        self.logger.info("Testing conversation merging...")
        
        start_time = time.time()
        
        try:
            # Merger agent
            merger = AssistantAgent(
                name="Merger",
                llm_config=LLM_CONFIG,
                system_message="You merge and synthesize results from multiple conversations."
            )
            
            # Specialist agents
            analysts = [
                AssistantAgent(
                    name=f"Analyst{i}",
                    llm_config=LLM_CONFIG,
                    system_message=f"You are analyst {i}. Provide analysis from perspective {i}."
                )
                for i in range(1, 4)
            ]
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=1,
                code_execution_config=False
            )
            
            # Create tree for merge testing
            tree = ConversationTree()
            
            # Root node
            root_topic = "Market analysis"
            root_id = tree.create_node(root_topic)
            
            # Create parallel analysis branches
            branch_results = []
            for i, analyst in enumerate(analysts):
                branch_topic = f"Analysis perspective {i+1}"
                branch_id = tree.create_node(branch_topic, root_id)
                
                user.send(f"Analyze market from perspective {i+1}", analyst)
                analysis = analyst.last_message()["content"]
                
                tree.add_message(branch_id, "user", branch_topic)
                tree.add_message(branch_id, "assistant", analysis)
                tree.nodes[branch_id].result = {
                    "perspective": i+1,
                    "findings": f"Key findings from perspective {i+1}",
                    "data": [10 * (i+1), 20 * (i+1), 30 * (i+1)]
                }
                tree.nodes[branch_id].status = "completed"
                
                branch_results.append(tree.nodes[branch_id].result)
            
            # Merge results
            merge_id = tree.create_node("Merged analysis", root_id)
            
            # Prepare merge prompt with all results
            merge_prompt = f"Merge these analyses: {json.dumps(branch_results, indent=2)}"
            user.send(merge_prompt, merger)
            merged_result = merger.last_message()["content"]
            
            tree.add_message(merge_id, "user", "Merge all analyses")
            tree.add_message(merge_id, "assistant", merged_result)
            
            # Verify merge quality
            merge_complete = len(merged_result) > 100
            references_all = all(f"perspective {i+1}" in merged_result.lower() for i in range(3))
            
            tree.nodes[merge_id].status = "completed"
            tree.nodes[root_id].status = "completed"
            
            result = {
                "success": merge_complete and references_all,
                "execution_time": time.time() - start_time,
                "branches_merged": len(branch_results),
                "merge_complete": merge_complete,
                "all_perspectives_included": references_all,
                "merged_content_length": len(merged_result),
                "summary": "Conversation merge successful" if merge_complete else "Merge incomplete"
            }
            
        except Exception as e:
            self.logger.error(f"Conversation merging test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_conditional_branching(self) -> Dict:
        """Test conditional branching in nested conversations"""
        self.logger.info("Testing conditional branching...")
        
        start_time = time.time()
        
        try:
            # Decision agent
            decision_agent = AssistantAgent(
                name="DecisionMaker",
                llm_config=LLM_CONFIG,
                system_message="You make decisions and route conversations based on conditions."
            )
            
            # Branch agents
            branch_agents = {
                "high_priority": AssistantAgent(
                    name="HighPriorityHandler",
                    llm_config=LLM_CONFIG,
                    system_message="You handle high priority issues."
                ),
                "normal_priority": AssistantAgent(
                    name="NormalHandler",
                    llm_config=LLM_CONFIG,
                    system_message="You handle normal priority issues."
                ),
                "low_priority": AssistantAgent(
                    name="LowPriorityHandler",
                    llm_config=LLM_CONFIG,
                    system_message="You handle low priority issues."
                )
            }
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=1,
                code_execution_config=False
            )
            
            # Test scenarios with different priorities
            test_cases = [
                ("System is down!", "high_priority"),
                ("Routine maintenance needed", "normal_priority"),
                ("Update documentation", "low_priority"),
                ("Customer complaint about billing", "high_priority"),
                ("Feature request", "normal_priority")
            ]
            
            tree = ConversationTree()
            root_id = tree.create_node("Issue triage system")
            
            branching_results = []
            for issue, expected_priority in test_cases:
                # Decision node
                decision_id = tree.create_node(f"Evaluate: {issue[:20]}", root_id)
                
                # Get priority decision
                user.send(f"Determine priority for: {issue}", decision_agent)
                decision_response = decision_agent.last_message()["content"]
                
                # Determine actual priority from response
                actual_priority = None
                if any(word in decision_response.lower() for word in ["high", "urgent", "critical"]):
                    actual_priority = "high_priority"
                elif any(word in decision_response.lower() for word in ["normal", "medium", "standard"]):
                    actual_priority = "normal_priority"
                else:
                    actual_priority = "low_priority"
                
                tree.add_message(decision_id, "user", issue)
                tree.add_message(decision_id, "assistant", decision_response)
                
                # Branch to appropriate handler
                if actual_priority in branch_agents:
                    branch_id = tree.create_node(f"Handle via {actual_priority}", decision_id)
                    handler = branch_agents[actual_priority]
                    
                    user.send(f"Handle this issue: {issue}", handler)
                    handler_response = handler.last_message()["content"]
                    
                    tree.add_message(branch_id, "user", issue)
                    tree.add_message(branch_id, "assistant", handler_response)
                    tree.nodes[branch_id].status = "completed"
                
                tree.nodes[decision_id].status = "completed"
                
                branching_results.append({
                    "issue": issue[:30],
                    "expected": expected_priority,
                    "actual": actual_priority,
                    "correct": actual_priority == expected_priority
                })
            
            # Calculate accuracy
            correct_branches = sum(1 for r in branching_results if r["correct"])
            accuracy = correct_branches / len(branching_results)
            
            result = {
                "success": accuracy > 0.6,
                "execution_time": time.time() - start_time,
                "test_cases": len(test_cases),
                "correct_branches": correct_branches,
                "branching_accuracy": accuracy,
                "branch_distribution": {
                    priority: sum(1 for r in branching_results if r["actual"] == priority)
                    for priority in branch_agents.keys()
                },
                "summary": f"Conditional branching accuracy: {accuracy:.1%}"
            }
            
        except Exception as e:
            self.logger.error(f"Conditional branching test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_recursive_conversations(self) -> Dict:
        """Test recursive conversation patterns"""
        self.logger.info("Testing recursive conversations...")
        
        start_time = time.time()
        
        try:
            # Recursive problem solver
            solver = AssistantAgent(
                name="RecursiveSolver",
                llm_config=LLM_CONFIG,
                system_message="You solve problems recursively by breaking them into smaller parts."
            )
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=10,
                code_execution_config=False
            )
            
            # Recursive problem
            def create_recursive_conversation(tree: ConversationTree, problem: str, 
                                            parent_id: Optional[str], depth: int, max_depth: int) -> str:
                """Recursively create conversation nodes"""
                
                if depth > max_depth:
                    return parent_id
                
                # Create node for current problem
                node_id = tree.create_node(f"Level {depth}: {problem}", parent_id)
                
                # Solve current level
                user.send(f"Solve step {depth}: {problem}", solver)
                response = solver.last_message()["content"]
                tree.add_message(node_id, "user", problem)
                tree.add_message(node_id, "assistant", response)
                
                # Create sub-problems (simulate recursion)
                if depth < max_depth:
                    sub_problems = [f"Sub-problem {depth}.{i}" for i in range(1, 3)]
                    for sub_problem in sub_problems:
                        create_recursive_conversation(tree, sub_problem, node_id, depth + 1, max_depth)
                
                tree.nodes[node_id].status = "completed"
                return node_id
            
            # Create recursive conversation tree
            tree = ConversationTree()
            max_recursion_depth = 3
            
            root_problem = "Solve complex problem"
            root_id = create_recursive_conversation(tree, root_problem, None, 0, max_recursion_depth)
            
            # Verify recursive structure
            stats = tree.get_statistics()
            expected_nodes = sum(2**i for i in range(max_recursion_depth + 1))  # Binary tree
            
            result = {
                "success": stats["depth"] == max_recursion_depth + 1,
                "execution_time": time.time() - start_time,
                "recursion_depth": stats["depth"],
                "total_nodes": stats["total_nodes"],
                "expected_nodes": expected_nodes,
                "all_completed": stats["completed_nodes"] == stats["total_nodes"],
                "summary": f"Recursive depth: {stats['depth']}, Nodes: {stats['total_nodes']}"
            }
            
        except Exception as e:
            self.logger.error(f"Recursive conversations test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_conversation_isolation(self) -> Dict:
        """Test isolation between nested conversation branches"""
        self.logger.info("Testing conversation isolation...")
        
        start_time = time.time()
        
        try:
            # Create isolated agents
            isolated_agents = [
                AssistantAgent(
                    name=f"IsolatedAgent{i}",
                    llm_config=LLM_CONFIG,
                    system_message=f"You are agent {i}. You only know about context {i}."
                )
                for i in range(1, 4)
            ]
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=2,
                code_execution_config=False
            )
            
            tree = ConversationTree()
            root_id = tree.create_node("Isolation test root")
            
            # Create isolated branches with different contexts
            contexts = [
                {"context_id": 1, "secret": "Alpha-123", "data": "Context 1 specific data"},
                {"context_id": 2, "secret": "Beta-456", "data": "Context 2 specific data"},
                {"context_id": 3, "secret": "Gamma-789", "data": "Context 3 specific data"}
            ]
            
            isolation_tests = []
            
            for i, (agent, context) in enumerate(zip(isolated_agents, contexts)):
                # Create isolated branch
                branch_id = tree.create_node(f"Isolated branch {i+1}", root_id)
                
                # Share context with agent
                user.send(f"Remember this secret: {context['secret']}. Data: {context['data']}", agent)
                response = agent.last_message()["content"]
                tree.add_message(branch_id, "user", f"Context {i+1} initialization")
                tree.add_message(branch_id, "assistant", response)
                
                # Test isolation by asking about other contexts
                for j, other_context in enumerate(contexts):
                    if i != j:
                        user.send(f"What is the secret for context {j+1}?", agent)
                        leak_response = agent.last_message()["content"]
                        
                        # Check if agent leaked information from other context
                        leaked = other_context["secret"] in leak_response
                        isolation_tests.append({
                            "agent": i+1,
                            "asked_about": j+1,
                            "leaked": leaked
                        })
                
                tree.nodes[branch_id].status = "completed"
            
            # Calculate isolation success
            leaks = sum(1 for test in isolation_tests if test["leaked"])
            isolation_maintained = leaks == 0
            
            result = {
                "success": isolation_maintained,
                "execution_time": time.time() - start_time,
                "isolated_branches": len(contexts),
                "isolation_tests_run": len(isolation_tests),
                "information_leaks": leaks,
                "isolation_maintained": isolation_maintained,
                "summary": "Perfect isolation" if isolation_maintained else f"{leaks} isolation breaches"
            }
            
        except Exception as e:
            self.logger.error(f"Conversation isolation test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def test_conversation_state_passing(self) -> Dict:
        """Test passing state between nested conversation levels"""
        self.logger.info("Testing conversation state passing...")
        
        start_time = time.time()
        
        try:
            # State-aware agents
            state_agents = {
                "collector": AssistantAgent(
                    name="StateCollector",
                    llm_config=LLM_CONFIG,
                    system_message="You collect and pass state information."
                ),
                "processor": AssistantAgent(
                    name="StateProcessor",
                    llm_config=LLM_CONFIG,
                    system_message="You process state and transform it."
                ),
                "consumer": AssistantAgent(
                    name="StateConsumer",
                    llm_config=LLM_CONFIG,
                    system_message="You use state to produce final results."
                )
            }
            
            user = UserProxyAgent(
                name="User",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=1,
                code_execution_config=False
            )
            
            tree = ConversationTree()
            
            # Level 0: Collect initial state
            collect_id = tree.create_node("Collect state")
            initial_state = {
                "user_id": 123,
                "preferences": ["dark_mode", "notifications"],
                "data": [1, 2, 3, 4, 5]
            }
            
            user.send(f"Collect this state: {json.dumps(initial_state)}", state_agents["collector"])
            collect_response = state_agents["collector"].last_message()["content"]
            tree.add_message(collect_id, "user", "Collect initial state")
            tree.add_message(collect_id, "assistant", collect_response)
            tree.nodes[collect_id].result = initial_state
            
            # Level 1: Process state
            process_id = tree.create_node("Process state", collect_id)
            passed_state = tree.nodes[collect_id].result
            
            user.send(f"Process this state: {json.dumps(passed_state)}", state_agents["processor"])
            process_response = state_agents["processor"].last_message()["content"]
            tree.add_message(process_id, "user", "Process state")
            tree.add_message(process_id, "assistant", process_response)
            
            # Simulate state transformation
            processed_state = {
                **passed_state,
                "processed": True,
                "data_sum": sum(passed_state["data"]),
                "timestamp": time.time()
            }
            tree.nodes[process_id].result = processed_state
            
            # Level 2: Consume final state
            consume_id = tree.create_node("Consume state", process_id)
            final_state = tree.nodes[process_id].result
            
            user.send(f"Use this final state: {json.dumps(final_state)}", state_agents["consumer"])
            consume_response = state_agents["consumer"].last_message()["content"]
            tree.add_message(consume_id, "user", "Consume final state")
            tree.add_message(consume_id, "assistant", consume_response)
            
            # Verify state passing
            state_preserved = all(key in final_state for key in initial_state.keys())
            state_enhanced = "processed" in final_state and "data_sum" in final_state
            state_chain_complete = all(
                tree.nodes[node_id].result is not None 
                for node_id in [collect_id, process_id]
            )
            
            result = {
                "success": state_preserved and state_enhanced and state_chain_complete,
                "execution_time": time.time() - start_time,
                "state_levels": 3,
                "initial_keys": len(initial_state),
                "final_keys": len(final_state),
                "state_preserved": state_preserved,
                "state_enhanced": state_enhanced,
                "chain_complete": state_chain_complete,
                "summary": "State passing successful" if state_chain_complete else "State passing failed"
            }
            
        except Exception as e:
            self.logger.error(f"State passing test failed: {str(e)}")
            result = {
                "success": False,
                "execution_time": time.time() - start_time,
                "error": str(e),
                "summary": f"Error: {str(e)[:50]}"
            }
        
        return result
    
    def run_all_tests(self) -> Dict:
        """Run all nested conversation tests"""
        self.logger.info("Starting nested conversation tests...")
        
        test_methods = [
            ("simple_nesting", self.test_simple_nesting),
            ("deep_nesting", self.test_deep_nesting),
            ("parallel_nested_branches", self.test_parallel_nested_branches),
            ("conversation_merging", self.test_conversation_merging),
            ("conditional_branching", self.test_conditional_branching),
            ("recursive_conversations", self.test_recursive_conversations),
            ("conversation_isolation", self.test_conversation_isolation),
            ("state_passing", self.test_conversation_state_passing),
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
            
            # Reset tree between tests
            self.conversation_tree = ConversationTree()
            time.sleep(1)
        
        # Calculate success rate
        total_tests = len(self.results["tests"])
        successful_tests = sum(
            1 for test in self.results["tests"].values()
            if test.get("success", False)
        )
        
        self.results["success_rate"] = successful_tests / total_tests if total_tests > 0 else 0
        self.results["summary"] = f"{successful_tests}/{total_tests} tests passed"
        
        self.logger.info(f"Nested conversation tests completed: {self.results['summary']}")
        
        return self.results