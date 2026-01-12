# AutoGen Lambda Handler

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![AWS Lambda](https://img.shields.io/badge/AWS-Lambda-orange.svg)](https://aws.amazon.com/lambda/)
[![AutoGen](https://img.shields.io/badge/AutoGen-0.2.25-green.svg)](https://microsoft.github.io/autogen/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-ready AWS Lambda handler for deploying Microsoft AutoGen multi-agent systems in a serverless environment. This project enables scalable, cost-effective AI agent orchestration with automatic scaling and pay-per-use pricing.

## 🚀 Features

- **Multi-Agent Collaboration**: Deploy AutoGen agents (Assistant, UserProxy, CodeWriter, Critic, Planner, Researcher) on AWS Lambda
- **Serverless Architecture**: Automatic scaling, zero server management, pay-per-use pricing
- **Code Execution**: Sandboxed Python code execution within Lambda constraints
- **Tool Integration**: Built-in tools for calculator, file operations, and data analysis
- **Multiple Conversation Patterns**: Group chat, reflection, ReAct, sequential workflows
- **Production Ready**: Includes monitoring, error handling, and comprehensive documentation
- **Easy Deployment**: SAM template and deployment scripts for quick setup

## 📋 Table of Contents

- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Reference](#api-reference)
- [Deployment](#deployment)
- [Testing](#testing)
- [Monitoring](#monitoring)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## 🏗️ Architecture

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│ API Gateway │────▶│   Lambda    │────▶│   OpenAI     │
│   (REST)    │     │  Function   │     │     API      │
└─────────────┘     └─────────────┘     └──────────────┘
                           │
                    ┌─────────────┐
                    │   Lambda    │
                    │    Layer    │
                    │(Dependencies)│
                    └─────────────┘
```

### Components

- **API Gateway**: RESTful API endpoint for agent interactions
- **Lambda Function**: Main handler with AutoGen agent orchestration
- **Lambda Layer**: Dependencies packaged separately for optimization
- **CloudWatch**: Logging and monitoring
- **OpenAI API**: LLM backend for agent conversations

## 🚀 Quick Start

### Prerequisites

- AWS CLI configured with appropriate credentials
- Python 3.11
- Docker (for SAM deployment)
- OpenAI API key

### 1. Clone the Repository

```bash
git clone https://github.com/mansigambhir-13/Lambda-handler-.git
cd Lambda-handler-
```

### 2. Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

Create a `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
TEMPERATURE=0.7
MAX_EXECUTION_TIME=120
```

### 4. Test Locally

```bash
# Test the lambda handler
python lambda_handler.py

# Test the main agent
python main_agent_lambda.py
```

### 5. Deploy to AWS

```bash
# Using SAM (Recommended)
sam build --template template.yaml
sam deploy --guided

# Or using deployment script
chmod +x deloy_lambda.sh
./deloy_lambda.sh
```

## 📦 Installation

### Local Development Setup

```bash
# Clone repository
git clone https://github.com/mansigambhir-13/Lambda-handler-.git
cd Lambda-handler-

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest boto3 black pylint
```

### AWS Lambda Deployment

See [deployment.md](deployment.md) for detailed deployment instructions.

## ⚙️ Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | Your OpenAI API key |
| `OPENAI_MODEL` | No | `gpt-4` | Model to use (gpt-4, gpt-3.5-turbo) |
| `TEMPERATURE` | No | `0.7` | LLM temperature (0.0-1.0) |
| `MAX_EXECUTION_TIME` | No | `120` | Max seconds before timeout warning |

### Lambda Configuration

**Recommended Settings:**
- **Memory**: 3008 MB (maximum for better performance)
- **Timeout**: 900 seconds (15 minutes maximum)
- **Concurrent Executions**: 10 (adjust based on needs)
- **Runtime**: Python 3.11

## 💻 Usage

### Basic Usage

#### Python

```python
import requests

api_url = "https://your-api-id.execute-api.region.amazonaws.com/dev/agent"

# Health check
response = requests.post(api_url, json={"action": "health_check"})
print(response.json())

# Basic conversation
response = requests.post(api_url, json={
    "action": "demo_basic_conversation",
    "parameters": {
        "message": "Explain serverless computing"
    }
})
print(response.json())
```

#### cURL

```bash
# Health check
curl -X POST https://your-api-id.execute-api.region.amazonaws.com/dev/agent \
  -H "Content-Type: application/json" \
  -d '{"action":"health_check"}'

# Code execution
curl -X POST https://your-api-id.execute-api.region.amazonaws.com/dev/agent \
  -H "Content-Type: application/json" \
  -d '{
    "action": "demo_code_execution",
    "parameters": {
      "task": "Write a function to calculate fibonacci"
    }
  }'
```

### Available Actions

1. **`health_check`** - Check Lambda function health
2. **`get_capabilities`** - Get list of available capabilities
3. **`demo_basic_conversation`** - Basic conversation with agent
4. **`demo_code_execution`** - Generate and execute code
5. **`demo_tool_usage`** - Demonstrate tool usage
6. **`demo_group_chat`** - Multi-agent collaboration
7. **`demo_reflection_pattern`** - Agent self-reflection
8. **`demo_react_pattern`** - Reasoning + Acting pattern
9. **`demo_sequential_chat`** - Sequential task execution
10. **`demo_advanced_reasoning`** - Complex multi-step reasoning

See [Api_document.md](Api_document.md) for detailed API documentation.

## 📚 API Reference

### Request Format

```json
{
  "action": "string",
  "parameters": {
    // Action-specific parameters
  }
}
```

### Response Format

```json
{
  "statusCode": 200,
  "headers": {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*"
  },
  "body": {
    "action": "string",
    "result": {
      // Action-specific results
    }
  }
}
```

### Example Requests

#### Health Check

```json
{
  "action": "health_check"
}
```

#### Basic Conversation

```json
{
  "action": "demo_basic_conversation",
  "parameters": {
    "message": "Explain quantum computing in simple terms"
  }
}
```

#### Code Execution

```json
{
  "action": "demo_code_execution",
  "parameters": {
    "task": "Write a function to check if a number is prime"
  }
}
```

For complete API documentation, see [Api_document.md](Api_document.md).

## 🚢 Deployment

### Method 1: Using SAM (Recommended)

```bash
# Build
sam build --template template.yaml

# Deploy
sam deploy --guided

# Follow prompts:
# - Stack Name: autogen-agent-stack
# - AWS Region: us-east-1
# - Parameter OpenAIApiKey: your-api-key
# - Confirm changes: y
```

### Method 2: Using Deployment Script

```bash
chmod +x deloy_lambda.sh
./deloy_lambda.sh
```

### Method 3: Manual AWS Console Deployment

1. Create Lambda Layer with dependencies
2. Create Lambda Function (Python 3.11, 3008 MB, 15 min timeout)
3. Configure environment variables
4. Attach layer to function
5. Create API Gateway REST API
6. Deploy to stage

See [deployment.md](deployment.md) for detailed instructions.

## 🧪 Testing

### Local Testing

```bash
# Test lambda handler
python lambda_handler.py

# Test main agent
python main_agent_lambda.py

# Run test suite
python test_lambda.py
```

### Lambda Testing

```bash
# Using AWS CLI
aws lambda invoke \
  --function-name autogen-agent \
  --payload '{"action":"health_check"}' \
  response.json

# Using test script
python test_deployed_lambda.py
```

### Test Payloads

See [test_lambda.py](test_lambda.py) for comprehensive test examples.

## 📊 Monitoring

### CloudWatch Metrics

Key metrics to monitor:
- **Invocations**: Total function calls
- **Duration**: Execution time
- **Errors**: Function errors
- **Throttles**: Rate limit hits
- **Concurrent Executions**: Active instances

### View Logs

```bash
aws logs tail /aws/lambda/autogen-agent --follow
```

### Set Up Alarms

```bash
# Error rate alarm
aws cloudwatch put-metric-alarm \
  --alarm-name autogen-agent-errors \
  --alarm-description "Alert on function errors" \
  --metric-name Errors \
  --namespace AWS/Lambda \
  --statistic Sum \
  --period 300 \
  --threshold 5 \
  --comparison-operator GreaterThanThreshold \
  --dimensions Name=FunctionName,Value=autogen-agent
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Timeout Errors
**Problem**: Function times out before completion  
**Solution**: 
- Reduce `max_turns` in agent conversations
- Optimize prompts for conciseness
- Increase Lambda timeout (max 15 minutes)

#### 2. Memory Errors
**Problem**: Out of memory errors  
**Solution**:
- Increase Lambda memory to 3008 MB
- Clear `/tmp` directory between invocations
- Reduce batch sizes in processing

#### 3. Package Size Too Large
**Problem**: Deployment package exceeds limits  
**Solution**:
- Use Lambda Layers for dependencies
- Remove unnecessary files
- Use container images for packages > 250MB

#### 4. Cold Start Latency
**Problem**: First invocation is slow  
**Solution**:
- Enable provisioned concurrency
- Implement warming (scheduled invocations)
- Optimize import statements

#### 5. OpenAI API Errors
**Problem**: API key invalid or rate limits  
**Solution**:
- Verify API key in environment variables
- Implement retry logic with exponential backoff
- Monitor OpenAI usage and limits

### Debug Commands

```bash
# View function configuration
aws lambda get-function-configuration --function-name autogen-agent

# View recent logs
aws logs filter-log-events \
  --log-group-name /aws/lambda/autogen-agent \
  --start-time $(date -u -d '5 minutes ago' +%s)000

# Test invocation with logs
aws lambda invoke \
  --function-name autogen-agent \
  --log-type Tail \
  --payload '{"action":"health_check"}' \
  response.json \
  --query 'LogResult' --output text | base64 -d
```

## 🎯 Features in Detail

### Multi-Agent System

The system includes several specialized agents:

- **PrimaryAssistant**: Main conversational agent
- **CodeWriter**: Specialized in code generation
- **Critic**: Provides feedback and reviews
- **Planner**: Breaks down complex tasks
- **Researcher**: Gathers and synthesizes information
- **UserProxy**: Handles user interactions

### Conversation Patterns

1. **Basic Conversation**: Simple Q&A with agents
2. **Code Execution**: Generate and execute Python code
3. **Group Chat**: Multi-agent collaboration
4. **Reflection Pattern**: Self-improvement through critique
5. **ReAct Pattern**: Reasoning + Acting for problem-solving
6. **Sequential Chat**: Step-by-step task execution
7. **Advanced Reasoning**: Complex multi-step reasoning

### Tools

Built-in tools available to agents:

- **Calculator**: Basic arithmetic operations
- **File Operations**: Read/write/list files in `/tmp`
- **Data Analysis**: Statistical operations on numerical data

## 📈 Performance Optimization

### Cost Optimization

- **Right-size Memory**: Monitor actual usage and adjust
- **Optimize Execution Time**: Cache responses, minimize interactions
- **Use Reserved Capacity**: For predictable workloads
- **Implement Caching**: Cache OpenAI responses for similar queries

### Performance Tips

- Use `gpt-3.5-turbo` for faster, cheaper responses when appropriate
- Reduce `max_turns` for shorter conversations
- Enable provisioned concurrency to reduce cold starts
- Monitor and optimize memory usage

## 🔐 Security

### Best Practices

- Store API keys in AWS Secrets Manager or Parameter Store
- Enable API Gateway authentication (API Key or Cognito)
- Implement rate limiting
- Use IAM roles with least privilege
- Enable CloudWatch logging and monitoring
- Validate and sanitize all inputs

### IAM Permissions

The Lambda function requires:
- CloudWatch Logs (create log groups, write logs)
- VPC access (if using VPC)
- Secrets Manager (if storing API keys there)

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guide
- Add tests for new features
- Update documentation
- Ensure all tests pass

## 📝 Project Structure

```
.
├── lambda_handler.py          # Main Lambda handler
├── main_agent_lambda.py       # Full AutoGen agent implementation
├── requirements.txt           # Python dependencies
├── template.yaml              # SAM deployment template
├── deployment.md              # Deployment guide
├── Api_document.md           # API documentation
├── test_lambda.py            # Test suite
├── test_deployed_lambda.py   # Deployment testing
├── deloy_lambda.sh          # Deployment script
├── settings.json             # Configuration file
└── README.md                 # This file
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Microsoft AutoGen](https://microsoft.github.io/autogen/) - Multi-agent conversation framework
- [OpenAI](https://openai.com/) - Language models
- [AWS Lambda](https://aws.amazon.com/lambda/) - Serverless compute

## 📞 Support

- **GitHub Issues**: [Create an issue](https://github.com/mansigambhir-13/Lambda-handler-/issues)
- **Documentation**: See [deployment.md](deployment.md) and [Api_document.md](Api_document.md)
- **AutoGen Docs**: https://microsoft.github.io/autogen/
- **AWS Lambda Docs**: https://docs.aws.amazon.com/lambda/

## 🗺️ Roadmap

- [ ] Support for additional LLM providers (Anthropic, Cohere)
- [ ] WebSocket support for real-time interactions
- [ ] Database integration for conversation persistence
- [ ] Enhanced tool library
- [ ] Multi-region deployment support
- [ ] CI/CD pipeline automation
- [ ] Performance benchmarking suite
- [ ] Advanced monitoring dashboard

## ⭐ Star History

If you find this project useful, please consider giving it a star!

---

**Made with ❤️ for the serverless AI community**
