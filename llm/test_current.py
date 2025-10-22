#!/usr/bin/env python3
"""
测试当前运行的LLM服务
不需要对比，只测试实际性能

使用方法:
    python test_current.py
    python test_current.py "What is deep learning?"
"""

import requests
import time
import json
import sys

def test_llm_service(question="What is machine learning?"):
    """测试LLM服务性能"""
    
    # 先检测哪个服务在运行
    print("\n🔍 检测运行中的LLM服务...")
    
    services = {
        "优化版 (8611)": "http://localhost:8611/chat/stream",
        "原版 (8610)": "http://localhost:8610/chat/stream"
    }
    
    active_service = None
    active_url = None
    
    for name, url in services.items():
        try:
            health_url = url.replace("/chat/stream", "/health")
            r = requests.get(health_url, timeout=2)
            if r.status_code == 200:
                active_service = name
                active_url = url
                print(f"✅ 发现运行中的服务: {name}")
                break
        except:
            continue
    
    if not active_service:
        print("\n❌ 没有发现运行中的LLM服务")
        print("\n请先启动服务:")
        print("  python api_interface_optimized.py &  # 优化版")
        print("  或")
        print("  python api_interface.py &           # 原版")
        return
    
    # 测试性能
    print("\n" + "="*70)
    print(f"🧪 测试: {active_service}")
    print("="*70)
    print(f"问题: {question}")
    print()
    
    payload = {
        "user_id": 1,
        "session_id": 1,
        "input": question
    }
    
    start_time = time.time()
    first_chunk_time = None
    chunks = 0
    content = ""
    
    try:
        with requests.post(active_url, json=payload, stream=True, timeout=60) as response:
            response.raise_for_status()
            
            for line in response.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data:"):
                    continue
                
                try:
                    data = json.loads(line.replace("data: ", ""))
                    
                    if first_chunk_time is None and data.get("status") == "streaming":
                        first_chunk_time = time.time()
                        ttft = first_chunk_time - start_time
                        print(f"⚡ 首字延迟 (TTFT): {ttft:.3f}s")
                    
                    if data.get("status") == "streaming":
                        content += data.get("chunk", "")
                        chunks += 1
                        if chunks % 20 == 0:
                            print(f"   已接收 {chunks} 个chunks...")
                    
                    if data.get("status") == "finished":
                        total_time = time.time() - start_time
                        print(f"✅ 完成!")
                        print(f"   总时间: {total_time:.3f}s")
                        print(f"   总chunks: {chunks}")
                        print(f"   响应长度: {len(content)} 字符")
                        
                        print("\n" + "="*70)
                        print("📊 性能指标")
                        print("="*70)
                        print(f"首字延迟 (TTFT): {ttft:.3f}s")
                        print(f"总时间:         {total_time:.3f}s")
                        print(f"响应速度:       {len(content)/total_time:.1f} 字符/秒")
                        
                        # 评估
                        print("\n🎯 性能评估:")
                        if ttft < 1.0:
                            print(f"  ✅✅✅ 优秀! 首字延迟 {ttft:.2f}s < 1秒")
                        elif ttft < 2.0:
                            print(f"  ✅✅ 良好! 首字延迟 {ttft:.2f}s < 2秒")
                        elif ttft < 3.0:
                            print(f"  ✅ 可接受，首字延迟 {ttft:.2f}s < 3秒")
                        else:
                            print(f"  ⚠️  较慢，首字延迟 {ttft:.2f}s > 3秒")
                        
                        # 响应预览
                        print("\n📄 响应预览:")
                        print("-"*70)
                        preview = content[:300] + "..." if len(content) > 300 else content
                        print(preview)
                        print("-"*70)
                        
                        return
                
                except json.JSONDecodeError:
                    continue
    
    except Exception as e:
        print(f"\n❌ 错误: {e}")

def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "What is machine learning?"
    
    print("\n" + "="*70)
    print("🚀 LLM服务性能测试")
    print("="*70)
    
    test_llm_service(question)
    
    print("\n💡 提示:")
    print("  - 如需对比测试，同时启动两个版本后运行: python compare_latency.py")
    print("  - 查看服务状态: python compare_latency.py --check")
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  测试中断")



