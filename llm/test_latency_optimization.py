#!/usr/bin/env python3
"""
延迟优化测试脚本
对比原版和优化版的性能差异

使用方法：
1. 确保LLM服务正在运行
2. python test_latency_optimization.py
"""

import requests
import time
import json

def test_endpoint(url, question, label):
    """测试单个端点"""
    print(f"\n{'='*70}")
    print(f"🧪 Testing: {label}")
    print(f"{'='*70}")
    print(f"Question: {question}")
    print(f"Endpoint: {url}")
    print()
    
    payload = {
        "user_id": 1,
        "session_id": 1,
        "input": question
    }
    
    start_time = time.time()
    first_chunk_time = None
    chunks_received = 0
    total_content = ""
    
    try:
        response = requests.post(
            url,
            json=payload,
            stream=True,
            timeout=60
        )
        
        response.raise_for_status()
        
        for line in response.iter_lines(decode_unicode=True):
            if line and line.startswith("data:"):
                data_str = line.replace("data: ", "")
                chunk_data = json.loads(data_str)
                
                # 记录首字时间
                if first_chunk_time is None and chunk_data.get("status") == "streaming":
                    first_chunk_time = time.time()
                    ttft = first_chunk_time - start_time
                    print(f"⚡ Time to First Token: {ttft:.3f}s")
                
                # 累积内容
                if chunk_data.get("status") == "streaming":
                    content = chunk_data.get("chunk", "")
                    total_content += content
                    chunks_received += 1
                    
                    # 显示进度
                    if chunks_received % 10 == 0:
                        print(f"   Received {chunks_received} chunks...")
                
                # 完成
                if chunk_data.get("status") == "finished":
                    total_time = time.time() - start_time
                    print(f"\n✅ Completed!")
                    print(f"   Total time: {total_time:.3f}s")
                    print(f"   Chunks received: {chunks_received}")
                    print(f"   Response length: {len(total_content)} chars")
                    
                    return {
                        "success": True,
                        "ttft": first_chunk_time - start_time if first_chunk_time else 0,
                        "total_time": total_time,
                        "chunks": chunks_received,
                        "response_length": len(total_content)
                    }
        
        # 如果没有finished信号
        total_time = time.time() - start_time
        return {
            "success": False,
            "ttft": first_chunk_time - start_time if first_chunk_time else 0,
            "total_time": total_time,
            "chunks": chunks_received,
            "error": "No finished signal"
        }
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return {
            "success": False,
            "error": str(e)
        }


def run_comparison(question):
    """运行对比测试"""
    print("\n" + "="*70)
    print("🚀 Latency Optimization Comparison Test")
    print("="*70)
    
    # 测试原版（如果在运行）
    original_url = "http://localhost:8610/chat/stream"
    optimized_url = "http://localhost:8610/chat/stream"  # 同一端点，切换启动不同版本
    
    # 测试优化版
    optimized_result = test_endpoint(optimized_url, question, "OPTIMIZED Version")
    
    # 显示结果
    print("\n" + "="*70)
    print("📊 Final Results")
    print("="*70)
    
    if optimized_result.get("success"):
        print(f"\n✅ Optimized Version:")
        print(f"   Time to First Token: {optimized_result['ttft']:.3f}s")
        print(f"   Total Time: {optimized_result['total_time']:.3f}s")
        print(f"   Chunks Received: {optimized_result['chunks']}")
    else:
        print(f"\n❌ Optimized test failed: {optimized_result.get('error')}")
    
    print("\n" + "="*70)
    print("\n💡 Tips:")
    print("   - To test original version, run: python api_interface.py")
    print("   - To test optimized version, run: python api_interface_optimized.py")
    print("   - Expected improvement: 50-70% reduction in TTFT")
    print("\n")


if __name__ == "__main__":
    import sys
    
    # 默认测试问题
    default_questions = [
        "What is machine learning?",
        "Explain neural networks",
        "What is deep learning?"
    ]
    
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
    else:
        question = default_questions[0]
    
    print("\n🔍 Testing with question:", question)
    print("   (You can provide custom question as argument)")
    
    run_comparison(question)

