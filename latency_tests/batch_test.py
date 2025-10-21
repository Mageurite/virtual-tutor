#!/usr/bin/env python3
"""
批量延迟测试脚本
测试多个问题，生成对比报告
"""

import sys
import os
import json
import time
from datetime import datetime
from test_e2e_latency import E2ELatencyTester

def batch_test(test_messages=None, output_dir="output"):
    """
    批量测试多个消息的延迟
    
    Args:
        test_messages: 测试消息列表
        output_dir: 输出目录
    """
    if test_messages is None:
        test_messages = [
            "Hello",
            "What is AI?",
            "Explain machine learning in simple terms.",
            "What are the differences between supervised and unsupervised learning?",
            "Can you explain how neural networks work and what are the key components of a deep learning model?"
        ]
    
    print("\n" + "="*70)
    print("  🚀 批量延迟测试")
    print("="*70)
    print(f"\n📝 将测试 {len(test_messages)} 个消息")
    print(f"📂 输出目录: {output_dir}\n")
    
    # 创建测试器
    tester = E2ELatencyTester(backend_url="http://localhost:8203", output_dir=output_dir)
    
    # 存储所有结果
    all_results = []
    
    for i, message in enumerate(test_messages, 1):
        print("-"*70)
        print(f"  测试 {i}/{len(test_messages)}")
        print("-"*70)
        print(f"  消息: '{message}'")
        print(f"  长度: {len(message)} 字符\n")
        
        # 运行测试
        result = tester.test_llm_streaming_latency(message)
        
        if result.get('success'):
            all_results.append({
                'message': message,
                'message_length': len(message),
                'first_token_latency': result['first_token_latency'],
                'total_latency': result['total_latency'],
                'generation_speed': result['generation_speed'],
                'total_chars': result['total_chars']
            })
            
            print(f"\n  ✅ 测试完成")
            print(f"     First Token: {result['first_token_latency']*1000:.2f} ms")
            print(f"     总时间: {result['total_latency']*1000:.2f} ms")
        else:
            print(f"\n  ❌ 测试失败: {result.get('error')}")
            all_results.append({
                'message': message,
                'message_length': len(message),
                'error': result.get('error')
            })
        
        # 避免请求过快
        if i < len(test_messages):
            print(f"\n  ⏳ 等待 2 秒...\n")
            time.sleep(2)
    
    # 生成对比报告
    generate_comparison_report(all_results, output_dir)
    
    return all_results


def generate_comparison_report(results, output_dir):
    """生成对比报告"""
    print("\n" + "="*70)
    print("  📊 批量测试对比报告")
    print("="*70)
    
    # 过滤成功的结果
    successful_results = [r for r in results if 'error' not in r]
    failed_results = [r for r in results if 'error' in r]
    
    if not successful_results:
        print("\n  ❌ 所有测试都失败了")
        return
    
    # 计算统计数据
    ttfts = [r['first_token_latency'] for r in successful_results]
    total_times = [r['total_latency'] for r in successful_results]
    speeds = [r['generation_speed'] for r in successful_results]
    
    avg_ttft = sum(ttfts) / len(ttfts)
    min_ttft = min(ttfts)
    max_ttft = max(ttfts)
    
    avg_total = sum(total_times) / len(total_times)
    min_total = min(total_times)
    max_total = max(total_times)
    
    avg_speed = sum(speeds) / len(speeds)
    
    print(f"\n  测试数量: {len(results)}")
    print(f"  成功: {len(successful_results)}")
    print(f"  失败: {len(failed_results)}")
    
    print(f"\n  📈 First Token延迟 (TTFT):")
    print(f"     平均: {avg_ttft*1000:.2f} ms")
    print(f"     最小: {min_ttft*1000:.2f} ms")
    print(f"     最大: {max_ttft*1000:.2f} ms")
    
    print(f"\n  ⏱️  总响应时间:")
    print(f"     平均: {avg_total*1000:.2f} ms")
    print(f"     最小: {min_total*1000:.2f} ms")
    print(f"     最大: {max_total*1000:.2f} ms")
    
    print(f"\n  🚀 生成速度:")
    print(f"     平均: {avg_speed:.2f} 字符/秒")
    
    # 详细结果表格
    print(f"\n  📋 详细结果:")
    print(f"  {'序号':<4} {'消息长度':<10} {'TTFT(ms)':<12} {'总时间(ms)':<14} {'速度(字/秒)':<12}")
    print(f"  {'-'*4} {'-'*10} {'-'*12} {'-'*14} {'-'*12}")
    
    for i, r in enumerate(successful_results, 1):
        ttft_ms = r['first_token_latency'] * 1000
        total_ms = r['total_latency'] * 1000
        speed = r['generation_speed']
        msg_len = r['message_length']
        
        print(f"  {i:<4} {msg_len:<10} {ttft_ms:<12.2f} {total_ms:<14.2f} {speed:<12.2f}")
    
    if failed_results:
        print(f"\n  ❌ 失败的测试:")
        for i, r in enumerate(failed_results, 1):
            print(f"     {i}. {r['message'][:50]}... - {r['error']}")
    
    # 保存报告
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # JSON格式
    report = {
        'timestamp': datetime.now().isoformat(),
        'total_tests': len(results),
        'successful': len(successful_results),
        'failed': len(failed_results),
        'statistics': {
            'avg_ttft': avg_ttft,
            'min_ttft': min_ttft,
            'max_ttft': max_ttft,
            'avg_total_time': avg_total,
            'min_total_time': min_total,
            'max_total_time': max_total,
            'avg_speed': avg_speed
        },
        'detailed_results': results
    }
    
    json_file = os.path.join(output_dir, f"batch_test_{timestamp}.json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    # 文本格式
    txt_file = os.path.join(output_dir, f"batch_test_{timestamp}.txt")
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("批量延迟测试对比报告\n")
        f.write("="*70 + "\n\n")
        f.write(f"测试时间: {report['timestamp']}\n")
        f.write(f"测试数量: {len(results)}\n")
        f.write(f"成功: {len(successful_results)}\n")
        f.write(f"失败: {len(failed_results)}\n\n")
        
        f.write("-"*70 + "\n")
        f.write("统计摘要\n")
        f.write("-"*70 + "\n")
        f.write(f"First Token延迟 (TTFT):\n")
        f.write(f"  平均: {avg_ttft*1000:.2f} ms\n")
        f.write(f"  最小: {min_ttft*1000:.2f} ms\n")
        f.write(f"  最大: {max_ttft*1000:.2f} ms\n\n")
        
        f.write(f"总响应时间:\n")
        f.write(f"  平均: {avg_total*1000:.2f} ms\n")
        f.write(f"  最小: {min_total*1000:.2f} ms\n")
        f.write(f"  最大: {max_total*1000:.2f} ms\n\n")
        
        f.write(f"生成速度:\n")
        f.write(f"  平均: {avg_speed:.2f} 字符/秒\n\n")
        
        f.write("-"*70 + "\n")
        f.write("详细结果\n")
        f.write("-"*70 + "\n\n")
        
        for i, r in enumerate(successful_results, 1):
            f.write(f"测试 {i}:\n")
            f.write(f"  消息: {r['message']}\n")
            f.write(f"  消息长度: {r['message_length']} 字符\n")
            f.write(f"  TTFT: {r['first_token_latency']*1000:.2f} ms\n")
            f.write(f"  总时间: {r['total_latency']*1000:.2f} ms\n")
            f.write(f"  生成速度: {r['generation_speed']:.2f} 字符/秒\n")
            f.write(f"  响应长度: {r['total_chars']} 字符\n\n")
        
        if failed_results:
            f.write("-"*70 + "\n")
            f.write("失败的测试\n")
            f.write("-"*70 + "\n\n")
            for i, r in enumerate(failed_results, 1):
                f.write(f"{i}. {r['message']}\n")
                f.write(f"   错误: {r['error']}\n\n")
    
    print(f"\n  💾 报告已保存:")
    print(f"     - JSON: {json_file}")
    print(f"     - TXT:  {txt_file}")
    print("\n" + "="*70 + "\n")


def main():
    """主函数"""
    print("\n🚀 批量延迟测试工具\n")
    
    # 默认测试消息（不同长度）
    default_messages = [
        "Hello",
        "What is AI?",
        "Explain machine learning in simple terms.",
        "What are the differences between supervised and unsupervised learning?",
        "Can you explain how neural networks work and what are the key components of a deep learning model?"
    ]
    
    print("将测试以下消息:")
    for i, msg in enumerate(default_messages, 1):
        print(f"  {i}. [{len(msg):3d}字符] {msg}")
    
    print("\n")
    use_custom = input("使用默认消息？(Y/n): ").strip().lower()
    
    if use_custom == 'n':
        print("\n请输入自定义测试消息（每行一个，输入空行结束）:")
        custom_messages = []
        while True:
            msg = input(f"  消息 {len(custom_messages)+1}: ").strip()
            if not msg:
                break
            custom_messages.append(msg)
        
        if custom_messages:
            test_messages = custom_messages
        else:
            print("未输入消息，使用默认消息")
            test_messages = default_messages
    else:
        test_messages = default_messages
    
    print("\n")
    batch_test(test_messages)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

