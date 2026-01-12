# AutoGen Agent Lambda Deployment Guide

## 📋 Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Deployment Methods](#deployment-methods)
4. [Configuration](#configuration)
5. [Testing](#testing)
6. [Monitoring](#monitoring)
7. [Troubleshooting](#troubleshooting)
8. [Cost Optimization](#cost-optimization)

## Overview

This guide covers deploying an AutoGen multi-agent system to AWS Lambda, enabling serverless AI agent orchestration with automatic scaling and pay-per-use pricing.

### Key Features
- **Multi-agent collaboration** with AutoGen framework
- **Serverless execution** on AWS Lambda
- **Code execution** capabilities (sandboxed)
- **Tool usage** (calculator, file operations, data analysis)
- **Various conversation patterns** (group chat, reflection, ReAct)

### Architecture
```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│ API Gateway │────▶│   Lambda    │────▶│   OpenAI     │
└─────────────┘     │  Function   │     │     API      │
                    └─────────────┘     └──────────────┘
                           │
                    ┌─────────────┐
                    │   Lambda    │
                    │    Layer    │
                    │(Dependencies)│
                    └─────────────┘
```

## Prerequisites

### Required Tools
- AWS CLI configured with appropriate credentials
- Python 3.11
- Docker (for SAM deployment)
- SAM CLI (optional, for easier deployment)
- OpenAI API key

### AWS Permissions
Ensure your AWS user/role has permissions for:
- Lambda (create, update, invoke functions)
- IAM (create roles and policies)
- CloudWatch (logs and metrics)
- API Gateway (create and manage APIs)
- S3 (upload deployment packages)

## Deployment Methods

### Method 1: Using SAM (Recommended)

1. **Install SAM CLI:**
```bash
# macOS/Linux
brew tap aws/tap
brew install aws-sam-cli

# Windows
# Download from: https://aws.amazon.com/serverless/sam/
```

2. **Build the application:**
```bash
# Navigate to project directory
cd autogen-lambda

# Build
sam build --template template.yaml
```

3. **Deploy:**
```bash
# First time deployment
sam deploy --guided

# Follow prompts:
# - Stack Name: autogen-agent-stack
# - AWS Region: us-east-1
# - Parameter OpenAIApiKey: your-api-key
# - Confirm changes: y
```

4. **Get the API endpoint:**
```bash
sam list endpoints --stack-name autogen-agent-stack
```

### Method 2: Using Deployment Script

1. **Make script executable:**
```bash
chmod +x deploy_lambda.sh
```

2. **Run deployment:**
```bash
./deploy_lambda.sh
```

3. **Follow manual steps output by script**

### Method 3: Manual AWS Console Deployment

1. **Create Lambda Layer:**
   - Go to Lambda → Layers → Create layer
   - Upload `autogen_layer.zip`
   - Compatible runtime: Python 3.11
   - Architecture: x86_64

2. **Create Lambda Function:**
   - Runtime: Python 3.11
   - Memory: 3008 MB
   - Timeout: 15 minutes
   - Upload `autogen_lambda_deployment.zip`

3. **Configure Environment Variables:**
   - OPENAI_API_KEY: your-key
   - OPENAI_MODEL: gpt-4
   - MAX_EXECUTION_TIME: 120

4. **Attach Layer:**
   - Add the created layer to your function

5. **Create API Gateway:**
   - Create REST API
   - Create POST method on /agent
   - Enable CORS
   - Deploy to stage

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| OPENAI_API_KEY | Yes | - | Your OpenAI API key |
| OPENAI_MODEL | No | gpt-4 | Model to use (gpt-4, gpt-3.5-turbo) |
| TEMPERATURE | No | 0.7 | LLM temperature (0.0-1.0) |
| MAX_EXECUTION_TIME | No | 120 | Max seconds before timeout warning |

### Lambda Configuration

**Recommended Settings:**
- **Memory:** 3008 MB (maximum for better performance)
- **Timeout:** 900 seconds (15 minutes maximum)
- **Concurrent Executions:** 10 (adjust based on needs)
- **Reserved Concurrent Executions:** 2 (for consistent performance)

### API Gateway Configuration

**Rate Limiting:**
```json
{
  "burstLimit": 100,
  "rateLimit": 50
}
```

**API Key (Optional):**
1. Create API Key in API Gateway
2. Create Usage Plan
3. Associate API Key with Usage Plan
4. Enable API Key requirement on method

## Testing

### Local Testing

```python
# Test locally before deployment
python main_agent_lambda.py
```

### Lambda Testing

1. **Using test script:**
```bash
python test_lambda.py
```

2. **Using AWS CLI:**
```bash
aws lambda invoke \
  --function-name autogen-agent \
  --payload '{"action":"health_check"}' \
  response.json
```

3. **Using API Gateway:**
```bash
curl -X POST https://your-api-id.execute-api.region.amazonaws.com/dev/agent \
  -H "Content-Type: application/json" \
  -d '{"action":"demo_basic_conversation","parameters":{"message":"Hello"}}'
```

### Test Payloads

```json
// Health Check
{
  "action": "health_check"
}

// Basic Conversation
{
  "action": "demo_basic_conversation",
  "parameters": {
    "message": "Explain serverless computing"
  }
}

// Code Execution
{
  "action": "demo_code_execution",
  "parameters": {
    "task": "Write a function to calculate fibonacci"
  }
}

// Get Capabilities
{
  "action": "get_capabilities"
}
```

## Monitoring

### CloudWatch Metrics

Key metrics to monitor:
- **Invocations:** Total function calls
- **Duration:** Execution time
- **Errors:** Function errors
- **Throttles:** Rate limit hits
- **Concurrent Executions:** Active instances

### CloudWatch Logs

View logs:
```bash
aws logs tail /aws/lambda/autogen-agent --follow
```

### Custom Metrics

Add custom metrics in code:
```python
import json
print(json.dumps({
    "metric": "agent_interaction",
    "value": 1,
    "unit": "Count"
}))
```

### Alarms

Set up alarms for:
- Error rate > 1%
- Average duration > 30 seconds
- Throttles > 0
- Concurrent executions > 80% of limit

## Troubleshooting

### Common Issues and Solutions

#### 1. **Timeout Errors**
**Problem:** Function times out before completion
**Solution:**
- Reduce max_turns in agent conversations
- Optimize prompts for conciseness
- Increase Lambda timeout (max 15 minutes)

#### 2. **Memory Errors**
**Problem:** Out of memory errors
**Solution:**
- Increase Lambda memory to 3008 MB
- Clear /tmp directory between invocations
- Reduce batch sizes in processing

#### 3. **Package Size Too Large**
**Problem:** Deployment package exceeds limits
**Solution:**
- Use Lambda Layers for dependencies
- Remove unnecessary files
- Use container images for packages > 250MB

#### 4. **Cold Start Latency**
**Problem:** First invocation is slow
**Solution:**
- Enable provisioned concurrency
- Implement warming (scheduled invocations)
- Optimize import statements

#### 5. **OpenAI API Errors**
**Problem:** API key invalid or rate limits
**Solution:**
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

# Test invocation
aws lambda invoke \
  --function-name autogen-agent \
  --log-type Tail \
  --payload '{"action":"health_check"}' \
  response.json \
  --query 'LogResult' --output text | base64 -d
```

## Cost Optimization

### Pricing Considerations

**Lambda Pricing (US East):**
- Request: $0.20 per 1M requests
- Duration: $0.0000166667 per GB-second
- Example: 1000 requests/day, 10s avg, 3GB memory = ~$50/month

### Optimization Strategies

1. **Right-size Memory:**
   - Monitor actual memory usage
   - Reduce if consistently < 50% utilized

2. **Optimize Execution Time:**
   - Cache API responses
   - Minimize agent interactions
   - Use simpler models for basic tasks

3. **Use Reserved Capacity:**
   - Purchase Savings Plans for predictable workloads
   - Use Spot instances for batch processing

4. **Implement Caching:**
   - Cache OpenAI responses for similar queries
   - Use ElastiCache for session management

### Monitoring Costs

```bash
# Get Lambda costs
aws ce get-cost-and-usage \
  --time-period Start=2024-01-01,End=2024-01-31 \
  --granularity MONTHLY \
  --metrics "UnblendedCost" \
  --group-by Type=DIMENSION,Key=SERVICE \
  --filter file://lambda-filter.json
```

## Production Checklist

- [ ] Set up proper IAM roles and policies
- [ ] Enable API authentication (API Key/Cognito)
- [ ] Configure CloudWatch alarms
- [ ] Set up error handling and DLQ
- [ ] Implement logging and monitoring
- [ ] Add input validation
- [ ] Set up CI/CD pipeline
- [ ] Configure auto-scaling policies
- [ ] Enable X-Ray tracing
- [ ] Document API endpoints
- [ ] Create runbooks for incidents
- [ ] Set up cost alerts
- [ ] Implement rate limiting
- [ ] Configure CORS properly
- [ ] Add health checks

## Advanced Features

### Adding Custom Tools

```python
def custom_tool(param: str) -> str:
    """Your custom tool"""
    # Implementation
    return result

# Register in _register_tools method
register_function(
    custom_tool,
    caller=self.primary_assistant,
    executor=self.user_proxy,
    name="custom_tool",
    description="Description"
)
```

### Extending Agents

```python
# Add new specialist agent
self.specialist = AssistantAgent(
    name="Specialist",
    system_message="Your specialized prompt",
    llm_config={"config_list": self.config_list}
)
```

### Database Integration

```python
# Add DynamoDB for persistence
import boto3
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('autogen-sessions')
```

## Support and Resources

- **AutoGen Documentation:** https://microsoft.github.io/autogen/
- **AWS Lambda Docs:** https://docs.aws.amazon.com/lambda/
- **OpenAI API Docs:** https://platform.openai.com/docs/
- **This Project:** Update with your repository URL

## License

Update with your license information