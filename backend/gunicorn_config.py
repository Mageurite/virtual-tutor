"""Gunicorn配置文件 - 实现真正的并发"""
import multiprocessing
import os

# Worker进程数（根据CPU核心数）
workers = int(os.getenv('WORKERS', multiprocessing.cpu_count() * 2 + 1))

# Worker类型
# - sync: 同步worker（默认，适合CPU密集型）
# - gevent: 协程worker（适合I/O密集型，需要pip install gevent）
# - eventlet: 另一种协程实现（需要pip install eventlet）
worker_class = os.getenv('WORKER_CLASS', 'sync')

# 每个worker的线程数（仅对gthread worker_class有效）
threads = int(os.getenv('THREADS', 1))

# 每个worker的最大并发连接数（仅对gevent/eventlet有效）
worker_connections = 1000

# 绑定地址
bind = '0.0.0.0:8203'

# 超时时间（秒）
timeout = 120

# Keep-alive连接超时
keepalive = 5

# 性能优化
max_requests = 1000  # 处理N个请求后重启worker（防止内存泄漏）
max_requests_jitter = 100  # 随机化重启，避免所有worker同时重启
worker_tmp_dir = '/dev/shm'  # 使用内存文件系统（Linux）

# 日志配置
accesslog = 'logs/backend_access.log'
errorlog = 'logs/backend_error.log'
loglevel = 'info'

# 预加载应用（可以节省内存，但reload时需要重启所有worker）
preload_app = True

# 优雅关闭超时
graceful_timeout = 30

# Hooks
def on_starting(server):
    """服务启动时执行"""
    print(f"🚀 Starting Gunicorn with {workers} {worker_class} workers")
    print(f"📍 Binding to {bind}")
    print(f"⏱️  Timeout: {timeout}s")

def worker_int(worker):
    """Worker被SIGINT中断时"""
    print(f"⚠️  Worker {worker.pid} received INT signal")

def post_worker_init(worker):
    """Worker初始化完成后"""
    print(f"✅ Worker {worker.pid} initialized")





