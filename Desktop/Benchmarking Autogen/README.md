# AutoGen Benchmarking Suite

A comprehensive benchmarking and testing suite for Microsoft AutoGen, designed to evaluate various multi-agent conversation scenarios, code execution capabilities, and agent interaction patterns.

## Overview

This project provides a structured testing framework for AutoGen, covering six major testing categories:

1. **Code Execution** - Tests code generation, execution, error handling, and sandboxing
2. **Group Chat** - Evaluates group chat dynamics and speaker selection patterns
3. **Human-in-the-Loop** - Tests human interaction modes, approval workflows, and intervention patterns
4. **Memory & Context Management** - Assesses conversation memory, context preservation, and state management
5. **Nested Conversations** - Tests hierarchical conversations, sub-tasks, delegation, and conversation branching
6. **Tool Usage** - Evaluates function calling, tool integration, API usage, and custom tool creation

## Project Structure

```
.
├── code_execution.py              # Code execution scenarios
├── group_chat.py                  # Group chat scenarios
├── human_loop.py                  # Human-in-the-loop scenarios
├── memory_context_management.py   # Memory and context management scenarios
├── nested_conversation.py         # Nested conversation scenarios
├── tool_usage.py                  # Tool usage scenarios
├── config.py                      # Configuration file (required)
├── utils/                         # Utility modules (required)
│   └── logger.py                  # Logging utilities
└── README.md                      # This file
```

## Features

### Code Execution Tests
- Simple code generation
- Code execution and verification
- Error handling and recovery
- File operations
- Package imports
- Data processing
- Recursive functions
- Timeout handling

### Group Chat Tests
- Basic group chat with multiple agents
- Speaker selection methods (auto, manual, round-robin, random)
- Max rounds enforcement
- Dynamic agent addition
- Role-based discussions
- Consensus building
- Silent agent handling

### Human-in-the-Loop Tests
- Human input modes (ALWAYS, NEVER, TERMINATE)
- Approval workflows
- Escalation patterns
- Human feedback integration
- Collaborative editing
- Override mechanisms
- Quality control checkpoints

### Memory & Context Management Tests
- Context retention across turns
- Conversation summarization
- Context window management
- Memory search and retrieval
- State persistence
- Context switching
- Memory optimization
- Episodic memory

### Nested Conversation Tests
- Simple and deep nesting
- Parallel nested branches
- Conversation merging
- Conditional branching
- Recursive conversations
- Conversation isolation
- State passing between levels

### Tool Usage Tests
- Function calling
- Tool chaining
- Custom tool creation
- API integration
- Tool error handling
- Parallel tool execution
- Fallback mechanisms
- Tool composition

## Prerequisites

- Python 3.8 or higher
- AutoGen library
- LLM API access (OpenAI, Azure OpenAI, or compatible)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd "Benchmarking Autogen"
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install pyautogen
# Or install from requirements.txt if available
pip install -r requirements.txt
```

4. Set up configuration:
   - Create `config.py` with your LLM configuration
   - Ensure `utils/logger.py` exists for logging functionality

## Configuration

Create a `config.py` file in the root directory with your LLM configuration:

```python
LLM_CONFIG = {
    "model": "gpt-4",  # or your preferred model
    "api_key": "your-api-key",
    "api_type": "open_ai",  # or "azure"
    "api_base": "https://api.openai.com/v1",  # or your Azure endpoint
    # Add other configuration as needed
}

CODE_EXEC_CONFIG = {
    "work_dir": "./workspace",
    "use_docker": False,
    "timeout": 300,
}
```

## Usage

### Running Individual Test Suites

Each test file contains a `Tester` class with a `run_all_tests()` method:

```python
from code_execution import Tester

tester = Tester()
results = tester.run_all_tests()
print(results)
```

### Running All Tests

You can create a main script to run all test suites:

```python
from code_execution import Tester as CodeExecutionTester
from group_chat import Tester as GroupChatTester
from human_loop import Tester as HumanLoopTester
from memory_context_management import Tester as MemoryTester
from nested_conversation import Tester as NestedTester
from tool_usage import Tester as ToolUsageTester

testers = [
    CodeExecutionTester(),
    GroupChatTester(),
    HumanLoopTester(),
    MemoryTester(),
    NestedTester(),
    ToolUsageTester(),
]

all_results = {}
for tester in testers:
    category = tester.__class__.__name__.replace("Tester", "").lower()
    all_results[category] = tester.run_all_tests()
    print(f"\n{category} tests completed")
```

## Test Results

Each test returns a dictionary with:
- `success`: Boolean indicating if the test passed
- `execution_time`: Time taken to execute the test
- `summary`: Brief summary of test results
- Additional test-specific metrics

The `run_all_tests()` method returns:
- `tests`: Dictionary of individual test results
- `success_rate`: Overall success rate
- `summary`: Summary of all tests

## Requirements

This project requires:
- `pyautogen` - Microsoft AutoGen library
- Python standard library modules (time, json, tempfile, etc.)

Create a `requirements.txt` file:
```
pyautogen>=0.2.0
```

## Notes

- Tests are designed to work with AutoGen's agent framework
- Some tests may require API keys and incur costs
- Tests use simulated/mock inputs where appropriate to avoid requiring actual human interaction
- Execution times may vary based on API response times

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

[Specify your license here]

## Acknowledgments

- Microsoft AutoGen team for the excellent framework
- OpenAI and Azure OpenAI for LLM APIs

## Contact

[Your contact information]
