#!/usr/bin/env python3
"""
真实用户场景并发测试
模拟多个用户同时登录并发送问题
"""

import requests
import threading
import time
from datetime import datetime
import json

# 配置
BACKEND_URL = "http://localhost:8203"
FRONTEND_URL = "http://localhost:3000"

# 测试用户（需要提前在系统中注册）
TEST_USERS = [
    {"email": "test1@example.com", "password": "password123"},
    {"email": "test2@example.com", "password": "password123"},
    {"email": "test3@example.com", "password": "password123"},
]

# 测试问题
TEST_QUESTIONS = [
    "What is machine learning?",
    "Explain neural networks",
    "What is deep learning?",
]

class UserSimulator:
    """模拟一个真实用户"""
    
    def __init__(self, user_id, email, password):
        self.user_id = user_id
        self.email = email
        self.password = password
        self.token = None
        self.session_id = None
        self.results = []
    
    def login(self):
        """登录获取token"""
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/login",
                json={"email": self.email, "password": self.password},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                self.token = data.get("access_token") or data.get("token")
                print(f"👤 用户{self.user_id} ({self.email}) 登录成功")
                return True
            else:
                print(f"❌ 用户{self.user_id} 登录失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 用户{self.user_id} 登录异常: {e}")
            return False
    
    def send_question(self, question):
        """发送问题"""
        if not self.token:
            print(f"❌ 用户{self.user_id} 未登录")
            return
        
        start_time = time.time()
        first_response_time = None
        total_chunks = 0
        
        print(f"📤 用户{self.user_id} 发送问题: {question[:30]}...")
        
        try:
            # 创建session
            session_response = requests.post(
                f"{BACKEND_URL}/api/chat/sessions",
                headers={"Authorization": f"Bearer {self.token}"},
                json={"title": f"Test Session {self.user_id}"},
                timeout=10
            )
            
            if session_response.status_code == 200:
                self.session_id = session_response.json().get("session_id")
            else:
                # 如果创建失败，使用默认session_id
                self.session_id = self.user_id
            
            # 发送聊天请求
            response = requests.post(
                f"{BACKEND_URL}/api/chat",
                headers={"Authorization": f"Bearer {self.token}"},
                json={
                    "message": question,
                    "session_id": self.session_id
                },
                stream=True,
                timeout=60
            )
            
            if response.status_code != 200:
                print(f"❌ 用户{self.user_id} 请求失败: {response.status_code}")
                return
            
            # 读取流式响应
            for line in response.iter_lines():
                if not first_response_time:
                    first_response_time = time.time() - start_time
                    print(f"⚡ 用户{self.user_id} 首次响应: {first_response_time:.2f}秒")
                
                if line:
                    total_chunks += 1
            
            total_time = time.time() - start_time
            
            result = {
                "user_id": self.user_id,
                "question": question,
                "first_response": first_response_time,
                "total_time": total_time,
                "chunks": total_chunks,
                "success": True
            }
            
            self.results.append(result)
            print(f"✅ 用户{self.user_id} 完成: 总耗时 {total_time:.2f}秒, {total_chunks}块数据")
            
        except Exception as e:
            print(f"❌ 用户{self.user_id} 异常: {e}")
            self.results.append({
                "user_id": self.user_id,
                "question": question,
                "success": False,
                "error": str(e)
            })


def test_sequential():
    """串行测试 - 一个接一个"""
    print("\n" + "="*70)
    print("📌 测试1: 串行测试（一个接一个）")
    print("="*70)
    
    users = [UserSimulator(i+1, user["email"], user["password"]) 
             for i, user in enumerate(TEST_USERS[:2])]
    
    # 登录
    for user in users:
        if not user.login():
            print("⚠️  登录失败，跳过测试")
            return
    
    print("\n⏱️  开始串行测试...")
    start_time = time.time()
    
    # 串行发送问题
    for i, user in enumerate(users):
        user.send_question(TEST_QUESTIONS[i])
    
    total_time = time.time() - start_time
    
    print(f"\n📊 串行测试结果:")
    print(f"   总耗时: {total_time:.2f}秒")
    print(f"   用户数: {len(users)}")
    

def test_concurrent():
    """并发测试 - 同时进行"""
    print("\n" + "="*70)
    print("📌 测试2: 并发测试（同时发送）")
    print("="*70)
    
    users = [UserSimulator(i+1, user["email"], user["password"]) 
             for i, user in enumerate(TEST_USERS[:2])]
    
    # 登录
    for user in users:
        if not user.login():
            print("⚠️  登录失败，跳过测试")
            return
    
    print("\n⏱️  开始并发测试...")
    start_time = time.time()
    
    # 创建线程并发发送问题
    threads = []
    for i, user in enumerate(users):
        thread = threading.Thread(
            target=user.send_question,
            args=(TEST_QUESTIONS[i],)
        )
        threads.append(thread)
    
    # 同时启动所有线程
    print("\n🚀 同时发送所有请求...")
    for thread in threads:
        thread.start()
    
    # 等待所有完成
    for thread in threads:
        thread.join()
    
    total_time = time.time() - start_time
    
    print(f"\n📊 并发测试结果:")
    print(f"   总耗时: {total_time:.2f}秒")
    print(f"   用户数: {len(users)}")
    
    # 分析首次响应时间
    first_responses = [r["first_response"] for u in users for r in u.results if r.get("first_response")]
    if first_responses:
        print(f"\n   首次响应时间:")
        for i, ft in enumerate(first_responses):
            print(f"      用户{i+1}: {ft:.2f}秒")
        
        # 判断是否真正并发
        time_diff = max(first_responses) - min(first_responses)
        if time_diff < 2:
            print(f"\n   ✅ 响应时间差异: {time_diff:.2f}秒 - 真正的并发！")
        else:
            print(f"\n   ⚠️  响应时间差异: {time_diff:.2f}秒 - 可能是串行")


def test_health_concurrent():
    """简单的健康检查并发测试"""
    print("\n" + "="*70)
    print("📌 测试3: 健康检查端点并发测试")
    print("="*70)
    
    num_requests = 20
    
    def send_health_check(i):
        start = time.time()
        try:
            response = requests.get(f"{BACKEND_URL}/api/health", timeout=5)
            duration = time.time() - start
            return {
                "id": i,
                "status": response.status_code,
                "duration": duration,
                "success": True
            }
        except Exception as e:
            return {
                "id": i,
                "success": False,
                "error": str(e)
            }
    
    print(f"\n🚀 同时发送 {num_requests} 个请求...")
    start_time = time.time()
    
    threads = []
    results = [None] * num_requests
    
    for i in range(num_requests):
        thread = threading.Thread(
            target=lambda idx: results.__setitem__(idx, send_health_check(idx)),
            args=(i,)
        )
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()
    
    total_time = time.time() - start_time
    
    success_count = sum(1 for r in results if r and r["success"])
    
    print(f"\n📊 结果:")
    print(f"   成功: {success_count}/{num_requests}")
    print(f"   总耗时: {total_time:.2f}秒")
    print(f"   QPS: {num_requests/total_time:.1f}")
    
    if total_time < 1:
        print(f"\n   ✅ {num_requests}个请求在{total_time:.2f}秒内完成 - 真正的并发！")
    elif total_time < 3:
        print(f"\n   ✅ 性能良好 - 支持并发")
    else:
        print(f"\n   ⚠️  耗时较长 - 可能不支持并发")


def main():
    print("="*70)
    print("🧪 真实用户场景并发测试")
    print("="*70)
    print(f"\nBackend: {BACKEND_URL}")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 检查Backend是否运行
    try:
        response = requests.get(f"{BACKEND_URL}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend服务正常\n")
        else:
            print(f"⚠️  Backend返回状态码: {response.status_code}\n")
    except Exception as e:
        print(f"❌ Backend服务不可用: {e}")
        print("\n请先启动Backend服务:")
        print("  cd backend && ./start_production.sh")
        return
    
    # 运行测试
    print("\n提示: 这些测试需要预先注册的测试账号")
    print("如果没有测试账号，请使用测试3（健康检查测试）\n")
    
    choice = input("选择测试:\n  1. 健康检查并发测试（无需登录）\n  2. 真实用户并发测试（需要账号）\n  3. 全部测试\n\n请选择 (默认: 1): ").strip() or "1"
    
    if choice == "1":
        test_health_concurrent()
    elif choice == "2":
        test_concurrent()
    elif choice == "3":
        test_health_concurrent()
        test_concurrent()
    
    print("\n" + "="*70)
    print("✅ 测试完成")
    print("="*70)


if __name__ == "__main__":
    main()





