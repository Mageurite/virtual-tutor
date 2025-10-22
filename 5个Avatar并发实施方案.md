# 5个Avatar并发 - 简化实施方案

## 🎯 需求

**目标**: 支持5个Avatar同时运行，互不影响

---

## 📊 资源需求 vs 现有硬件

### 需求计算

```
5个Avatar需要:
━━━━━━━━━━━━━━━━━━━━━━━
GPU显存:  5 × 4GB = 20GB
系统内存: 5 × 5GB = 25GB
CPU核心:  5 × 2核 = 10核
━━━━━━━━━━━━━━━━━━━━━━━
```

### 你的硬件

```
现有资源:
━━━━━━━━━━━━━━━━━━━━━━━
GPU显存:  48GB (2×24GB)
系统内存: 125GB
CPU核心:  48核
━━━━━━━━━━━━━━━━━━━━━━━
```

### 资源充足度

| 资源 | 需求 | 现有 | 使用率 | 余量 |
|------|------|------|--------|------|
| **GPU显存** | 20GB | 48GB | 42% | ✅✅✅ 58% |
| **内存** | 25GB | 125GB | 20% | ✅✅✅ 80% |
| **CPU** | 10核 | 48核 | 21% | ✅✅✅ 79% |

**结论**: 🎉 硬件**超标3倍**，完全够用！

---

## 🚀 实施方案（简化版）

### 方案1: 单GPU简单方案 ⭐⭐⭐⭐⭐ 最推荐

**架构**:
```
┌─────────────────────────────┐
│      Avatar Manager         │
├─────────────────────────────┤
│                             │
│  GPU 0 (主力)               │
│  ├─ Avatar 1: 老师张 (4GB)  │
│  ├─ Avatar 2: 老师李 (4GB)  │
│  ├─ Avatar 3: 老师王 (4GB)  │
│  ├─ Avatar 4: 老师赵 (4GB)  │
│  └─ Avatar 5: 老师刘 (4GB)  │
│                             │
│  GPU 1 (备用)               │
│  └─ 预留/故障转移            │
│                             │
│  总使用: 20GB/24GB (83%)    │
│  余量: 4GB                   │
└─────────────────────────────┘
```

**优点**:
- ✅ 实现最简单
- ✅ 管理最容易
- ✅ GPU 1作为热备份

**代码示例**:
```python
# avatar_manager.py
class SimpleAvatarManager:
    def __init__(self):
        self.instances = {}
        self.base_port = 8615
        self.primary_gpu = 0  # 主要使用GPU 0
        self.backup_gpu = 1   # GPU 1备用
    
    def start_avatar(self, avatar_id):
        """启动Avatar实例"""
        if len(self.instances) >= 5:
            raise Exception("已达到最大5个Avatar限制")
        
        port = self.base_port + len(self.instances)
        
        # 启动进程，指定GPU
        cmd = [
            'python', 'app.py',
            '--avatar_id', avatar_id,
            '--listenport', str(port),
            '--model', 'musetalk',
            '--gpu_id', str(self.primary_gpu)  # 都用GPU 0
        ]
        
        process = subprocess.Popen(cmd, env={
            'CUDA_VISIBLE_DEVICES': str(self.primary_gpu)
        })
        
        self.instances[avatar_id] = {
            'process': process,
            'port': port,
            'gpu': self.primary_gpu
        }
        
        return port
    
    def stop_avatar(self, avatar_id):
        """停止Avatar实例"""
        if avatar_id in self.instances:
            self.instances[avatar_id]['process'].terminate()
            del self.instances[avatar_id]
    
    def list_avatars(self):
        """列出所有运行中的Avatar"""
        return list(self.instances.keys())
```

---

### 方案2: 双GPU负载均衡 ⭐⭐⭐⭐

**架构**:
```
┌─────────────────────────────┐
│  GPU 0                      │
│  ├─ Avatar 1 (4GB)          │
│  ├─ Avatar 2 (4GB)          │
│  └─ Avatar 3 (4GB)          │
│  使用: 12GB/24GB (50%)      │
├─────────────────────────────┤
│  GPU 1                      │
│  ├─ Avatar 4 (4GB)          │
│  └─ Avatar 5 (4GB)          │
│  使用: 8GB/24GB (33%)       │
└─────────────────────────────┘
```

**优点**:
- ✅ 负载更均衡
- ✅ 性能略好
- ✅ 散热更均匀

**分配策略**:
```python
def allocate_gpu(self):
    """选择负载较低的GPU"""
    gpu0_count = sum(1 for i in self.instances.values() if i['gpu'] == 0)
    gpu1_count = sum(1 for i in self.instances.values() if i['gpu'] == 1)
    
    # 前3个用GPU 0，后2个用GPU 1
    if gpu0_count < 3:
        return 0
    else:
        return 1
```

---

## 🛠️ 实施步骤（超简化）

### 阶段1: 准备工作 (1天)

```bash
# 1. 创建项目目录
cd /workspace/murphy/capstone-project-25t3-9900-virtual-tutor-phase-2
mkdir -p avatar-manager

# 2. 安装依赖（如果需要）
pip install psutil pynvml

# 3. 测试GPU
nvidia-smi  # 确认两个GPU都可见
```

### 阶段2: 创建管理器 (2-3天)

**文件结构**:
```
avatar-manager/
├── manager.py          # 核心管理逻辑
├── config.py           # 配置文件
├── monitor.py          # 监控
└── api.py              # REST API接口
```

**核心代码** (`manager.py`):
```python
import subprocess
import os
import signal
from typing import Dict

class AvatarManager:
    def __init__(self, max_instances=5, primary_gpu=0):
        self.max_instances = max_instances
        self.primary_gpu = primary_gpu
        self.instances: Dict[str, dict] = {}
        self.base_port = 8615
    
    def start(self, avatar_id: str) -> dict:
        """启动Avatar"""
        # 检查限制
        if len(self.instances) >= self.max_instances:
            raise Exception(f"已达到最大限制: {self.max_instances}个")
        
        # 检查是否已存在
        if avatar_id in self.instances:
            return self.get_info(avatar_id)
        
        # 分配端口
        port = self.base_port + len(self.instances)
        
        # 启动进程
        env = os.environ.copy()
        env['CUDA_VISIBLE_DEVICES'] = str(self.primary_gpu)
        
        cmd = [
            'python', 'app.py',
            '--avatar_id', avatar_id,
            '--listenport', str(port),
            '--model', 'musetalk',
            '--max_session', '4'
        ]
        
        process = subprocess.Popen(
            cmd,
            cwd='../lip-sync',
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # 保存实例信息
        self.instances[avatar_id] = {
            'pid': process.pid,
            'port': port,
            'gpu': self.primary_gpu,
            'process': process
        }
        
        print(f"✅ Avatar '{avatar_id}' 启动成功")
        print(f"   PID: {process.pid}")
        print(f"   Port: {port}")
        print(f"   GPU: {self.primary_gpu}")
        
        return self.get_info(avatar_id)
    
    def stop(self, avatar_id: str):
        """停止Avatar"""
        if avatar_id not in self.instances:
            raise Exception(f"Avatar '{avatar_id}' 不存在")
        
        instance = self.instances[avatar_id]
        
        # 优雅关闭
        try:
            os.kill(instance['pid'], signal.SIGTERM)
            instance['process'].wait(timeout=10)
        except:
            # 强制关闭
            os.kill(instance['pid'], signal.SIGKILL)
        
        del self.instances[avatar_id]
        print(f"✅ Avatar '{avatar_id}' 已停止")
    
    def get_info(self, avatar_id: str) -> dict:
        """获取Avatar信息"""
        if avatar_id not in self.instances:
            return None
        
        instance = self.instances[avatar_id]
        return {
            'avatar_id': avatar_id,
            'port': instance['port'],
            'gpu': instance['gpu'],
            'pid': instance['pid'],
            'webrtc_url': f'http://localhost:{instance["port"]}/offer'
        }
    
    def list_all(self) -> list:
        """列出所有Avatar"""
        return [self.get_info(aid) for aid in self.instances.keys()]
    
    def get_status(self) -> dict:
        """获取系统状态"""
        return {
            'running': len(self.instances),
            'max': self.max_instances,
            'available': self.max_instances - len(self.instances),
            'avatars': self.list_all()
        }
```

### 阶段3: 创建REST API (1天)

**API服务** (`api.py`):
```python
from flask import Flask, request, jsonify
from manager import AvatarManager

app = Flask(__name__)
manager = AvatarManager(max_instances=5)

@app.route('/avatar/start', methods=['POST'])
def start_avatar():
    """启动Avatar"""
    avatar_id = request.json.get('avatar_id')
    
    try:
        info = manager.start(avatar_id)
        return jsonify({
            'status': 'success',
            'data': info
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

@app.route('/avatar/stop', methods=['POST'])
def stop_avatar():
    """停止Avatar"""
    avatar_id = request.json.get('avatar_id')
    
    try:
        manager.stop(avatar_id)
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

@app.route('/avatar/list', methods=['GET'])
def list_avatars():
    """列出所有Avatar"""
    return jsonify({
        'status': 'success',
        'data': manager.list_all()
    })

@app.route('/avatar/status', methods=['GET'])
def get_status():
    """系统状态"""
    return jsonify({
        'status': 'success',
        'data': manager.get_status()
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8607)
```

### 阶段4: 集成到Backend (1-2天)

**修改Backend路由** (`backend/routes/avatar.py`):
```python
import requests

AVATAR_MANAGER_URL = "http://localhost:8607"

@avatar_bp.route("/avatar/connect", methods=["POST"])
@jwt_required()
def connect_avatar():
    """用户连接Avatar"""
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
            'avatar_id': avatar_id,
            'port': data['port'],
            'webrtc_url': data['webrtc_url']
        })
    else:
        return jsonify({
            'status': 'error',
            'message': response.json().get('message')
        }), 400
```

### 阶段5: 修改Frontend (1天)

**Frontend连接逻辑** (`frontend/src/services/avatarService.js`):
```javascript
async connectAvatar(avatarId) {
  // 1. 请求Backend分配Avatar
  const response = await api.post('/avatar/connect', {
    avatar_id: avatarId
  });
  
  if (response.data.status === 'success') {
    const { webrtc_url, port } = response.data;
    
    // 2. 连接到分配的WebRTC端点
    await this.connectWebRTC(webrtc_url);
    
    return {
      success: true,
      port: port
    };
  } else {
    throw new Error(response.data.message);
  }
}
```

---

## 📅 实施时间表

```
总时间: 6-9天（1-1.5周）

Day 1:    准备环境，测试GPU
Day 2-4:  创建Avatar Manager
Day 5:    创建REST API
Day 6-7:  集成Backend
Day 8:    修改Frontend
Day 9:    测试验证

比原计划的2-3周快多了！
```

---

## 💰 成本

```
硬件投资: $0 (使用现有)
软件成本: $0 (开源方案)
开发时间: 1-1.5周
月运营: ~$50 (电费+网络)

总计: 几乎0成本！
```

---

## 🧪 测试验证

### 测试1: 启动5个Avatar

```bash
# 启动管理器
python avatar-manager/api.py

# 测试启动
curl -X POST http://localhost:8607/avatar/start \
  -H "Content-Type: application/json" \
  -d '{"avatar_id": "teacher1"}'

curl -X POST http://localhost:8607/avatar/start \
  -d '{"avatar_id": "teacher2"}'

# ... 启动到5个

# 查看状态
curl http://localhost:8607/avatar/status
```

### 测试2: GPU使用监控

```bash
# 持续监控GPU
watch -n 1 nvidia-smi

# 应该看到:
# GPU 0: 20GB/24GB (5个Avatar)
# GPU 1: 0GB/24GB (空闲)
```

### 测试3: 用户并发连接

```python
# 模拟5个用户同时连接不同Avatar
import concurrent.futures

def connect_user(avatar_id):
    response = requests.post(
        'http://localhost:8203/api/avatar/connect',
        headers={'Authorization': f'Bearer {token}'},
        json={'avatar_id': avatar_id}
    )
    return response.json()

# 并发测试
avatars = ['teacher1', 'teacher2', 'teacher3', 'teacher4', 'teacher5']
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(connect_user, avatars))

# 验证：每个用户应该连接到不同的端口
ports = [r['port'] for r in results]
assert len(set(ports)) == 5  # 5个不同的端口
```

---

## 📊 系统容量

### 实际服务能力

```
5个Avatar:
  └─ 每个支持30个学生
     └─ 总计: 150个学生同时在线

资源使用:
  GPU 0: 20GB/24GB (83%)
  GPU 1: 0GB/24GB (0%) - 备用
  内存:  25GB/125GB (20%)
  CPU:   10核/48核 (21%)

余量: 非常充足 ✅
```

---

## 💡 优化建议

### 1. 预加载常用Avatar

```python
# 系统启动时预加载
PRELOAD_AVATARS = ['teacher1', 'teacher2', 'teacher3']

for avatar_id in PRELOAD_AVATARS:
    manager.start(avatar_id)

# 好处: 用户连接无延迟
```

### 2. 自动清理空闲实例

```python
import time

class AvatarManager:
    def __init__(self):
        self.last_activity = {}  # 记录最后活动时间
        self.idle_timeout = 1800  # 30分钟无活动自动关闭
    
    def cleanup_idle(self):
        """清理空闲实例"""
        now = time.time()
        for avatar_id, last_time in list(self.last_activity.items()):
            if now - last_time > self.idle_timeout:
                self.stop(avatar_id)
                print(f"🗑️ 清理空闲Avatar: {avatar_id}")
```

### 3. 健康检查

```python
def health_check(self):
    """检查所有实例健康状态"""
    for avatar_id, instance in self.instances.items():
        # 检查进程是否存活
        if instance['process'].poll() is not None:
            print(f"⚠️ Avatar {avatar_id} 异常退出，正在重启...")
            self.stop(avatar_id)
            self.start(avatar_id)
```

---

## ⚠️ 注意事项

### 1. 端口管理

```
Avatar 1: 8615
Avatar 2: 8616
Avatar 3: 8617
Avatar 4: 8618
Avatar 5: 8619

确保这些端口未被占用
```

### 2. GPU温度监控

```python
import pynvml

def monitor_temperature():
    pynvml.nvmlInit()
    handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    temp = pynvml.nvmlDeviceGetTemperature(handle, 0)
    
    if temp > 80:
        print(f"⚠️ GPU温度过高: {temp}°C")
        # 可以选择停止新的Avatar启动
```

---

## 🎉 总结

### 你的优势

```
✅ 硬件超标3倍
✅ 实施非常简单
✅ 无需额外投资
✅ 1-1.5周即可完成
✅ 系统稳定可靠
```

### 对比大规模方案

| 项目 | 5个Avatar | 10-30个Avatar |
|------|----------|---------------|
| **复杂度** | ⭐⭐ 简单 | ⭐⭐⭐⭐ 复杂 |
| **开发时间** | 1-1.5周 | 4-6周 |
| **硬件需求** | ✅ 现有完全够 | ⚠️ 需要优化 |
| **维护成本** | 低 | 中高 |

### 推荐行动

```
1. 采用方案1（单GPU简单方案）
2. 预计1-1.5周完成
3. 无需额外投资
4. 立即开始实施
```

---

**评估日期**: 2025-10-21  
**目标**: 5个Avatar并发  
**硬件状态**: ✅ 完美（超标3倍）  
**推荐方案**: 单GPU简单方案  
**预计时间**: 1-1.5周





