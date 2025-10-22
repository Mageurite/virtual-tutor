#!/usr/bin/env python3
"""
并发能力测试脚本

测试Flask应用在不同部署方式下的并发性能
"""

import requests
import concurrent.futures
import time
from datetime import datetime
import statistics
import sys

def test_endpoint(url, timeout=30):
    """测试单个请求"""
    start_time = time.time()
    try:
        response = requests.get(url, timeout=timeout)
        duration = time.time() - start_time
        return {
            'success': response.status_code == 200,
            'status_code': response.status_code,
            'duration': duration,
            'error': None
        }
    except Exception as e:
        duration = time.time() - start_time
        return {
            'success': False,
            'status_code': None,
            'duration': duration,
            'error': str(e)
        }

def run_concurrent_test(url, num_requests=100, max_workers=10):
    """运行并发测试"""
    print(f"\n{'='*60}")
    print(f"🔍 并发测试")
    print(f"{'='*60}")
    print(f"测试URL: {url}")
    print(f"总请求数: {num_requests}")
    print(f"并发数: {max_workers}")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\n执行中...")
    
    start_time = time.time()
    
    # 并发执行请求
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(test_endpoint, url) for _ in range(num_requests)]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]
    
    total_time = time.time() - start_time
    
    # 统计结果
    success_results = [r for r in results if r['success']]
    failed_results = [r for r in results if not r['success']]
    durations = [r['duration'] for r in success_results]
    
    # 打印结果
    print(f"\n{'='*60}")
    print(f"📊 测试结果")
    print(f"{'='*60}")
    print(f"✅ 成功请求: {len(success_results)}/{num_requests} ({len(success_results)/num_requests*100:.1f}%)")
    print(f"❌ 失败请求: {len(failed_results)}")
    
    if durations:
        print(f"\n⏱️  响应时间统计:")
        print(f"   平均: {statistics.mean(durations):.3f}s")
        print(f"   最小: {min(durations):.3f}s")
        print(f"   最大: {max(durations):.3f}s")
        print(f"   中位数: {statistics.median(durations):.3f}s")
        if len(durations) > 1:
            print(f"   标准差: {statistics.stdev(durations):.3f}s")
    
    print(f"\n🚀 性能指标:")
    print(f"   总耗时: {total_time:.3f}s")
    print(f"   QPS (每秒请求数): {num_requests/total_time:.1f}")
    print(f"   吞吐量: {len(success_results)/total_time:.1f} req/s")
    
    if failed_results:
        print(f"\n⚠️  失败原因:")
        error_counts = {}
        for r in failed_results:
            error = r['error'] or f"HTTP {r['status_code']}"
            error_counts[error] = error_counts.get(error, 0) + 1
        for error, count in error_counts.items():
            print(f"   - {error}: {count}次")
    
    print(f"{'='*60}\n")
    
    return {
        'total_requests': num_requests,
        'success_count': len(success_results),
        'failed_count': len(failed_results),
        'total_time': total_time,
        'qps': num_requests/total_time,
        'avg_duration': statistics.mean(durations) if durations else 0
    }

def compare_deployments():
    """对比不同部署方式的性能"""
    print("=" * 60)
    print("🎯 Backend并发性能测试")
    print("=" * 60)
    print("\n此脚本用于测试不同部署方式下的并发能力")
    print("\n测试前请确保Backend服务已启动！")
    print("  - 开发模式: python run.py")
    print("  - 生产模式: ./start_production.sh")
    
    base_url = input("\n请输入Backend URL (默认: http://localhost:8203): ").strip()
    if not base_url:
        base_url = "http://localhost:8203"
    
    # 检查服务是否可用
    print(f"\n检查服务可用性...")
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        print(f"✅ 服务正常 (HTTP {response.status_code})")
    except Exception as e:
        print(f"❌ 服务不可用: {e}")
        print(f"\n请先启动Backend服务！")
        sys.exit(1)
    
    # 选择测试场景
    print("\n" + "=" * 60)
    print("选择测试场景:")
    print("  1. 轻度测试 (50请求, 5并发)")
    print("  2. 中度测试 (100请求, 10并发) [推荐]")
    print("  3. 重度测试 (200请求, 20并发)")
    print("  4. 极限测试 (500请求, 50并发)")
    print("  5. 自定义")
    print("=" * 60)
    
    choice = input("\n请选择 (默认: 2): ").strip() or "2"
    
    test_configs = {
        "1": (50, 5),
        "2": (100, 10),
        "3": (200, 20),
        "4": (500, 50),
    }
    
    if choice in test_configs:
        num_requests, max_workers = test_configs[choice]
    elif choice == "5":
        num_requests = int(input("请求总数: "))
        max_workers = int(input("并发数: "))
    else:
        print("无效选择，使用默认配置")
        num_requests, max_workers = 100, 10
    
    # 运行测试
    result = run_concurrent_test(
        f"{base_url}/api/health",
        num_requests=num_requests,
        max_workers=max_workers
    )
    
    # 性能评价
    print("📈 性能评价:")
    qps = result['qps']
    if qps < 10:
        rating = "❌ 差 (可能使用Flask开发服务器)"
        suggestion = "建议使用Gunicorn生产部署"
    elif qps < 30:
        rating = "⚠️  一般 (可能使用sync workers)"
        suggestion = "建议使用gevent workers提高并发"
    elif qps < 80:
        rating = "✅ 良好 (基本满足生产需求)"
        suggestion = "可以考虑增加worker数量进一步优化"
    else:
        rating = "🎉 优秀 (高性能配置)"
        suggestion = "性能表现出色！"
    
    print(f"   评级: {rating}")
    print(f"   建议: {suggestion}")
    print()

def quick_test():
    """快速测试（10个请求，2个并发）"""
    print("🚀 快速测试模式\n")
    
    base_url = "http://localhost:8203"
    
    # 检查服务
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        print(f"✅ Backend服务正常\n")
    except Exception as e:
        print(f"❌ Backend服务不可用: {e}")
        print(f"请先启动Backend服务！")
        sys.exit(1)
    
    # 运行快速测试
    result = run_concurrent_test(
        f"{base_url}/api/health",
        num_requests=10,
        max_workers=2
    )

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "quick":
        quick_test()
    else:
        compare_deployments()





