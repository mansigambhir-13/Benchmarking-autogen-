"""
Lambda API Key Debugging Script
This will help identify why your API key isn't being recognized
"""

import json
import os

def lambda_handler(event, context):
    """
    Debug function to check environment variables and API key configuration
    """
    
    # Comprehensive debugging information
    debug_info = {
        "environment_check": {},
        "api_key_check": {},
        "recommendations": []
    }
    
    # 1. Check if ANY environment variables are visible
    all_env_vars = dict(os.environ)
    debug_info["environment_check"]["total_env_vars"] = len(all_env_vars)
    debug_info["environment_check"]["aws_region"] = os.environ.get('AWS_REGION', 'Not found')
    debug_info["environment_check"]["function_name"] = os.environ.get('AWS_LAMBDA_FUNCTION_NAME', 'Not found')
    
    # 2. Check for OPENAI_API_KEY specifically (case-sensitive)
    openai_key = os.environ.get('OPENAI_API_KEY')
    debug_info["api_key_check"]["OPENAI_API_KEY_exists"] = openai_key is not None
    
    if openai_key:
        debug_info["api_key_check"]["key_length"] = len(openai_key)
        debug_info["api_key_check"]["starts_with_sk"] = openai_key.startswith('sk-')
        debug_info["api_key_check"]["first_chars"] = openai_key[:10] + "..." if len(openai_key) > 10 else "TOO_SHORT"
        debug_info["api_key_check"]["has_spaces"] = ' ' in openai_key
        debug_info["api_key_check"]["has_quotes"] = '"' in openai_key or "'" in openai_key
    else:
        debug_info["api_key_check"]["error"] = "OPENAI_API_KEY not found in environment"
    
    # 3. Check common variations (case issues)
    variations = [
        'openai_api_key',  # lowercase
        'OPENAI_API_KEY',  # correct
        'OpenAI_API_Key',  # mixed case
        'OPENAIAPI_KEY',   # no underscore
        'OPEN_AI_API_KEY', # extra underscore
    ]
    
    found_variations = {}
    for var in variations:
        value = os.environ.get(var)
        if value:
            found_variations[var] = {
                "exists": True,
                "length": len(value),
                "preview": value[:10] + "..." if len(value) > 10 else value
            }
    
    debug_info["api_key_check"]["found_variations"] = found_variations
    
    # 4. List ALL environment variables (keys only, not values for security)
    debug_info["environment_check"]["all_var_names"] = list(all_env_vars.keys())
    
    # 5. Check if it's a Lambda configuration issue
    debug_info["environment_check"]["lambda_runtime"] = os.environ.get('AWS_EXECUTION_ENV', 'Not found')
    debug_info["environment_check"]["handler"] = os.environ.get('_HANDLER', 'Not found')
    
    # 6. Provide recommendations based on findings
    if not openai_key:
        if not found_variations:
            debug_info["recommendations"].append("No API key found in any variation. Please add OPENAI_API_KEY to Environment Variables.")
            debug_info["recommendations"].append("Go to Configuration -> Environment variables -> Edit")
        else:
            debug_info["recommendations"].append(f"Found key in wrong format: {list(found_variations.keys())}. Use exact name: OPENAI_API_KEY")
    else:
        if not openai_key.startswith('sk-'):
            debug_info["recommendations"].append("API key doesn't start with 'sk-'. Check if you copied it correctly.")
        if ' ' in openai_key:
            debug_info["recommendations"].append("API key contains spaces. Remove any extra spaces.")
        if '"' in openai_key or "'" in openai_key:
            debug_info["recommendations"].append("API key contains quotes. Remove quotes when pasting.")
        if len(openai_key) < 40:
            debug_info["recommendations"].append("API key seems too short. Make sure you copied the complete key.")
    
    # 7. Test actual OpenAI import and configuration
    try:
        import openai
        openai.api_key = os.environ.get('OPENAI_API_KEY', '')
        debug_info["openai_module"] = {
            "import_success": True,
            "version": openai.__version__ if hasattr(openai, '__version__') else "unknown",
            "api_key_set": bool(openai.api_key),
            "api_key_length": len(openai.api_key) if openai.api_key else 0
        }
    except Exception as e:
        debug_info["openai_module"] = {
            "import_success": False,
            "error": str(e)
        }
    
    # 8. Final status
    if openai_key and openai_key.startswith('sk-') and len(openai_key) > 40:
        debug_info["status"] = "✅ API Key appears to be configured correctly"
    else:
        debug_info["status"] = "❌ API Key configuration issue detected"
    
    return {
        'statusCode': 200,
        'body': json.dumps(debug_info, indent=2)
    }

# Local testing code
if __name__ == "__main__":
    print("Testing environment variable configuration...")
    result = lambda_handler({}, None)
    print(json.dumps(json.loads(result['body']), indent=2))