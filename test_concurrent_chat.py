#!/usr/bin/env python3
"""测试真实聊天的并发能力"""
import requests
import threading
import time
from datetime import datetime

def send_chat(user_num, token):
    """发送聊天请求"""
    url = "http://localhost:8611/chat/stream"
    
    payload = {
        "user_id": user_num,
        "session_id": user_num,
        "input": f"User {user_num}: What is AI?"
    }
    
    print(f"⏰ [{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] 用户{user_num} 发送请求...")
    start = time.time()
    first_chunk = None
    
    try:
        response = requests.post(url, json=payload, stream=True, timeout=60)
        
        for line in response.iter_lines():
            if first_chunk is None:
                first_chunk = time.time() - start
                print(f"✨ [{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] 用户{user_num} 首次响应: {first_chunk:.2f}秒")
            if line:
                pass  # 处理数据块
        
        total = time.time() - start
        print(f"✅ [{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] 用户{user_num} 完成: {total:.2f}秒")
        
    except Exception as e:
        print(f"❌ [{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] 用户{user_num} 错误: {e}")

print("="*70)
print("🧪 测试LLM并发处理")
print("="*70)
print("\n如果支持并发：两个用户几乎同时得到首次响应")
print("如果不支持并发：用户2要等用户1完全完成才开始\n")

# 创建两个线程模拟两个用户
threads = []
for i in range(1, 3):
    thread = threading.Thread(target=send_chat, args=(i, None))
    threads.append(thread)

print("🚀 同时发送2个请求...\n")
start_time = time.time()

for thread in threads:
    thread.start()

for thread in threads:
    thread.join()

total_time = time.time() - start_time
print(f"\n📊 总耗时: {total_time:.2f}秒")
print("="*70)
