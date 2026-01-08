"""Direct OpenRouter API streaming client"""
import json
import logging
import requests

logger = logging.getLogger(__name__)


def stream_openrouter_response(
    prompt: str,
    api_key: str,
    model: str = "z-ai/glm-4.7",
    instructions: str = "You are a helpful assistant. Always respond in English only."
):
    """
    Stream responses directly from OpenRouter API with proper streaming support
    
    Args:
        prompt: User's input message
        api_key: OpenRouter API key
        model: Model identifier (e.g., "z-ai/glm-4.7")
        instructions: System instructions for the model
        
    Yields:
        str: Individual content chunks from the streaming response
        
    Raises:
        Exception: Re-raises any API errors with additional context
    """
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",  # Required by OpenRouter
        "X-Title": "Agno Chat App",  # Helps OpenRouter identify usage
    }
    
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": prompt}
        ],
        "stream": True,  # Enable streaming
    }
    
    try:
        logger.info(f"Starting OpenRouter direct API streaming with model={model}")
        
        response = requests.post(url, headers=headers, json=data, stream=True)
        response.raise_for_status()
        
        chunk_count = 0
        
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                
                # OpenRouter uses Server-Sent Events format
                if line_str.startswith('data: '):
                    data_str = line_str[6:]  # Remove 'data: ' prefix
                    
                    # Check for stream end
                    if data_str.strip() == '[DONE]':
                        logger.info(f"OpenRouter stream completed with {chunk_count} chunks")
                        break
                    
                    try:
                        chunk = json.loads(data_str)
                        
                        # Extract content from OpenAI-compatible response format
                        if 'choices' in chunk and len(chunk['choices']) > 0:
                            delta = chunk['choices'][0].get('delta', {})
                            content = delta.get('content', '')
                            
                            if content:
                                chunk_count += 1
                                logger.debug(f"Chunk {chunk_count}: len={len(content)}")
                                yield content
                                
                    except json.JSONDecodeError as e:
                        logger.warning(f"Failed to parse SSE data: {data_str}, error: {e}")
                        continue
                        
    except requests.exceptions.RequestException as e:
        logger.error(f"OpenRouter API error: {e}")
        raise Exception(f"OpenRouter API request failed: {str(e)}") from e
    except Exception as e:
        logger.error(f"Unexpected error in OpenRouter streaming: {e}")
        raise Exception(f"OpenRouter streaming error: {str(e)}") from e