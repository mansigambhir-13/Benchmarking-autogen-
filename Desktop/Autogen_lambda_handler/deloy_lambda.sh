#!/bin/bash

# Lambda Deployment Script for AutoGen Agent
# This script creates a deployment package for AWS Lambda

echo "🚀 Starting Lambda deployment package creation..."

# Configuration
FUNCTION_NAME="autogen-agent"
PYTHON_VERSION="python3.11"
PACKAGE_DIR="lambda_package"
LAYER_DIR="lambda_layer"
ZIP_FILE="autogen_lambda_deployment.zip"
LAYER_ZIP="autogen_layer.zip"

# Clean up previous builds
rm -rf $PACKAGE_DIR $LAYER_DIR
rm -f $ZIP_FILE $LAYER_ZIP

# Create package directory
mkdir -p $PACKAGE_DIR
mkdir -p $LAYER_DIR/python

echo "📦 Installing dependencies..."

# Install dependencies to layer directory
pip install -r requirements.txt -t $LAYER_DIR/python/ --upgrade

# Create layer zip (for dependencies)
cd $LAYER_DIR
zip -r ../$LAYER_ZIP . -q
cd ..

echo "📝 Copying Lambda function files..."

# Copy main Lambda files to package directory
cp lambda_handler_modified.py $PACKAGE_DIR/lambda_handler.py
cp main_agent_lambda.py $PACKAGE_DIR/main_agent_lambda.py

# Create .env template if needed
cat > $PACKAGE_DIR/.env.example << EOF
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4
TEMPERATURE=0.7
MAX_EXECUTION_TIME=120
EOF

# Create deployment package
cd $PACKAGE_DIR
zip -r ../$ZIP_FILE . -q
cd ..

echo "✅ Deployment package created!"
echo ""
echo "📋 Next steps:"
echo "1. Upload $LAYER_ZIP as a Lambda Layer:"
echo "   aws lambda publish-layer-version \\"
echo "     --layer-name autogen-dependencies \\"
echo "     --zip-file fileb://$LAYER_ZIP \\"
echo "     --compatible-runtimes $PYTHON_VERSION \\"
echo "     --compatible-architectures x86_64 arm64"
echo ""
echo "2. Create/Update Lambda function:"
echo "   aws lambda create-function \\"
echo "     --function-name $FUNCTION_NAME \\"
echo "     --runtime $PYTHON_VERSION \\"
echo "     --role arn:aws:iam::YOUR_ACCOUNT:role/lambda-execution-role \\"
echo "     --handler lambda_handler.lambda_handler \\"
echo "     --zip-file fileb://$ZIP_FILE \\"
echo "     --timeout 900 \\"
echo "     --memory-size 3008 \\"
echo "     --environment Variables={OPENAI_API_KEY=your_key}"
echo ""
echo "3. Attach the layer to your function:"
echo "   aws lambda update-function-configuration \\"
echo "     --function-name $FUNCTION_NAME \\"
echo "     --layers arn:aws:lambda:REGION:ACCOUNT:layer:autogen-dependencies:1"
echo ""
echo "📦 Package sizes:"
ls -lh $ZIP_FILE $LAYER_ZIP