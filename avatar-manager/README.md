# Avatar Manager - 多实例管理系统

## 🎯 功能

支持同时运行多个Avatar实例，每个实例独立运行，互不影响。

**当前配置**: 最多5个Avatar并发

## 📁 文件结构

```
avatar-manager/
├── config.py           # 配置文件
├── manager.py          # 核心管理模块
├── api.py              # REST API服务
├── monitor.py          # GPU监控模块
├── test_manager.py     # 测试脚本
├── start.sh            # 启动脚本
├── logs/               # 日志目录
└── README.md           # 本文件
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install flask flask-cors psutil nvidia-ml-py3
```

### 2. 启动服务

```bash
cd avatar-manager
./start.sh

# 或手动启动
python3 api.py
```

服务将在端口8607启动。

### 3. 测试功能

```bash
# 基础测试
python3 test_manager.py

# 健康检查
python3 test_manager.py health

# 查看状态
python3 test_manager.py status

# 列出Avatar
python3 test_manager.py list

# 启动Avatar
python3 test_manager.py start test_yongen

# 停止Avatar
python3 test_manager.py stop test_yongen
```

## 📡 API端点

### 健康检查
```bash
GET /health
```

### 启动Avatar
```bash
POST /avatar/start
Content-Type: application/json

{
  "avatar_id": "g_user_1",      # 实例ID（唯一）
  "avatar_name": "g"            # 真实Avatar名称（可共享）
}
```

**说明**: 如果多个用户的`avatar_name`相同，将自动复用同一个实例

### 断开Avatar连接（优雅关闭）
```bash
POST /avatar/disconnect
Content-Type: application/json

{
  "avatar_name": "g"    # 通过真实名称断开
}
```

**说明**: 减少连接计数，只有当连接数为0时才关闭实例

### 停止Avatar
```bash
POST /avatar/stop
Content-Type: application/json

{
  "avatar_id": "test_yongen",
  "force": true    # true=立即关闭，false=检查连接数
}
```

### 列出所有Avatar
```bash
GET /avatar/list
```

### 获取系统状态
```bash
GET /status
```

### 获取Avatar信息
```bash
GET /avatar/info/<avatar_id>
```

### 重启Avatar
```bash
POST /avatar/restart
Content-Type: application/json

{
  "avatar_id": "test_yongen"
}
```

### 停止所有Avatar
```bash
POST /avatar/stop-all
```

## ⚙️ 配置说明

编辑 `config.py` 修改配置：

```python
# 最大Avatar数量
MAX_AVATARS = 5

# 主要使用的GPU
PRIMARY_GPU = 0

# API端口
API_PORT = 8607

# Avatar起始端口
BASE_PORT = 8615
```

## 📊 监控

API提供GPU监控功能：

```bash
curl http://localhost:8607/status
```

返回示例：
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
        "gpu_id": 0,
        "name": "NVIDIA GeForce RTX 3090",
        "memory": {
          "total_gb": 24.0,
          "used_gb": 8.5,
          "free_gb": 15.5,
          "usage_percent": 35.4
        },
        "temperature_celsius": 45
      }
    ]
  }
}
```

## 🔧 故障排查

### 问题1: 启动失败

**可能原因**:
- lip-sync路径不正确
- avatar_id不存在
- GPU不可用

**解决方法**:
```bash
# 检查lip-sync路径
ls ../lip-sync/app.py

# 检查avatar列表
ls ../lip-sync/data/avatars/

# 检查GPU
nvidia-smi
```

### 问题2: 端口被占用

**解决方法**:
```bash
# 修改config.py中的BASE_PORT或API_PORT
# 或关闭占用端口的进程
lsof -i :8607
kill <PID>
```

### 问题3: 显存不足

**解决方法**:
- 减少MAX_AVATARS
- 使用模型量化
- 清理其他GPU进程

## 📝 注意事项

1. **Avatar ID**: 必须在 `lip-sync/data/avatars/` 目录中存在
2. **端口范围**: BASE_PORT 到 BASE_PORT+MAX_AVATARS-1
3. **GPU分配**: 所有Avatar默认使用GPU 0，可在config.py中修改
4. **资源限制**: 每个Avatar约占用4GB显存和5GB内存

## 🎓 使用示例

### Python示例

```python
import requests

BASE_URL = "http://localhost:8607"

# 启动Avatar
response = requests.post(
    f"{BASE_URL}/avatar/start",
    json={"avatar_id": "test_yongen"}
)

if response.status_code == 200:
    data = response.json()
    print(f"启动成功:")
    print(f"  端口: {data['data']['port']}")
    print(f"  WebRTC URL: {data['data']['webrtc_url']}")

# 查看状态
response = requests.get(f"{BASE_URL}/status")
status = response.json()
print(f"运行中: {status['data']['manager']['running']}/5")

# 停止Avatar
requests.post(
    f"{BASE_URL}/avatar/stop",
    json={"avatar_id": "test_yongen"}
)
```

### cURL示例

```bash
# 启动Avatar
curl -X POST http://localhost:8607/avatar/start \
  -H "Content-Type: application/json" \
  -d '{"avatar_id": "test_yongen"}'

# 查看状态
curl http://localhost:8607/status | python3 -m json.tool

# 列出Avatar
curl http://localhost:8607/avatar/list | python3 -m json.tool

# 停止Avatar
curl -X POST http://localhost:8607/avatar/stop \
  -H "Content-Type: application/json" \
  -d '{"avatar_id": "test_yongen"}'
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





