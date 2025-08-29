"""
Robust API client with multiple API keys, retry logic, rate limiting, and caching
"""

import re
import random
import time
import logging
from typing import List, Any
from pathlib import Path
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI

# Configure logging
logger = logging.getLogger(__name__)

# Load environment variables with multiple fallback paths
def load_env_with_fallback():
    """Load .env file with multiple fallback paths"""
    current_file = Path(__file__).resolve()
    possible_paths = [
        current_file.parent.parent / ".env",  # mindgames-starter-kit/.env
        current_file.parent.parent.parent / ".env",  # MindGames_Track1/.env
        Path(".env"),  # Current directory
    ]
    
    for path in possible_paths:
        if path.exists():
            print(f"Loading .env from: {path}")
            load_dotenv(path)
            return True
    
    print("Warning: No .env file found in expected locations")
    return False

load_env_with_fallback()

class RobustAPIClient:
    """
    Robust API client with multiple API keys, retry logic, rate limiting, and caching
    """
    
    def __init__(self, api_keys: List[str], model_name: str = "gemini-2.5-flash", temperature: float = 0.7):
        """Initialize with multiple API keys for rotation"""
        self.api_keys = api_keys
        self.current_key_index = 0
        self.model_name = model_name
        self.temperature = temperature
        self.max_retries = 3
        self.base_delay = 1.0  # Base delay in seconds
        self.max_delay = 60.0  # Maximum delay in seconds
        self.backoff_factor = 2.0  # Exponential backoff factor
        
        # Track API key usage and errors
        self.key_error_counts = {key: 0 for key in api_keys}
        self.key_last_used = {key: 0 for key in api_keys}
        self.rate_limit_cooldown = 60  # 60 seconds cooldown after rate limit
        
        # Simple response cache to reduce API calls
        self.response_cache = {}
        self.cache_max_size = 100
        
        # Offline mode when all APIs fail
        self.offline_mode = False
        self.consecutive_failures = 0
        self.max_consecutive_failures = 5
        
        # Initialize LLM with first key
        self.llm = self._create_llm_client(self.api_keys[0])
        
        logger.info(f"Initialized RobustAPIClient with {len(api_keys)} API keys")
        
        # Log all API keys for debugging
        for i, key in enumerate(api_keys):
            logger.debug(f"Key {i}: ...{key[-6:]}")
    
    def test_key_rotation(self):
        """Test API key rotation manually"""
        logger.info("Testing API key rotation...")
        
        for i in range(len(self.api_keys)):
            key = self._get_next_api_key()
            logger.info(f"Test {i+1}: Selected key ...{key[-6:]}")
            
            # Simulate using this key by marking it as rate limited
            self.key_last_used[key] = time.time()
            self.key_error_counts[key] += 1
            
            time.sleep(0.1)  # Small delay
    
    def _create_llm_client(self, api_key: str) -> ChatGoogleGenerativeAI:
        """Create LLM client with given API key - FIXED for Gemini 2.5"""
        
        # Check if this is a Gemini 2.5 model
        is_gemini_25 = "2.5" in self.model_name or "2-5" in self.model_name
        
        # Base parameters for all models
        client_params = {
            "model": self.model_name,
            "temperature": self.temperature,
            "max_tokens": 2000,
            "timeout": 30,
            "max_retries": 2,  # We handle retries ourselves
            "google_api_key": api_key
        }
        
        # Add thinking_budget for Gemini 2.5 models
        if is_gemini_25:
            client_params["thinking_budget"] = 1024  # Standard thinking budget
            logger.info(f"Added thinking_budget=1024 for Gemini 2.5 model: {self.model_name}")
        
        try:
            return ChatGoogleGenerativeAI(**client_params)
        except Exception as e:
            logger.warning(f"Failed to create client with thinking_budget, trying without: {e}")
            # Fallback: try without thinking_budget if it fails
            if "thinking_budget" in client_params:
                del client_params["thinking_budget"]
            return ChatGoogleGenerativeAI(**client_params)
    
    def _get_next_api_key(self) -> str:
        """Get next API key in rotation"""
        current_time = time.time()
        
        # Find the best API key to use
        best_key = None
        best_score = float('inf')
        best_index = 0
        
        logger.debug(f"Selecting API key from {len(self.api_keys)} available keys")
        
        for i, key in enumerate(self.api_keys):
            # Skip keys that are in cooldown after rate limiting
            time_since_last_use = current_time - self.key_last_used[key]
            if time_since_last_use < self.rate_limit_cooldown:
                logger.debug(f"Key {i} (...{key[-6:]}) in cooldown ({self.rate_limit_cooldown - time_since_last_use:.1f}s remaining)")
                continue
            
            # Calculate score based on error count and last used time
            score = self.key_error_counts[key] + (time_since_last_use * -0.1)
            
            logger.debug(f"Key {i} (...{key[-6:]}) score: {score:.2f} (errors: {self.key_error_counts[key]}, last used: {time_since_last_use:.1f}s ago)")
            
            if score < best_score:
                best_score = score
                best_key = key
                best_index = i
        
        # If no key is available, use the one with oldest usage
        if best_key is None:
            oldest_key = min(self.api_keys, key=lambda k: self.key_last_used[k])
            best_key = oldest_key
            best_index = self.api_keys.index(oldest_key)
            logger.warning(f"All keys in cooldown, using oldest: ...{oldest_key[-6:]}")
        
        # Update current key index
        self.current_key_index = best_index
        logger.info(f"Selected API key {best_index} (...{best_key[-6:]}) for next request")
        
        return best_key
    
    def _is_rate_limit_error(self, error: Exception) -> bool:
        """Check if error is related to rate limiting"""
        error_msg = str(error).lower()
        rate_limit_indicators = [
            "rate limit", "quota", "too many requests", "limit exceeded",
            "resource exhausted", "usage limit", "throttled", "exceeded your current quota"
        ]
        return any(indicator in error_msg for indicator in rate_limit_indicators)
    
    def _is_api_key_error(self, error: Exception) -> bool:
        """Check if error is related to API key issues"""
        error_msg = str(error).lower()
        api_key_indicators = [
            "api key", "authentication", "unauthorized", "invalid key",
            "forbidden", "access denied", "credential"
        ]
        return any(indicator in error_msg for indicator in api_key_indicators)
    
    def _calculate_delay(self, attempt: int) -> float:
        """Calculate delay with exponential backoff and jitter"""
        delay = min(self.base_delay * (self.backoff_factor ** attempt), self.max_delay)
        # Add jitter to prevent thundering herd
        jitter = random.uniform(0.1, 0.3) * delay
        return delay + jitter
    
    def _get_cache_key(self, messages: List[Any]) -> str:
        """Generate cache key from messages"""
        content = ""
        for msg in messages:
            if hasattr(msg, 'content'):
                content += str(msg.content)
        return str(hash(content))
    
    
    
    def invoke(self, messages: List[Any]) -> Any:
        """
        Invoke LLM with robust error handling, fallback mechanisms, and caching
        """
        # Check if in offline mode
        if self.offline_mode:
            logger.warning("Operating in offline mode - using intelligent fallback")
            
        
        # Check cache first
        cache_key = self._get_cache_key(messages)
        if cache_key in self.response_cache:
            logger.debug("Using cached response")
            return self.response_cache[cache_key]
        
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                # Get the best API key for this attempt
                api_key = self._get_next_api_key()
                
                # Update usage tracking
                self.key_last_used[api_key] = time.time()
                
                # Create/update LLM client if key changed
                if self.llm.google_api_key != api_key:
                    logger.info(f"Switching to new API key ...{api_key[-6:]}")
                    self.llm = self._create_llm_client(api_key)
                
                # Make the API call
                logger.info(f"Attempt {attempt + 1} with API key ending in ...{api_key[-10:]}")
                response = self.llm.invoke(messages)
                
                # Success! Reset error count for this key
                self.key_error_counts[api_key] = max(0, self.key_error_counts[api_key] - 1)
                
                # Reset consecutive failures on success
                self.consecutive_failures = 0
                
                # Cache the response
                self.response_cache[cache_key] = response
                
                # Manage cache size
                if len(self.response_cache) > self.cache_max_size:
                    # Remove oldest entry
                    oldest_key = next(iter(self.response_cache))
                    del self.response_cache[oldest_key]
                
                return response
                
            except Exception as e:
                last_error = e
                current_key = self.api_keys[self.current_key_index]
                
                logger.warning(f"Attempt {attempt + 1} failed with key {current_key[-10:]}: {str(e)}")
                
                # Track error for this key
                self.key_error_counts[current_key] += 1
                
                # Handle specific error types
                if self._is_rate_limit_error(e):
                    logger.warning(f"Rate limit hit for key {current_key[-10:]}")
                    # Mark this key as recently rate limited
                    self.key_last_used[current_key] = time.time()
                    # Try next key immediately
                    continue
                
                elif self._is_api_key_error(e):
                    logger.error(f"API key error for key {current_key[-10:]}")
                    # Mark this key as problematic
                    self.key_error_counts[current_key] += 5
                    # Try next key immediately
                    continue
                
                else:
                    # For other errors, use exponential backoff
                    if attempt < self.max_retries - 1:
                        delay = self._calculate_delay(attempt)
                        logger.info(f"Retrying in {delay:.2f} seconds...")
                        time.sleep(delay)
        
        # All attempts failed
        logger.error(f"All {self.max_retries} attempts failed. Last error: {last_error}")
        
        # Track consecutive failures
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.max_consecutive_failures:
            logger.warning(f"Switching to offline mode after {self.consecutive_failures} consecutive failures")
            self.offline_mode = True
            
        
        # Return a fallback response
        class FallbackResponse:
            def __init__(self, content="I need to think about this carefully."):
                self.content = content
        
        return FallbackResponse()
