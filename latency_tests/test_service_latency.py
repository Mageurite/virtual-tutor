#!/usr/bin/env python3
"""
服务延迟测试工具
测试各个微服务的独立延迟性能
"""

import time
import json
import requests
from datetime import datetime
import os

class ServiceLatencyTester:
    """服务延迟测试器"""
    
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # 服务配置
        self.services = {
            'backend': {
                'name': 'Backend API',
                'url': 'http://localhost:8203',
                'health_endpoint': '/api/chat/history',
                'method': 'GET'
            },
            'llm': {
                'name': 'LLM服务',
                'url': 'http://localhost:8610',
                'health_endpoint': '/health',
                'method': 'GET'
            },
            'lip_sync': {
                'name': 'Lip-sync服务',
                'url': 'http://localhost:8615',
                'health_endpoint': '/offer',
                'method': 'POST'
            },
            'tts_edge': {
                'name': 'TTS Edge服务',
                'url': 'http://localhost:7860',
                'health_endpoint': '/health',
                'method': 'GET'
            },
            'rag': {
                'name': 'RAG服务',
                'url': 'http://localhost:8899',
                'health_endpoint': '/health',
                'method': 'GET'
            }
        }
    
    def print_header(self, title, char="=", length=70):
        """打印格式化标题"""
        print(f"\n{char * length}")
        print(f"  {title}")
        print(f"{char * length}")
    
    def print_metric(self, name, value, unit="ms", indent=2):
        """打印指标"""
        spaces = " " * indent
        if unit == "ms":
            print(f"{spaces}✅ {name}: {value*1000:.2f} {unit}")
        elif unit == "s":
            print(f"{spaces}✅ {name}: {value:.4f} {unit}")
        else:
            print(f"{spaces}✅ {name}: {value} {unit}")
    
    def test_service_health(self, service_key):
        """
        测试服务健康状态和响应延迟
        
        Args:
            service_key: 服务键名
        
        Returns:
            dict: 测试结果
        """
        service = self.services[service_key]
        print(f"\n  测试 {service['name']}...")
        
        try:
            url = service['url'] + service['health_endpoint']
            method = service['method']
            
            # 多次测试取平均值
            latencies = []
            num_tests = 5
            
            for i in range(num_tests):
                start = time.time()
                
                if method == "GET":
                    response = requests.get(url, timeout=5)
                else:
                    response = requests.post(url, json={}, timeout=5)
                
                latency = time.time() - start
                latencies.append(latency)
                
                # 短暂延迟避免过快请求
                if i < num_tests - 1:
                    time.sleep(0.1)
            
            # 计算统计数据
            avg_latency = sum(latencies) / len(latencies)
            min_latency = min(latencies)
            max_latency = max(latencies)
            
            # 判断服务状态
            is_healthy = response.status_code < 500
            status_icon = "✅" if is_healthy else "⚠️"
            
            print(f"     {status_icon} 状态: {'在线' if is_healthy else '服务错误'}")
            print(f"        URL: {url}")
            print(f"        状态码: {response.status_code}")
            self.print_metric("平均延迟", avg_latency, indent=8)
            self.print_metric("最小延迟", min_latency, indent=8)
            self.print_metric("最大延迟", max_latency, indent=8)
            
            return {
                'success': True,
                'online': is_healthy,
                'status_code': response.status_code,
                'avg_latency': avg_latency,
                'min_latency': min_latency,
                'max_latency': max_latency,
                'latencies': latencies
            }
            
        except requests.exceptions.ConnectionError:
            print(f"     ❌ 离线 - 无法连接")
            return {
                'success': False,
                'online': False,
                'error': 'Connection refused'
            }
        except Exception as e:
            print(f"     ❌ 错误 - {e}")
            return {
                'success': False,
                'online': False,
                'error': str(e)
            }
    
    def test_llm_first_token(self, message="Hello, how are you?"):
        """
        测试LLM First Token延迟
        
        Args:
            message: 测试消息
        
        Returns:
            dict: 测试结果
        """
        self.print_header("LLM First Token延迟测试", char="-")
        
        try:
            url = "http://localhost:8610/chat/stream"
            print(f"  📝 测试消息: '{message}'")
            
            start_time = time.time()
            
            response = requests.post(
                url,
                json={
                    "input": message,
                    "session_id": 999999,
                    "user_id": 1
                },
                stream=True,
                timeout=60
            )
            
            request_sent_time = time.time()
            
            if response.status_code != 200:
                raise Exception(f"LLM返回错误: {response.status_code}")
            
            # 读取第一个chunk
            first_chunk_time = None
            first_chunk_content = ""
            
            for line in response.iter_lines(decode_unicode=True):
                if line and line.startswith("data:"):
                    chunk_data = json.loads(line.replace("data: ", ""))
                    chunk_text = chunk_data.get("chunk", "")
                    
                    if chunk_text and first_chunk_time is None:
                        first_chunk_time = time.time()
                        first_chunk_content = chunk_text
                        break
            
            if first_chunk_time:
                ttft = first_chunk_time - start_time
                processing = first_chunk_time - request_sent_time
                
                print(f"\n  ⚡ First Token延迟:")
                self.print_metric("TTFT (总延迟)", ttft)
                self.print_metric("处理时间", processing)
                print(f"  📊 首个chunk: '{first_chunk_content[:50]}'")
                
                return {
                    'success': True,
                    'ttft': ttft,
                    'processing_time': processing,
                    'first_chunk': first_chunk_content
                }
            else:
                raise Exception("未收到响应")
                
        except Exception as e:
            print(f"\n  ❌ 测试失败: {e}")
            return {'success': False, 'error': str(e)}
    
    def test_tts_latency(self, text="Hello world, this is a test."):
        """
        测试TTS延迟
        
        Args:
            text: 测试文本
        
        Returns:
            dict: 测试结果
        """
        self.print_header("TTS延迟测试", char="-")
        
        try:
            # 测试Edge TTS
            url = "http://localhost:7860/health"
            print(f"  📝 测试文本: '{text}'")
            print(f"  🔗 TTS服务: Edge TTS")
            
            # 先检查服务是否在线
            start_check = time.time()
            health_response = requests.get(url, timeout=5)
            check_latency = time.time() - start_check
            
            if health_response.status_code == 200:
                print(f"\n  ✅ 服务在线")
                self.print_metric("健康检查延迟", check_latency)
                
                # 注意：实际的TTS inference需要音频文件，这里只测试健康检查
                # 如需完整测试，需要提供prompt_wav文件
                print(f"  💡 提示: 完整TTS inference测试需要音频文件")
                
                return {
                    'success': True,
                    'service': 'edge_tts',
                    'health_check_latency': check_latency,
                    'note': 'Full inference test requires audio file'
                }
            else:
                raise Exception(f"服务返回错误: {health_response.status_code}")
                
        except Exception as e:
            print(f"\n  ❌ 测试失败: {e}")
            return {'success': False, 'error': str(e)}
    
    def test_complete_pipeline_latency(self, message="Hello, what is AI?"):
        """
        测试完整管道延迟（理论值）
        从输入到各个阶段的累计延迟
        
        Args:
            message: 测试消息
        
        Returns:
            dict: 测试结果
        """
        self.print_header("完整管道延迟测试", char="-")
        
        print(f"  📝 测试消息: '{message}'")
        print(f"  🔄 测试流程: 前端 → Backend → LLM → TTS → Lip-sync → 前端\n")
        
        results = {
            'message': message,
            'stages': {}
        }
        
        # 阶段1: LLM处理（包含First Token）
        print("  [1/3] 测试 LLM 延迟...")
        llm_result = self.test_llm_first_token(message)
        results['stages']['llm'] = llm_result
        
        # 阶段2: TTS延迟
        print("\n  [2/3] 测试 TTS 延迟...")
        tts_result = self.test_tts_latency("Sample text for TTS")
        results['stages']['tts'] = tts_result
        
        # 阶段3: Lip-sync延迟（检查服务状态）
        print("\n  [3/3] 测试 Lip-sync 延迟...")
        lipsync_result = self.test_service_health('lip_sync')
        results['stages']['lip_sync'] = lipsync_result
        
        # 计算理论总延迟
        total_latency = 0
        if llm_result.get('success') and llm_result.get('ttft'):
            total_latency += llm_result['ttft']
        
        print(f"\n  📊 管道延迟估算:")
        if llm_result.get('success'):
            self.print_metric("LLM First Token", llm_result.get('ttft', 0))
        if tts_result.get('success'):
            self.print_metric("TTS处理", tts_result.get('health_check_latency', 0))
        if lipsync_result.get('success'):
            self.print_metric("Lip-sync响应", lipsync_result.get('avg_latency', 0))
        
        results['estimated_total_latency'] = total_latency
        
        return results
    
    def run_all_tests(self, test_message="What is machine learning?"):
        """
        运行所有服务测试
        
        Args:
            test_message: 测试消息
        
        Returns:
            dict: 所有测试结果
        """
        self.print_header("🚀 服务延迟综合测试", char="=", length=70)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'test_message': test_message,
            'services': {},
            'pipeline': {}
        }
        
        # 1. 测试所有服务健康状态
        self.print_header("服务健康检查", char="-")
        for service_key in self.services.keys():
            result = self.test_service_health(service_key)
            results['services'][service_key] = result
        
        # 2. 测试LLM First Token
        print("\n")
        llm_result = self.test_llm_first_token(test_message)
        results['llm_first_token'] = llm_result
        
        # 3. 测试TTS
        print("\n")
        tts_result = self.test_tts_latency()
        results['tts'] = tts_result
        
        # 4. 测试完整管道
        print("\n")
        pipeline_result = self.test_complete_pipeline_latency(test_message)
        results['pipeline'] = pipeline_result
        
        # 保存结果
        self.save_results(results)
        
        return results
    
    def save_results(self, results):
        """保存测试结果到文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON格式
        json_filename = os.path.join(self.output_dir, f"service_latency_{timestamp}.json")
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # 文本格式
        txt_filename = os.path.join(self.output_dir, f"service_latency_{timestamp}.txt")
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("服务延迟测试报告\n")
            f.write("="*70 + "\n\n")
            f.write(f"测试时间: {results['timestamp']}\n")
            f.write(f"测试消息: {results.get('test_message', 'N/A')}\n\n")
            
            # 服务健康状态
            f.write("-"*70 + "\n")
            f.write("服务健康状态\n")
            f.write("-"*70 + "\n")
            for service_key, service_result in results.get('services', {}).items():
                service_name = self.services[service_key]['name']
                f.write(f"\n{service_name}:\n")
                if service_result.get('success'):
                    f.write(f"  ✅ 在线\n")
                    f.write(f"  状态码: {service_result.get('status_code')}\n")
                    f.write(f"  平均延迟: {service_result.get('avg_latency', 0)*1000:.2f} ms\n")
                    f.write(f"  最小延迟: {service_result.get('min_latency', 0)*1000:.2f} ms\n")
                    f.write(f"  最大延迟: {service_result.get('max_latency', 0)*1000:.2f} ms\n")
                else:
                    f.write(f"  ❌ 离线或错误\n")
                    f.write(f"  错误: {service_result.get('error', 'Unknown')}\n")
            
            # LLM First Token测试
            if 'llm_first_token' in results:
                llm = results['llm_first_token']
                f.write("\n" + "-"*70 + "\n")
                f.write("LLM First Token延迟\n")
                f.write("-"*70 + "\n")
                if llm.get('success'):
                    f.write(f"✅ TTFT: {llm.get('ttft', 0)*1000:.2f} ms\n")
                    f.write(f"✅ 处理时间: {llm.get('processing_time', 0)*1000:.2f} ms\n")
                    f.write(f"   首个chunk: {llm.get('first_chunk', '')[:100]}\n")
                else:
                    f.write(f"❌ 测试失败: {llm.get('error')}\n")
            
            # TTS测试
            if 'tts' in results:
                tts = results['tts']
                f.write("\n" + "-"*70 + "\n")
                f.write("TTS延迟\n")
                f.write("-"*70 + "\n")
                if tts.get('success'):
                    f.write(f"✅ 健康检查延迟: {tts.get('health_check_latency', 0)*1000:.2f} ms\n")
                    f.write(f"   {tts.get('note', '')}\n")
                else:
                    f.write(f"❌ 测试失败: {tts.get('error')}\n")
            
            # 管道测试
            if 'pipeline' in results:
                pipeline = results['pipeline']
                f.write("\n" + "-"*70 + "\n")
                f.write("完整管道延迟估算\n")
                f.write("-"*70 + "\n")
                f.write(f"测试消息: {pipeline.get('message', 'N/A')}\n\n")
                
                if 'stages' in pipeline:
                    stages = pipeline['stages']
                    if 'llm' in stages and stages['llm'].get('success'):
                        f.write(f"  LLM TTFT: {stages['llm'].get('ttft', 0)*1000:.2f} ms\n")
                    if 'tts' in stages and stages['tts'].get('success'):
                        f.write(f"  TTS处理: {stages['tts'].get('health_check_latency', 0)*1000:.2f} ms\n")
                    if 'lip_sync' in stages and stages['lip_sync'].get('success'):
                        f.write(f"  Lip-sync: {stages['lip_sync'].get('avg_latency', 0)*1000:.2f} ms\n")
                
                if 'estimated_total_latency' in pipeline:
                    f.write(f"\n  估算总延迟: {pipeline['estimated_total_latency']*1000:.2f} ms\n")
            
            f.write("\n" + "="*70 + "\n")
        
        self.print_header("📊 测试完成")
        print(f"\n  💾 结果已保存:")
        print(f"     - JSON: {json_filename}")
        print(f"     - TXT:  {txt_filename}\n")
        print("="*70 + "\n")


def main():
    """主测试函数"""
    print("\n🚀 服务延迟测试工具\n")
    
    # 创建测试器
    tester = ServiceLatencyTester(output_dir="output")
    
    # 测试问题
    test_questions = [
        "What is machine learning?",
        "Explain quantum computing.",
        "Hello, how are you?"
    ]
    
    # 选择测试问题
    tester.print_header("选择测试消息", char="-", length=70)
    print("\n  可用的测试消息:")
    for i, q in enumerate(test_questions, 1):
        print(f"    {i}. {q}")
    print(f"    {len(test_questions)+1}. 自定义消息")
    
    choice = input(f"\n  请选择 (1-{len(test_questions)+1}) [默认: 1]: ").strip()
    
    if not choice:
        choice = "1"
    
    if choice.isdigit() and 1 <= int(choice) <= len(test_questions):
        test_message = test_questions[int(choice)-1]
    elif choice == str(len(test_questions)+1):
        test_message = input("  请输入测试消息: ").strip()
        if not test_message:
            test_message = test_questions[0]
    else:
        print("  无效选择，使用默认消息")
        test_message = test_questions[0]
    
    # 运行所有测试
    print("\n")
    results = tester.run_all_tests(test_message)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  测试被用户中断")
    except Exception as e:
        print(f"\n\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

