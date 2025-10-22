FROM python:3.10-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建必要的目录
RUN mkdir -p instance uploads static/avatars

# 暴露端口
EXPOSE 8203

# 设置环境变量
ENV WORKERS=4
ENV WORKER_CLASS=gevent

# 启动命令（生产模式 - 使用Gunicorn支持并发）
CMD ["gunicorn", "--config", "gunicorn_config.py", "app:create_app()"]

# 如需开发模式（不支持并发），可以用：
# CMD ["python", "run.py"]

