import redis
from functools import wraps
import logging
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to connect to Redis, if fails, use a mock implementation
class MockRedis:
    """Mock Redis client for development when Redis is not available."""
    def __init__(self):
        self.data = {}
        self.expirations = {}
        logger.warning("Using MockRedis instead of real Redis connection. JWT tokens will not persist across server restarts.")
    
    def get(self, key):
        """Get a value from the mock Redis store."""
        self._clean_expired_keys()
        return self.data.get(key)
    
    def setex(self, key, ttl, value):
        """Set a value with expiration in the mock Redis store."""
        self.data[key] = value
        self.expirations[key] = time.time() + ttl
        return True
    
    def delete(self, key):
        """Delete a key from the mock Redis store."""
        if key in self.data:
            del self.data[key]
        if key in self.expirations:
            del self.expirations[key]
        return True
    
    def exists(self, key):
        """Check if a key exists in the mock Redis store."""
        self._clean_expired_keys()
        return key in self.data
    
    def expire(self, key, ttl):
        """Set expiration for a key in the mock Redis store."""
        self._clean_expired_keys()
        if key in self.data:
            self.expirations[key] = time.time() + ttl
            return True
        return False
    
    def _clean_expired_keys(self):
        """Remove expired keys from the mock Redis store."""
        current_time = time.time()
        expired_keys = [k for k, v in self.expirations.items() if v < current_time]
        for key in expired_keys:
            self.delete(key)

# Try to initialize Redis client, fallback to mock if connection fails
try:
    # Initialize Redis client with connection pool for better performance
    redis_client = redis.Redis(
        host='localhost',  # Redis server host
        port=6379,         # Redis server port
        decode_responses=True,
        socket_connect_timeout=2,  # Timeout to fail fast if Redis is not available
        socket_timeout=2
    )
    # Test the connection
    redis_client.ping()
    logger.info("Successfully connected to Redis server")
except (redis.ConnectionError, redis.TimeoutError) as e:
    logger.error(f"Failed to connect to Redis: {e}")
    logger.info("Falling back to MockRedis for development purposes")
    redis_client = MockRedis()
