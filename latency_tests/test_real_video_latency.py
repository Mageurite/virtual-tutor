#!/usr/bin/env python3
"""
真实视频响应延迟测试
基于实际的同步处理流程测试延迟
"""

import time
import json
import requests
from datetime import datetime
import os

class RealVideoLatencyTester:
    """真实视频响应延迟测试器"""
    
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        self.backend_url = "http://localhost:8203"
        self.llm_url = "http://localhost:8610"
        self.lipsync_url = "http://localhost:8615"
        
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
    
    def test_backend_to_first_video_segment(self, question, auth_token=None):
        """
        测试从Backend发送问题到第一段视频文本发送的延迟
        
        实际流程:
        1. Backend接收问题
        2. Backend调用LLM流式获取响应  
        3. Backend累积文本到第一个句子
        4. Backend发送第一段文本给Lip-sync (同步阻塞)
        5. Lip-sync将文本加入处理队列并立即返回
        6. TTS和视频生成在Lip-sync内部队列处理
        
        这个测试测量步骤1-5的延迟
        """
        self.print_header("Backend到第一段视频文本的延迟测试")
        
        try:
            print(f"  📝 测试问题: '{question}'")
            print(f"  🔗 Backend URL: {self.backend_url}")
            print(f"\n  ⏱️  测试流程:")
            print(f"     1. 发送问题到Backend")
            print(f"     2. Backend调用LLM流式响应")
            print(f"     3. Backend发送第一段文本到Lip-sync")
            print(f"     4. Backend返回完整响应")
            
            # 准备请求（不指定session_id，让Backend自动创建或使用最近的）
            form_data = {
                'message': question
            }
            
            headers = {}
            if auth_token:
                headers['Authorization'] = f'Bearer {auth_token}'
            else:
                print(f"\n  ⚠️  未提供JWT令牌，请求可能失败")
                return {'success': False, 'error': 'No auth token'}
            
            # 记录开始时间
            start_time = time.time()
            print(f"\n  🚀 发送请求... ({datetime.now().strftime('%H:%M:%S.%f')[:-3]})")
            
            # 发送请求（这是同步的，会等待Backend完成所有处理）
            response = requests.post(
                f"{self.backend_url}/api/chat",
                data=form_data,
                headers=headers,
                timeout=120
            )
            
            end_time = time.time()
            total_latency = end_time - start_time
            
            print(f"  ✅ 收到响应 ({datetime.now().strftime('%H:%M:%S.%f')[:-3]})")
            
            if response.status_code == 200:
                result = response.json()
                text_output = result.get('text_output', '')
                
                print(f"\n  📊 延迟分析:")
                self.print_metric("Backend总处理时间", total_latency)
                print(f"\n     这包括:")
                print(f"     - LLM流式生成文本")
                print(f"     - Backend分段发送文本到Lip-sync (同步)")
                print(f"     - Backend接收完整响应并返回")
                
                print(f"\n  💬 响应内容:")
                print(f"     长度: {len(text_output)} 字符")
                preview = text_output[:200] if len(text_output) > 200 else text_output
                print(f"     内容: {preview}...")
                
                print(f"\n  ℹ️  重要说明:")
                print(f"     1. 这个延迟是Backend完整处理的时间")
                print(f"     2. 用户在这个时间后会看到数字人开始说话")
                print(f"     3. TTS和视频生成在Lip-sync内部同步处理")
                print(f"     4. 实际视频播放延迟 = 此延迟 + WebRTC传输")
                
                return {
                    'success': True,
                    'backend_total_latency': total_latency,
                    'response_text': text_output,
                    'response_length': len(text_output),
                    'note': 'This is the total backend processing time including LLM and forwarding to Lip-sync'
                }
            else:
                print(f"\n  ❌ Backend返回错误: {response.status_code}")
                print(f"     {response.text}")
                return {
                    'success': False,
                    'error': f"HTTP {response.status_code}",
                    'message': response.text
                }
                
        except Exception as e:
            print(f"\n  ❌ 测试失败: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': str(e)}
    
    def test_llm_only_latency(self, question):
        """
        测试纯LLM延迟（不包括Lip-sync）
        用于对比参考
        """
        self.print_header("LLM纯响应延迟测试（参考）")
        
        try:
            print(f"  📝 测试问题: '{question}'")
            
            start_time = time.time()
            
            response = requests.post(
                f"{self.llm_url}/chat/stream",
                json={
                    "input": question,
                    "session_id": 999999,
                    "user_id": 1
                },
                stream=True,
                timeout=120
            )
            
            if response.status_code != 200:
                raise Exception(f"LLM返回错误: {response.status_code}")
            
            # 读取流式响应
            first_chunk_time = None
            last_chunk_time = None
            full_text = ""
            chunk_count = 0
            
            for line in response.iter_lines(decode_unicode=True):
                current_time = time.time()
                
                if line and line.startswith("data:"):
                    chunk_count += 1
                    chunk_data = json.loads(line.replace("data: ", ""))
                    chunk_text = chunk_data.get("chunk", "")
                    
                    if chunk_text:
                        full_text += chunk_text
                    
                    if first_chunk_time is None and chunk_text:
                        first_chunk_time = current_time
                    
                    if chunk_data.get("status") == "finished":
                        last_chunk_time = current_time
                        break
            
            first_token_latency = first_chunk_time - start_time
            total_latency = last_chunk_time - start_time
            
            print(f"\n  📊 LLM延迟:")
            self.print_metric("First Token延迟", first_token_latency)
            self.print_metric("完整生成时间", total_latency)
            print(f"  📝 响应长度: {len(full_text)} 字符")
            
            return {
                'success': True,
                'first_token_latency': first_token_latency,
                'total_latency': total_latency,
                'response_length': len(full_text),
                'response_text': full_text
            }
            
        except Exception as e:
            print(f"\n  ❌ 测试失败: {e}")
            return {'success': False, 'error': str(e)}
    
    def run_comprehensive_test(self, question="What is machine learning?", auth_token=None):
        """运行综合测试"""
        self.print_header("🎬 真实视频响应延迟综合测试", char="=", length=70)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'tests': {}
        }
        
        # 测试1: LLM纯延迟（参考）
        print("\n")
        llm_result = self.test_llm_only_latency(question)
        results['tests']['llm_only'] = llm_result
        
        # 测试2: Backend完整处理延迟
        if auth_token:
            print("\n")
            backend_result = self.test_backend_to_first_video_segment(question, auth_token)
            results['tests']['backend_full'] = backend_result
            
            # 计算额外延迟
            if llm_result.get('success') and backend_result.get('success'):
                print("\n")
                self.print_header("综合分析")
                
                llm_time = llm_result['total_latency']
                backend_time = backend_result['backend_total_latency']
                overhead = backend_time - llm_time
                
                print(f"\n  📊 延迟对比:")
                self.print_metric("LLM生成时间", llm_time)
                self.print_metric("Backend总时间", backend_time)
                self.print_metric("额外开销", overhead)
                
                print(f"\n  💡 延迟组成:")
                print(f"     - LLM生成文本: {llm_time*1000:.2f} ms")
                print(f"     - Backend处理开销: {overhead*1000:.2f} ms")
                print(f"       (包括: 分段处理 + 发送到Lip-sync + 网络)")
                print(f"     - WebRTC传输: ~50-200 ms (取决于网络)")
                print(f"     ----------------------------------------")
                total_estimated = backend_time + 0.1  # 加上WebRTC估计
                print(f"     预估用户感知延迟: ~{total_estimated:.2f} 秒")
                
                results['analysis'] = {
                    'llm_time': llm_time,
                    'backend_time': backend_time,
                    'overhead': overhead,
                    'estimated_user_latency': total_estimated
                }
        else:
            print("\n")
            self.print_header("⚠️  跳过Backend测试（需要JWT令牌）", char="-")
            print(f"\n  💡 提示: 先运行 python get_jwt_token.py 获取令牌")
        
        # 保存结果
        self.save_results(results)
        
        return results
    
    def save_results(self, results):
        """保存测试结果"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON格式
        json_filename = os.path.join(self.output_dir, f"real_video_latency_{timestamp}.json")
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # 文本格式
        txt_filename = os.path.join(self.output_dir, f"real_video_latency_{timestamp}.txt")
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("真实视频响应延迟测试报告\n")
            f.write("="*70 + "\n\n")
            f.write(f"测试时间: {results['timestamp']}\n")
            f.write(f"测试问题: {results['question']}\n\n")
            
            # LLM测试
            if 'llm_only' in results['tests']:
                llm = results['tests']['llm_only']
                f.write("-"*70 + "\n")
                f.write("LLM纯响应延迟（参考）\n")
                f.write("-"*70 + "\n")
                if llm.get('success'):
                    f.write(f"✅ First Token: {llm['first_token_latency']*1000:.2f} ms\n")
                    f.write(f"✅ 完整生成: {llm['total_latency']*1000:.2f} ms\n")
                    f.write(f"   响应长度: {llm['response_length']} 字符\n\n")
                else:
                    f.write(f"❌ 测试失败: {llm.get('error')}\n\n")
            
            # Backend测试
            if 'backend_full' in results['tests']:
                backend = results['tests']['backend_full']
                f.write("-"*70 + "\n")
                f.write("Backend完整处理延迟\n")
                f.write("-"*70 + "\n")
                if backend.get('success'):
                    f.write(f"✅ Backend总时间: {backend['backend_total_latency']*1000:.2f} ms\n")
                    f.write(f"   (包括LLM生成 + 分段发送到Lip-sync)\n")
                    f.write(f"   响应长度: {backend['response_length']} 字符\n\n")
                else:
                    f.write(f"❌ 测试失败: {backend.get('error')}\n\n")
            
            # 综合分析
            if 'analysis' in results:
                analysis = results['analysis']
                f.write("-"*70 + "\n")
                f.write("综合分析\n")
                f.write("-"*70 + "\n")
                f.write(f"LLM生成时间: {analysis['llm_time']*1000:.2f} ms\n")
                f.write(f"Backend总时间: {analysis['backend_time']*1000:.2f} ms\n")
                f.write(f"额外开销: {analysis['overhead']*1000:.2f} ms\n")
                f.write(f"预估用户延迟: {analysis['estimated_user_latency']:.2f} 秒\n\n")
            
            f.write("="*70 + "\n")
            f.write("说明:\n")
            f.write("- Backend总时间包括了LLM生成和发送到Lip-sync的时间\n")
            f.write("- TTS和视频生成在Lip-sync内部同步处理\n")
            f.write("- 实际用户感知延迟 = Backend总时间 + WebRTC传输\n")
            f.write("="*70 + "\n")
        
        self.print_header("📊 测试完成")
        print(f"\n  💾 结果已保存:")
        print(f"     - JSON: {json_filename}")
        print(f"     - TXT:  {txt_filename}\n")
        print("="*70 + "\n")


def main():
    """主测试函数"""
    print("\n🎬 真实视频响应延迟测试工具\n")
    
    # 创建测试器
    tester = RealVideoLatencyTester(output_dir="output")
    
    # 尝试读取保存的JWT令牌
    token_file = os.path.join(os.path.dirname(__file__), '.jwt_token')
    auth_token = None
    
    if os.path.exists(token_file):
        with open(token_file, 'r') as f:
            auth_token = f.read().strip()
        print(f"  ✅ 找到保存的JWT令牌")
    else:
        print(f"  ⚠️  未找到JWT令牌")
        print(f"  💡 运行 'python get_jwt_token.py' 获取令牌")
        print(f"  或者只运行LLM延迟测试（不需要令牌）\n")
    
    # 测试问题
    test_questions = [
        "Hello, how are you?",
        "What is artificial intelligence?",
        "Explain machine learning in simple terms.",
    ]
    
    # 选择测试问题
    tester.print_header("选择测试问题", char="-", length=70)
    print("\n  可用的测试问题:")
    for i, q in enumerate(test_questions, 1):
        print(f"    {i}. {q}")
    print(f"    {len(test_questions)+1}. 自定义问题")
    
    choice = input(f"\n  请选择 (1-{len(test_questions)+1}) [默认: 1]: ").strip()
    
    if not choice:
        choice = "1"
    
    if choice.isdigit() and 1 <= int(choice) <= len(test_questions):
        question = test_questions[int(choice)-1]
    elif choice == str(len(test_questions)+1):
        question = input("  请输入测试问题: ").strip()
        if not question:
            question = test_questions[0]
    else:
        print("  无效选择，使用默认问题")
        question = test_questions[0]
    
    # 运行测试
    print("\n")
    results = tester.run_comprehensive_test(question, auth_token)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  测试被用户中断")
    except Exception as e:
        print(f"\n\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

