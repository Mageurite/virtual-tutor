# Avatar Manager - Multi-Instance Management System

## 🎯 Overview

Avatar Manager is a service that manages multiple concurrent avatar instances, enabling multi-user support with instance pooling, dynamic port allocation, and automatic lifecycle management.

**Current Configuration**: Maximum 5 concurrent avatars

## ✨ Key Features

- **Instance Pooling**: Reuse avatar instances when multiple users select the same avatar
- **Dynamic Port Allocation**: Automatically assigns ports starting from 8615
- **GPU Memory Management**: Monitor GPU memory and prevent OOM crashes
- **Thread-Safe Operations**: Concurrent request handling with locks and atomic operations
- **Health Monitoring**: Periodic health checks with auto-restart on failures
- **Graceful Shutdown**: Connection counting and graceful instance termination
- **Idle Timeout**: Automatically closes unused instances after 30 minutes (configurable)

## 📁 File Structure

```
avatar-manager/
├── config.py           # Configuration file
├── manager.py          # Core management module
├── api.py              # REST API service
├── monitor.py          # GPU monitoring module
├── test_manager.py     # Test script
├── start.sh            # Startup script
├── logs/               # Log directory
└── README.md           # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install flask flask-cors psutil nvidia-ml-py3
```

### 2. Start Service

```bash
cd avatar-manager
./start.sh

# Or manually start
python3 api.py
```

Service will start on port **8607**.

### 3. Test Functionality

```bash
# Basic test
python3 test_manager.py

# Health check
python3 test_manager.py health

# View status
python3 test_manager.py status

# List avatars
python3 test_manager.py list

# Start avatar
python3 test_manager.py start test_yongen g

# Stop avatar
python3 test_manager.py stop test_yongen
```

## 📡 API Endpoints

### Health Check
```bash
GET /health
```

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2025-11-17T10:30:00"
}
```

### Start Avatar (with Instance Pooling)
```bash
POST /avatar/start
Content-Type: application/json

{
  "avatar_id": "g_user_1",      # Unique instance ID
  "avatar_name": "g"            # Real avatar name (can be shared)
}
```

**Key Features:**
- **Instance Reuse**: If another user already uses avatar "g", returns the same instance
- **Connection Counting**: Tracks number of active connections per instance
- **Auto-Start**: Launches new instance only if no existing instance for that avatar
- **Port Allocation**: Dynamically assigns available ports (8615-8619)

**Response:**
```json
{
  "status": "success",
  "message": "Avatar reused successfully",
  "data": {
    "avatar_id": "g_user_1",
    "port": 8615,
    "gpu": 1,
    "webrtc_url": "http://localhost:8615/offer",
    "connections": 2,
    "is_new": false
  }
}
```

### Disconnect Avatar (Graceful Shutdown)
```bash
POST /avatar/disconnect
Content-Type: application/json

{
  "avatar_name": "g"    # Real avatar name
}
```

**Behavior:**
- Decrements connection count by 1
- Only stops instance when connections reach 0
- Enables safe multi-user disconnection

### Stop Avatar (Force Terminate)
```bash
POST /avatar/stop
Content-Type: application/json

{
  "avatar_id": "test_yongen",
  "force": true    # true=immediate, false=check connections
}
```

### List All Avatars
```bash
GET /avatar/list
```

**Response:**
```json
{
  "status": "success",
  "data": [
    {
      "avatar_id": "g_user_1",
      "real_avatar_name": "g",
      "port": 8615,
      "gpu": 1,
      "running": true,
      "connections": 2,
      "uptime_seconds": 3600
    }
  ]
}
```

### Get System Status
```bash
GET /status
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "manager": {
      "running": 2,
      "max": 5,
      "available": 3
    },
    "gpu": [
      {
        "gpu_id": 1,
        "name": "NVIDIA A100",
        "memory": {
          "total_gb": 40.0,
          "used_gb": 12.5,
          "free_gb": 27.5,
          "usage_percent": 31.3
        }
      }
    ]
  }
}
```

### Get Avatar Info
```bash
GET /avatar/info/<avatar_id>
```

### Restart Avatar
```bash
POST /avatar/restart
Content-Type: application/json

{
  "avatar_id": "test_yongen"
}
```

### Stop All Avatars
```bash
POST /avatar/stop-all
```

## ⚙️ Configuration

Edit `config.py` to modify settings:

```python
# Maximum avatar instances
MAX_AVATARS = 5

# Primary GPU (1 = second GPU, avoiding GPU 0 used by LLM)
PRIMARY_GPU = 1
BACKUP_GPU = 0

# Ports (imported from ports_config.py for centralized management)
API_PORT = AVATAR_MANAGER_API_PORT  # 8607
BASE_PORT = AVATAR_BASE_PORT        # 8615

# Avatar startup configuration
AVATAR_CONFIG = {
    'transport': 'webrtc',
    'model': 'musetalk',
    'max_session': 100,  # Max concurrent connections per instance
    'tts': 'edgetts',
    'tts_server': f'http://127.0.0.1:{TTS_PORT}'
}

# Timeouts
STARTUP_TIMEOUT = 30      # Avatar startup timeout (seconds)
IDLE_TIMEOUT = 1800       # Auto-close after 30 min idle (0=disable)
HEALTH_CHECK_INTERVAL = 60  # Health check frequency (seconds)

# Paths
LIP_SYNC_PATH = '../lip-sync'
AVATAR_DATA_PATH = '../lip-sync/data/avatars'
CONDA_ENV = '/workspace/conda/envs/avatar'
```

**Port Management:**
- All ports are centrally configured in `/ports_config.py`
- Changes to ports automatically propagate to all services
- See [PORT_CONFIG_GUIDE.md](../PORT_CONFIG_GUIDE.md) for details

## 📊 Monitoring & Health Checks

### Real-time Monitoring

```bash
curl http://localhost:8607/status
```

**Monitored Metrics:**
- Avatar instance count and availability
- GPU memory usage per GPU
- Individual instance health status
- Connection counts per avatar
- Uptime statistics

### Automatic Health Checks

- **Frequency**: Every 60 seconds (configurable)
- **Port Availability**: Checks if avatar ports respond
- **Process Status**: Verifies avatar processes are running
- **Auto-Restart**: Automatically restarts failed instances
- **GPU Memory**: Monitors VRAM to prevent OOM

### Idle Instance Cleanup

- **Idle Detection**: Tracks last activity time per instance
- **Auto-Shutdown**: Closes avatars idle for 30+ minutes
- **Connection-Safe**: Never closes avatars with active connections
- **Configurable**: Set `IDLE_TIMEOUT = 0` to disable

## 🔧 Troubleshooting

### Issue 1: Startup Failure

**Possible Causes:**
- Incorrect lip-sync path
- Avatar ID doesn't exist
- GPU unavailable
- Conda environment not found

**Solutions:**
```bash
# Verify lip-sync path
ls ../lip-sync/app.py

# Check available avatars
ls ../lip-sync/data/avatars/

# Check GPU status
nvidia-smi

# Verify conda environment
conda env list | grep avatar
```

### Issue 2: Port Already in Use

**Solutions:**
```bash
# Option 1: Modify BASE_PORT or API_PORT in ports_config.py
# Then regenerate frontend config
python scripts/generate_frontend_config.py

# Option 2: Kill process using the port
lsof -i :8607
kill <PID>
```

### Issue 3: GPU Out of Memory

**Solutions:**
- Reduce `MAX_AVATARS` in config.py
- Use GPU 1 instead of GPU 0 (set `PRIMARY_GPU = 1`)
- Close other GPU processes
- Enable model quantization
- Monitor with `nvidia-smi` before starting

### Issue 4: Instance Won't Stop

**Cause:** Zombie processes or untracked PIDs

**Solution:**
```bash
# Force kill all avatar processes
pkill -f "app.py.*--avatar_id"

# Or use stop-all endpoint
curl -X POST http://localhost:8607/avatar/stop-all
```

### Issue 5: Redis Connection Error

**Cause:** Backend expects Redis for user-avatar mappings

**Solution:**
```bash
# Start Redis if not running
redis-server &

# Verify Redis is running
redis-cli ping
# Should return: PONG
```

## 📝 Important Notes

1. **Avatar Names**: Must exist in `lip-sync/data/avatars/` directory
2. **Port Range**: Uses BASE_PORT to BASE_PORT+MAX_AVATARS-1 (8615-8619)
3. **GPU Allocation**: 
   - Primary GPU 1 (avoid GPU 0 used by LLM)
   - Backup GPU 0 if GPU 1 unavailable
4. **Resource Requirements**: 
   - ~4GB VRAM per avatar instance
   - ~5GB RAM per avatar instance
   - Ensure 20GB+ free VRAM for 5 concurrent avatars
5. **Instance Pooling**:
   - Same `avatar_name` = reused instance
   - Different `avatar_id` but same `avatar_name` = shared instance
   - Connection counting prevents premature shutdown
6. **Thread Safety**:
   - Port allocation uses locks to prevent race conditions
   - Redis Hash ensures multi-worker consistency

## 🎓 Usage Examples

### Python Client Example

```python
import requests

BASE_URL = "http://localhost:8607"

# Start avatar with instance pooling
response = requests.post(
    f"{BASE_URL}/avatar/start",
    json={
        "avatar_id": "test_yongen_user_1",  # Unique instance ID
        "avatar_name": "test_yongen"         # Real avatar name
    }
)

if response.status_code == 200:
    data = response.json()['data']
    print(f"Avatar Started:")
    print(f"  Instance ID: {data['avatar_id']}")
    print(f"  Port: {data['port']}")
    print(f"  WebRTC URL: {data['webrtc_url']}")
    print(f"  Connections: {data['connections']}")
    print(f"  Is New: {data['is_new']}")

# Check system status
response = requests.get(f"{BASE_URL}/status")
status = response.json()['data']
print(f"Running: {status['manager']['running']}/{status['manager']['max']}")

# Graceful disconnect (decrements connection count)
requests.post(
    f"{BASE_URL}/avatar/disconnect",
    json={"avatar_name": "test_yongen"}
)

# Force stop (ignores connections)
requests.post(
    f"{BASE_URL}/avatar/stop",
    json={"avatar_id": "test_yongen_user_1", "force": True}
)
```

### cURL Examples

```bash
# Start avatar
curl -X POST http://localhost:8607/avatar/start \
  -H "Content-Type: application/json" \
  -d '{
    "avatar_id": "test_yongen_user_1",
    "avatar_name": "test_yongen"
  }'

# Get status
curl http://localhost:8607/status | jq .

# List all avatars
curl http://localhost:8607/avatar/list | jq .

# Disconnect gracefully
curl -X POST http://localhost:8607/avatar/disconnect \
  -H "Content-Type: application/json" \
  -d '{"avatar_name": "test_yongen"}'

# Force stop
curl -X POST http://localhost:8607/avatar/stop \
  -H "Content-Type: application/json" \
  -d '{"avatar_id": "test_yongen_user_1", "force": true}'
```

### Multi-User Scenario Example

```python
# User 1 starts avatar "g"
requests.post(BASE_URL + "/avatar/start", json={
    "avatar_id": "g_user_1",
    "avatar_name": "g"
})
# Result: New instance on port 8615, connections=1

# User 2 starts same avatar "g"
requests.post(BASE_URL + "/avatar/start", json={
    "avatar_id": "g_user_2", 
    "avatar_name": "g"
})
# Result: Reuses port 8615, connections=2

# User 1 disconnects
requests.post(BASE_URL + "/avatar/disconnect", json={
    "avatar_name": "g"
})
# Result: connections=1, instance still running

# User 2 disconnects
requests.post(BASE_URL + "/avatar/disconnect", json={
    "avatar_name": "g"
})
# Result: connections=0, instance auto-closes after idle timeout
```

## 🔄 后续集成

### 集成到Backend

修改 `backend/routes/avatar.py`:

```python
import requests

AVATAR_MANAGER_URL = "http://localhost:8607"

@avatar_bp.route("/avatar/connect", methods=["POST"])
@jwt_required()
def connect_avatar():
    user_id = get_jwt_identity()
    avatar_id = request.json.get('avatar_id')
    
    # 请求Avatar Manager启动实例
    response = requests.post(
        f"{AVATAR_MANAGER_URL}/avatar/start",
        json={'avatar_id': avatar_id}
    )
    
    if response.status_code == 200:
        data = response.json()['data']
        return jsonify({
            'status': 'success',
            'port': data['port'],
            'webrtc_url': data['webrtc_url']
        })
    else:
        return jsonify({'status': 'error'}), 400
```

---

**版本**: 1.0.0  
**最后更新**: 2025-10-21





