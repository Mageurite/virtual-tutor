#!/usr/bin/env python3
"""
快速延迟测试脚本
无需交互，快速测试LLM和主要服务的延迟
"""

import sys
import os
from test_e2e_latency import E2ELatencyTester
from test_service_latency import ServiceLatencyTester

def quick_test():
    """运行快速测试"""
    print("\n" + "="*70)
    print("  🚀 快速延迟测试")
    print("="*70)
    
    # 默认测试消息
    test_message = "What is machine learning?"
    
    print(f"\n📝 使用默认测试消息: '{test_message}'")
    print("⏳ 开始测试...\n")
    
    # 1. 测试LLM First Token延迟
    print("-"*70)
    print("  [1/2] 测试 LLM First Token 延迟")
    print("-"*70)
    
    e2e_tester = E2ELatencyTester(output_dir="output")
    llm_result = e2e_tester.test_llm_streaming_latency(test_message)
    
    # 2. 测试服务健康状态
    print("\n" + "-"*70)
    print("  [2/2] 测试服务健康状态")
    print("-"*70)
    
    service_tester = ServiceLatencyTester(output_dir="output")
    
    services_to_test = ['backend', 'llm', 'lip_sync', 'tts_edge']
    service_results = {}
    
    for service_key in services_to_test:
        result = service_tester.test_service_health(service_key)
        service_results[service_key] = result
    
    # 生成快速报告
    print("\n" + "="*70)
    print("  📊 测试摘要")
    print("="*70)
    
    # LLM结果
    if llm_result.get('success'):
        print(f"\n✅ LLM测试成功:")
        print(f"   - First Token延迟: {llm_result['first_token_latency']*1000:.2f} ms")
        print(f"   - 总响应时间: {llm_result['total_latency']*1000:.2f} ms")
        print(f"   - 生成速度: {llm_result['generation_speed']:.2f} 字符/秒")
    else:
        print(f"\n❌ LLM测试失败: {llm_result.get('error')}")
    
    # 服务健康状态
    print(f"\n📡 服务状态:")
    online_count = 0
    total_count = len(service_results)
    
    for service_key, result in service_results.items():
        service_name = service_tester.services[service_key]['name']
        if result.get('online'):
            status = "✅ 在线"
            online_count += 1
            latency = result.get('avg_latency', 0) * 1000
            print(f"   {status} - {service_name} ({latency:.2f} ms)")
        else:
            status = "❌ 离线"
            print(f"   {status} - {service_name}")
    
    print(f"\n   在线服务: {online_count}/{total_count}")
    
    # 保存快速测试结果
    import json
    from datetime import datetime
    
    quick_results = {
        'timestamp': datetime.now().isoformat(),
        'test_message': test_message,
        'llm': llm_result,
        'services': service_results
    }
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join("output", f"quick_test_{timestamp}.json")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(quick_results, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 结果已保存到: {output_file}")
    print("\n" + "="*70 + "\n")
    
    return quick_results


if __name__ == "__main__":
    try:
        quick_test()
    except KeyboardInterrupt:
        print("\n\n⚠️  测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

