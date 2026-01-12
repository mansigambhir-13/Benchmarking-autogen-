# AutoGen Agent API Documentation

## Base URL
```
https://your-api-id.execute-api.region.amazonaws.com/stage
```

## Authentication
- **Method:** API Key (optional)
- **Header:** `X-API-Key: your-api-key`

## Endpoints

### POST /agent
Execute AutoGen agent actions

#### Request
```http
POST /agent
Content-Type: application/json

{
  "action": "string",
  "parameters": {
    // Action-specific parameters
  }
}
```

#### Response
```http
200 OK
Content-Type: application/json

{
  "success": true,
  "action": "string",
  "result": {
    // Action-specific results
  }
}
```

## Available Actions

### 1. health_check
Check if the Lambda function is healthy

**Request:**
```json
{
  "action": "health_check"
}
```

**Response:**
```json
{
  "success": true,
  "action": "health_check",
  "result": {
    "status": "healthy",
    "version": "1.0.0"
  }
}
```

### 2. get_capabilities
Get list of available capabilities

**Request:**
```json
{
  "action": "get_capabilities"
}
```

**Response:**
```json
{
  "success": true,
  "action": "get_capabilities",
  "result": {
    "capabilities": [
      "Basic conversations",
      "Code writing and execution",
      "Tool usage",
      "Group chat collaboration",
      "Reflection patterns",
      "ReAct reasoning",
      "Sequential workflows",
      "Advanced reasoning"
    ],
    "limitations": [
      "15-minute maximum execution time",
      "No Docker support",
      "Limited to /tmp filesystem"
    ],
    "configuration": {
      "model": "gpt-4",
      "work_dir": "/tmp/autogen_workspace",
      "max_execution_time": 120
    }
  }
}
```

### 3. demo_basic_conversation
Have a basic conversation with the agent

**Request:**
```json
{
  "action": "demo_basic_conversation",
  "parameters": {
    "message": "Explain quantum computing in simple terms"
  }
}
```

**Response:**
```json
{
  "success": true,
  "action": "demo_basic_conversation",
  "result": [
    {
      "role": "user",
      "content": "Explain quantum computing in simple terms"
    },
    {
      "role": "assistant",
      "content": "Quantum computing uses quantum bits (qubits)..."
    }
  ]
}
```

### 4. demo_code_execution
Generate and execute code

**Request:**
```json
{
  "action": "demo_code_execution",
  "parameters": {
    "task": "Write a function to check if a number is prime"
  }
}
```

**Response:**
```json
{
  "success": true,
  "action": "demo_code_execution",
  "result": {
    "code": "def is_prime(n):\n    ...",
    "output": "Testing with 17: True",
    "execution_success": true
  }
}
```

### 5. demo_tool_usage
Demonstrate tool usage capabilities

**Request:**
```json
{
  "action": "demo_tool_usage"
}
```

**Response:**
```json
{
  "success": true,
  "action": "demo_tool_usage",
  "result": {
    "tool_demonstrations": [
      {
        "tool": "calculator",
        "input": "(10 * 5) + (20 / 4)",
        "output": "55"
      },
      {
        "tool": "file_operations",
        "action": "write",
        "result": "File saved to /tmp/calc_result.txt"
      }
    ]
  }
}
```

### 6. demo_group_chat
Multi-agent collaboration

**Request:**
```json
{
  "action": "demo_group_chat",
  "parameters": {
    "topic": "Design a REST API for a todo app"
  }
}
```

**Response:**
```json
{
  "success": true,
  "action": "demo_group_chat",
  "result": {
    "agents_involved": ["Planner", "CodeWriter", "Critic"],
    "conversation": [...]
  }
}
```

### 7. demo_reflection_pattern
Agent self-reflection and improvement

**Request:**
```json
{
  "action": "demo_reflection_pattern",
  "parameters": {
    "task": "Write a haiku about coding"
  }
}
```

**Response:**
```json
{
  "success": true,
  "action": "demo_reflection_pattern",
  "result": {
    "initial": "Code flows like water...",
    "critique": "The syllable count needs adjustment...",
    "improved": "Bugs hide in shadows..."
  }
}
```

### 8. demo_react_pattern
Reasoning + Acting pattern

**Request:**
```json
{
  "action": "demo_react_pattern",
  "parameters": {
    "question": "What is the square root of 144?"
  }
}
```

**Response:**
```json
{
  "success": true,
  "action": "demo_react_pattern",
  "result": {
    "thought": "I need to calculate the square root",
    "action": "calculator",
    "result": "12"
  }
}
```

### 9. demo_sequential_chat
Sequential task execution

**Request:**
```json
{
  "action": "demo_sequential_chat"
}
```

**Response:**
```json
{
  "success": true,
  "action": "demo_sequential_chat",
  "result": {
    "sequential_steps": [
      {
        "step": "planning",
        "output": "Data pipeline plan..."
      },
      {
        "step": "implementation",
        "output": "Python code..."
      }
    ]
  }
}
```

### 10. demo_advanced_reasoning
Complex multi-step reasoning

**Request:**
```json
{
  "action": "demo_advanced_reasoning"
}
```

**Response:**
```json
{
  "success": true,
  "action": "demo_advanced_reasoning",
  "result": {
    "problem": "Calculate 20% of 150, then add 15",
    "steps": [
      "20% of 150 = 30",
      "30 + 15 = 45"
    ],
    "answer": "45"
  }
}
```

## Error Responses

### 400 Bad Request
```json
{
  "success": false,
  "error": "Invalid action specified",
  "available_actions": ["health_check", "get_capabilities", ...]
}
```

### 500 Internal Server Error
```json
{
  "success": false,
  "error": "Internal server error",
  "type": "Exception"
}
```

### 503 Service Unavailable
```json
{
  "success": false,
  "error": "Insufficient time remaining for execution"
}
```

## Rate Limits
- **Default:** 50 requests per second
- **Burst:** 100 requests
- **Concurrent Executions:** 10

## Examples

### cURL
```bash
# Health check
curl -X POST https://api.example.com/agent \
  -H "Content-Type: application/json" \
  -d '{"action":"health_check"}'

# Basic conversation
curl -X POST https://api.example.com/agent \
  -H "Content-Type: application/json" \
  -d '{
    "action": "demo_basic_conversation",
    "parameters": {
      "message": "Hello, how are you?"
    }
  }'
```

### Python
```python
import requests

url = "https://api.example.com/agent"
headers = {"Content-Type": "application/json"}

# Get capabilities
payload = {"action": "get_capabilities"}
response = requests.post(url, json=payload, headers=headers)
print(response.json())

# Code execution
payload = {
    "action": "demo_code_execution",
    "parameters": {
        "task": "Write a sorting algorithm"
    }
}
response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

### JavaScript
```javascript
// Using fetch
const apiUrl = 'https://api.example.com/agent';

// Health check
fetch(apiUrl, {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({action: 'health_check'})
})
.then(response => response.json())
.then(data => console.log(data));

// Basic conversation
fetch(apiUrl, {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    action: 'demo_basic_conversation',
    parameters: {
      message: 'What is serverless computing?'
    }
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

## SDKs

### Python SDK (Example)
```python
class AutoGenAgentClient:
    def __init__(self, api_url, api_key=None):
        self.api_url = api_url
        self.headers = {"Content-Type": "application/json"}
        if api_key:
            self.headers["X-API-Key"] = api_key
    
    def execute_action(self, action, parameters=None):
        payload = {"action": action}
        if parameters:
            payload["parameters"] = parameters
        
        response = requests.post(
            self.api_url,
            json=payload,
            headers=self.headers
        )
        return response.json()
    
    def chat(self, message):
        return self.execute_action(
            "demo_basic_conversation",
            {"message": message}
        )
    
    def execute_code(self, task):
        return self.execute_action(
            "demo_code_execution",
            {"task": task}
        )

# Usage
client = AutoGenAgentClient("https://api.example.com/agent")
result = client.chat("Hello!")
print(result)
```

## Webhooks (Future)
Planned support for async operations with webhook callbacks:

```json
{
  "action": "async_task",
  "parameters": {
    "task": "Complex analysis",
    "webhook_url": "https://your-server.com/callback"
  }
}
```

## Versioning
- Current Version: v1
- Version Header: `X-API-Version: 1`
- Backwards compatibility maintained for 6 months

## Support
- GitHub Issues: [your-repo-url]
- Email: support@example.com
- Documentation: https://docs.example.com