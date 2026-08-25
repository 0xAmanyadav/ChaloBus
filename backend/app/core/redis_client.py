import os
import redis
from dotenv import load_dotenv

load_dotenv()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

# Safe Redis client initialization
try:
    redis_client = redis.Redis(
        host=REDIS_HOST, 
        port=REDIS_PORT, 
        decode_responses=True,
        socket_connect_timeout=1  # 1 second timeout taaki app slow na ho
    )
    redis_client.ping()
    print("✅ SUCCESS: Connected to Redis successfully!")
except Exception:
    # Agar Redis install ya running nahi hai, toh app ko rokne ki jagah None set kar do
    print("⚠️ NOTICE: Redis is not running. Caching/Live features will use fallback mode.")
    redis_client = None