"""Gunicorn配置文件 - LLM服务并发支持"""
import multiprocessing
import os

# Worker进程数
# LLM服务比较占资源，worker不要太多
workers = int(os.getenv('WORKERS', 2))  # 默认2个worker

# Worker类型
# 使用sync而不是gevent，因为LLM处理是CPU密集型
worker_class = os.getenv('WORKER_CLASS', 'sync')

# 线程数（每个worker）
threads = int(os.getenv('THREADS', 2))  # 每个worker 2个线程

# 绑定地址
bind = '0.0.0.0:8611'

# 超时时间（LLM响应较慢，需要长超时）
timeout = 180  # 3分钟

# Keep-alive
keepalive = 5

# 性能优化
max_requests = 100  # LLM服务处理100个请求后重启worker
max_requests_jitter = 20
worker_tmp_dir = '/dev/shm'

# 日志
accesslog = 'logs/llm_access.log'
errorlog = 'logs/llm_error.log'
loglevel = 'info'

# 预加载应用（共享模型内存）
preload_app = True

# 优雅关闭超时
graceful_timeout = 60

# Hooks
def on_starting(server):
    """服务启动时执行"""
    print(f"\n🚀 Starting LLM Service with Gunicorn")
    print(f"   Workers: {workers} ({worker_class})")
    print(f"   Threads per worker: {threads}")
    print(f"   Binding to {bind}")
    print(f"   Timeout: {timeout}s\n")

def post_worker_init(worker):
    """Worker初始化完成后"""
    print(f"✅ Worker {worker.pid} initialized")

def worker_exit(server, worker):
    """Worker退出时"""
    print(f"⚠️  Worker {worker.pid} exiting")





