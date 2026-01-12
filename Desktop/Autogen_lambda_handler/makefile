# Makefile for AutoGen Lambda Deployment

.PHONY: help install build deploy test clean logs monitor update destroy

# Variables
FUNCTION_NAME ?= autogen-agent
STACK_NAME ?= autogen-agent-stack
REGION ?= us-east-1
PYTHON_VERSION = python3.11

# Colors for output
RED = \033[0;31m
GREEN = \033[0;32m
YELLOW = \033[1;33m
NC = \033[0m # No Color

help: ## Show this help message
	@echo "$(GREEN)AutoGen Lambda Deployment Commands:$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Usage:$(NC) make [command]"
	@echo "$(GREEN)Example:$(NC) make deploy"

install: ## Install dependencies
	@echo "$(GREEN)Installing dependencies...$(NC)"
	pip install -r requirements.txt
	pip install boto3 aws-sam-cli pytest

build: ## Build deployment package
	@echo "$(GREEN)Building deployment package...$(NC)"
	@rm -rf lambda_package lambda_layer *.zip
	@mkdir -p lambda_package lambda_layer/python
	
	@echo "Installing dependencies to layer..."
	@pip install -r requirements.txt -t lambda_layer/python/ --upgrade --quiet
	
	@echo "Creating layer zip..."
	@cd lambda_layer && zip -r ../autogen_layer.zip . -q
	
	@echo "Copying function files..."
	@cp lambda_handler_modified.py lambda_package/lambda_handler.py
	@cp main_agent_lambda.py lambda_package/main_agent_lambda.py
	
	@echo "Creating function zip..."
	@cd lambda_package && zip -r ../autogen_lambda_deployment.zip . -q
	
	@echo "$(GREEN)✓ Build complete!$(NC)"
	@echo "  - Function package: autogen_lambda_deployment.zip"
	@echo "  - Layer package: autogen_layer.zip"

sam-build: ## Build using SAM
	@echo "$(GREEN)Building with SAM...$(NC)"
	sam build --template template.yaml

sam-deploy: sam-build ## Deploy using SAM (interactive)
	@echo "$(GREEN)Deploying with SAM...$(NC)"
	sam deploy --guided --stack-name $(STACK_NAME)

sam-deploy-ci: sam-build ## Deploy using SAM (non-interactive for CI/CD)
	@echo "$(GREEN)Deploying with SAM (CI mode)...$(NC)"
	sam deploy \
		--stack-name $(STACK_NAME) \
		--region $(REGION) \
		--capabilities CAPABILITY_IAM \
		--parameter-overrides \
			OpenAIApiKey=${OPENAI_API_KEY} \
			OpenAIModel=gpt-4 \
			Environment=prod \
		--no-confirm-changeset \
		--no-fail-on-empty-changeset

deploy: build ## Deploy to AWS Lambda (manual)
	@echo "$(GREEN)Deploying to AWS Lambda...$(NC)"
	@bash deploy_lambda.sh

test-local: ## Test locally
	@echo "$(GREEN)Testing locally...$(NC)"
	@python main_agent_lambda.py

test: ## Test deployed Lambda function
	@echo "$(GREEN)Testing Lambda function...$(NC)"
	@python test_lambda.py

test-api: ## Test via API Gateway
	@echo "$(GREEN)Testing API Gateway...$(NC)"
	@API_URL=$$(aws cloudformation describe-stacks \
		--stack-name $(STACK_NAME) \
		--query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" \
		--output text); \
	echo "API URL: $$API_URL"; \
	curl -X POST $$API_URL \
		-H "Content-Type: application/json" \
		-d '{"action":"health_check"}' | jq

invoke: ## Invoke Lambda function directly
	@echo "$(GREEN)Invoking Lambda function...$(NC)"
	@aws lambda invoke \
		--function-name $(FUNCTION_NAME) \
		--payload '{"action":"health_check"}' \
		--region $(REGION) \
		response.json
	@cat response.json | jq
	@rm response.json

logs: ## View Lambda logs
	@echo "$(GREEN)Viewing Lambda logs...$(NC)"
	@aws logs tail /aws/lambda/$(FUNCTION_NAME) --follow --region $(REGION)

logs-filter: ## View filtered logs (errors only)
	@echo "$(GREEN)Viewing error logs...$(NC)"
	@aws logs filter-log-events \
		--log-group-name /aws/lambda/$(FUNCTION_NAME) \
		--filter-pattern "ERROR" \
		--region $(REGION)

monitor: ## View CloudWatch metrics
	@echo "$(GREEN)Viewing metrics...$(NC)"
	@aws cloudwatch get-metric-statistics \
		--namespace AWS/Lambda \
		--metric-name Duration \
		--dimensions Name=FunctionName,Value=$(FUNCTION_NAME) \
		--start-time $$(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
		--end-time $$(date -u +%Y-%m-%dT%H:%M:%S) \
		--period 300 \
		--statistics Average,Maximum \
		--region $(REGION) | jq

update-env: ## Update environment variables
	@echo "$(GREEN)Updating environment variables...$(NC)"
	@aws lambda update-function-configuration \
		--function-name $(FUNCTION_NAME) \
		--environment Variables={OPENAI_API_KEY=${OPENAI_API_KEY},OPENAI_MODEL=gpt-4,TEMPERATURE=0.7} \
		--region $(REGION)

update-code: build ## Update Lambda function code
	@echo "$(GREEN)Updating function code...$(NC)"
	@aws lambda update-function-code \
		--function-name $(FUNCTION_NAME) \
		--zip-file fileb://autogen_lambda_deployment.zip \
		--region $(REGION) | jq

scale-up: ## Scale up Lambda concurrent executions
	@echo "$(GREEN)Scaling up...$(NC)"
	@aws lambda put-function-concurrency \
		--function-name $(FUNCTION_NAME) \
		--reserved-concurrent-executions 20 \
		--region $(REGION)

scale-down: ## Scale down Lambda concurrent executions
	@echo "$(GREEN)Scaling down...$(NC)"
	@aws lambda put-function-concurrency \
		--function-name $(FUNCTION_NAME) \
		--reserved-concurrent-executions 2 \
		--region $(REGION)

warm: ## Warm up Lambda function
	@echo "$(GREEN)Warming up Lambda...$(NC)"
	@for i in 1 2 3; do \
		aws lambda invoke \
			--function-name $(FUNCTION_NAME) \
			--invocation-type Event \
			--payload '{"action":"health_check"}' \
			--region $(REGION) \
			/dev/null 2>&1; \
		echo "  Warm-up invocation $$i sent"; \
		sleep 1; \
	done

costs: ## Check estimated costs
	@echo "$(GREEN)Checking costs...$(NC)"
	@aws ce get-cost-and-usage \
		--time-period Start=$$(date -d '7 days ago' +%Y-%m-%d),End=$$(date +%Y-%m-%d) \
		--granularity DAILY \
		--metrics UnblendedCost \
		--filter file://cost-filter.json \
		--region $(REGION) | jq

clean: ## Clean build artifacts
	@echo "$(GREEN)Cleaning build artifacts...$(NC)"
	@rm -rf lambda_package lambda_layer
	@rm -f *.zip response.json test_report_*.json
	@rm -rf .aws-sam
	@echo "$(GREEN)✓ Cleaned!$(NC)"

destroy: ## Destroy the stack
	@echo "$(RED)WARNING: This will delete all resources!$(NC)"
	@read -p "Are you sure? (y/N): " confirm && [ "$$confirm" = "y" ]
	@echo "$(RED)Destroying stack...$(NC)"
	@aws cloudformation delete-stack --stack-name $(STACK_NAME) --region $(REGION)
	@echo "Stack deletion initiated. Monitor in AWS Console."

validate: ## Validate SAM template
	@echo "$(GREEN)Validating template...$(NC)"
	@sam validate --template template.yaml

describe: ## Describe stack outputs
	@echo "$(GREEN)Stack outputs:$(NC)"
	@aws cloudformation describe-stacks \
		--stack-name $(STACK_NAME) \
		--query "Stacks[0].Outputs" \
		--region $(REGION) | jq

list-functions: ## List all Lambda functions
	@echo "$(GREEN)Lambda functions:$(NC)"
	@aws lambda list-functions \
		--query "Functions[?contains(FunctionName, 'autogen')].[FunctionName,Runtime,MemorySize,Timeout]" \
		--output table \
		--region $(REGION)

create-api-key: ## Create API key for API Gateway
	@echo "$(GREEN)Creating API key...$(NC)"
	@API_ID=$$(aws cloudformation describe-stacks \
		--stack-name $(STACK_NAME) \
		--query "Stacks[0].Outputs[?OutputKey=='ApiId'].OutputValue" \
		--output text); \
	aws apigateway create-api-key \
		--name "autogen-api-key" \
		--description "API key for AutoGen Agent" \
		--enabled \
		--region $(REGION) | jq

benchmark: ## Run performance benchmark
	@echo "$(GREEN)Running benchmark...$(NC)"
	@python -c "import time, json, boto3; \
		client = boto3.client('lambda', region_name='$(REGION)'); \
		times = []; \
		for i in range(5): \
			start = time.time(); \
			client.invoke(FunctionName='$(FUNCTION_NAME)', Payload=json.dumps({'action': 'health_check'})); \
			times.append(time.time() - start); \
			print(f'  Run {i+1}: {times[-1]:.2f}s'); \
		print(f'Average: {sum(times)/len(times):.2f}s')"

# Development helpers
dev-setup: ## Setup development environment
	@echo "$(GREEN)Setting up development environment...$(NC)"
	python -m venv venv
	. venv/bin/activate && pip install -r requirements.txt
	. venv/bin/activate && pip install black pytest pylint

format: ## Format code with black
	@echo "$(GREEN)Formatting code...$(NC)"
	black *.py

lint: ## Lint code
	@echo "$(GREEN)Linting code...$(NC)"
	pylint lambda_handler_modified.py main_agent_lambda.py

# CI/CD helpers
ci-test: ## Run CI tests
	@echo "$(GREEN)Running CI tests...$(NC)"
	pytest tests/ -v

ci-deploy: sam-deploy-ci ## Deploy in CI/CD pipeline

.DEFAULT_GOAL := help