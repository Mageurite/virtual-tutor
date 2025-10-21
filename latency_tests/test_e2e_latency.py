#!/usr/bin/env python3
"""
端到端延迟测试工具
测试从前端发送请求到接收完整响应的全流程延迟
"""

import time
import json
import requests
from datetime import datetime
import os

class E2ELatencyTester:
    """端到端延迟测试器"""
    
    def __init__(self, backend_url="http://localhost:8203", output_dir="output"):
        self.backend_url = backend_url
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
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
    
    def test_backend_chat_api(self, message, session_id=None, auth_token=None):
        """
        测试Backend Chat API的完整流程延迟
        模拟前端发送消息到后端，接收完整回应
        
        Args:
            message: 测试消息
            session_id: 会话ID（可选）
            auth_token: JWT令牌（可选，如果不提供将尝试获取）
        
        Returns:
            dict: 测试结果
        """
        self.print_header(f"Backend Chat API 端到端测试")
        
        try:
            # 如果没有提供token，尝试获取
            if not auth_token:
                print("  ⚠️  未提供认证令牌，测试可能失败")
                print("  💡 提示：请先登录获取JWT令牌")
                
            print(f"  📝 测试消息: '{message}'")
            print(f"  🔗 Backend URL: {self.backend_url}")
            print(f"  📋 Session ID: {session_id or '自动创建'}")
            
            # 记录开始时间
            start_time = time.time()
            
            # 准备请求数据
            form_data = {
                'message': message
            }
            if session_id:
                form_data['session_id'] = session_id
            
            headers = {}
            if auth_token:
                headers['Authorization'] = f'Bearer {auth_token}'
            
            # 发送请求
            request_sent_time = time.time()
            response = requests.post(
                f"{self.backend_url}/api/chat",
                data=form_data,
                headers=headers,
                timeout=120
            )
            
            response_received_time = time.time()
            
            # 解析响应
            if response.status_code == 200:
                result = response.json()
                
                # 计算延迟指标
                total_latency = response_received_time - start_time
                network_latency = request_sent_time - start_time
                processing_latency = response_received_time - request_sent_time
                
                # 打印结果
                print(f"\n  📊 延迟指标:")
                self.print_metric("总延迟（端到端）", total_latency)
                self.print_metric("网络延迟（请求发送）", network_latency)
                self.print_metric("处理延迟（后端+LLM）", processing_latency)
                
                print(f"\n  💬 响应预览:")
                text_output = result.get('text_output', '')
                preview_length = min(200, len(text_output))
                print(f"  {text_output[:preview_length]}{'...' if len(text_output) > preview_length else ''}")
                
                # 返回结果
                return {
                    'success': True,
                    'total_latency': total_latency,
                    'network_latency': network_latency,
                    'processing_latency': processing_latency,
                    'response_length': len(text_output),
                    'response': text_output,
                    'full_result': result
                }
            else:
                print(f"\n  ❌ API返回错误: {response.status_code}")
                print(f"  错误信息: {response.text}")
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
    
    def test_llm_streaming_latency(self, message, session_id=999999, user_id=1):
        """
        测试LLM服务的流式响应延迟
        重点测试First Token延迟
        
        Args:
            message: 测试消息
            session_id: 会话ID
            user_id: 用户ID
        
        Returns:
            dict: 测试结果
        """
        self.print_header("LLM流式响应延迟测试")
        
        try:
            llm_url = "http://localhost:8610/chat/stream"
            print(f"  📝 测试消息: '{message}'")
            print(f"  🔗 LLM URL: {llm_url}")
            
            # 记录开始时间
            start_time = time.time()
            
            # 发送请求
            response = requests.post(
                llm_url,
                json={
                    "input": message,
                    "session_id": session_id,
                    "user_id": user_id
                },
                stream=True,
                timeout=120
            )
            
            request_sent_time = time.time()
            
            if response.status_code != 200:
                raise Exception(f"LLM服务返回错误: {response.status_code}")
            
            print(f"  ⏳ 等待流式响应...\n")
            
            # 读取流式响应
            first_chunk_time = None
            last_chunk_time = None
            chunk_count = 0
            total_chars = 0
            chunks = []
            
            for line in response.iter_lines(decode_unicode=True):
                current_time = time.time()
                
                if line and line.startswith("data:"):
                    chunk_count += 1
                    chunk_data = json.loads(line.replace("data: ", ""))
                    chunk_text = chunk_data.get("chunk", "")
                    
                    if chunk_text:
                        total_chars += len(chunk_text)
                        chunks.append(chunk_text)
                    
                    # 记录第一个chunk时间（First Token）
                    if first_chunk_time is None and chunk_text:
                        first_chunk_time = current_time
                        first_token_latency = first_chunk_time - start_time
                        ttft = first_chunk_time - request_sent_time  # Time To First Token
                        
                        print(f"  ⚡ First Token延迟:")
                        self.print_metric("总延迟（TTFT）", first_token_latency)
                        self.print_metric("网络+LLM处理", ttft)
                        print(f"  📊 首个chunk: '{chunk_text[:50]}{'...' if len(chunk_text) > 50 else ''}'")
                        print()
                    
                    # 检查是否完成
                    if chunk_data.get("status") == "finished":
                        last_chunk_time = current_time
                        break
            
            if first_chunk_time is None:
                raise Exception("没有收到任何响应chunk")
            
            # 计算完整指标
            total_latency = last_chunk_time - start_time if last_chunk_time else time.time() - start_time
            generation_time = last_chunk_time - first_chunk_time if last_chunk_time else 0
            
            print(f"  📊 完整响应统计:")
            print(f"  - 总chunk数: {chunk_count}")
            print(f"  - 总字符数: {total_chars}")
            self.print_metric("总响应时间", total_latency)
            if generation_time > 0:
                self.print_metric("生成阶段", generation_time)
                print(f"  - 生成速度: {total_chars/generation_time:.2f} 字符/秒")
            
            print(f"\n  💬 完整响应预览:")
            full_response = "".join(chunks)
            preview_length = min(200, len(full_response))
            print(f"  {full_response[:preview_length]}{'...' if len(full_response) > preview_length else ''}")
            
            # 返回结果
            return {
                'success': True,
                'first_token_latency': first_token_latency,
                'ttft': ttft,
                'total_latency': total_latency,
                'generation_time': generation_time,
                'chunk_count': chunk_count,
                'total_chars': total_chars,
                'generation_speed': total_chars/generation_time if generation_time > 0 else 0,
                'full_response': full_response
            }
            
        except Exception as e:
            print(f"  ❌ 测试失败: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': str(e)}
    
    def run_comprehensive_test(self, test_message, auth_token=None):
        """
        运行综合测试
        
        Args:
            test_message: 测试消息
            auth_token: JWT认证令牌（可选）
        
        Returns:
            dict: 综合测试结果
        """
        self.print_header("🚀 端到端综合延迟测试", char="=", length=70)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'test_message': test_message,
            'tests': {}
        }
        
        # 测试1: LLM流式响应延迟（不需要认证）
        print("\n")
        llm_result = self.test_llm_streaming_latency(test_message)
        results['tests']['llm_streaming'] = llm_result
        
        # 测试2: Backend Chat API（需要认证）
        if auth_token:
            print("\n")
            backend_result = self.test_backend_chat_api(test_message, auth_token=auth_token)
            results['tests']['backend_chat'] = backend_result
        else:
            print("\n")
            self.print_header("⚠️  跳过Backend Chat API测试（无认证令牌）", char="-", length=70)
            print("  💡 如需测试完整端到端流程，请提供JWT令牌")
        
        # 保存结果
        self.save_results(results)
        
        return results
    
    def save_results(self, results):
        """保存测试结果到文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON格式
        json_filename = os.path.join(self.output_dir, f"e2e_latency_{timestamp}.json")
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # 文本格式（易读）
        txt_filename = os.path.join(self.output_dir, f"e2e_latency_{timestamp}.txt")
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("端到端延迟测试报告\n")
            f.write("="*70 + "\n\n")
            f.write(f"测试时间: {results['timestamp']}\n")
            f.write(f"测试消息: {results['test_message']}\n\n")
            
            # LLM测试结果
            if 'llm_streaming' in results['tests']:
                llm = results['tests']['llm_streaming']
                f.write("-"*70 + "\n")
                f.write("LLM流式响应延迟测试\n")
                f.write("-"*70 + "\n")
                if llm.get('success'):
                    f.write(f"✅ First Token延迟: {llm['first_token_latency']*1000:.2f} ms\n")
                    f.write(f"✅ TTFT (Time To First Token): {llm['ttft']*1000:.2f} ms\n")
                    f.write(f"✅ 总响应时间: {llm['total_latency']*1000:.2f} ms\n")
                    f.write(f"✅ 生成时间: {llm['generation_time']*1000:.2f} ms\n")
                    f.write(f"✅ 生成速度: {llm['generation_speed']:.2f} 字符/秒\n")
                    f.write(f"   总字符数: {llm['total_chars']}\n")
                    f.write(f"   Chunk数量: {llm['chunk_count']}\n\n")
                    f.write(f"响应内容:\n{llm['full_response'][:500]}...\n\n")
                else:
                    f.write(f"❌ 测试失败: {llm.get('error')}\n\n")
            
            # Backend测试结果
            if 'backend_chat' in results['tests']:
                backend = results['tests']['backend_chat']
                f.write("-"*70 + "\n")
                f.write("Backend Chat API延迟测试\n")
                f.write("-"*70 + "\n")
                if backend.get('success'):
                    f.write(f"✅ 总延迟（端到端）: {backend['total_latency']*1000:.2f} ms\n")
                    f.write(f"✅ 网络延迟: {backend['network_latency']*1000:.2f} ms\n")
                    f.write(f"✅ 处理延迟: {backend['processing_latency']*1000:.2f} ms\n")
                    f.write(f"   响应长度: {backend['response_length']} 字符\n\n")
                    f.write(f"响应内容:\n{backend['response'][:500]}...\n\n")
                else:
                    f.write(f"❌ 测试失败: {backend.get('error')}\n\n")
            
            f.write("="*70 + "\n")
        
        self.print_header("📊 测试完成")
        print(f"\n  💾 结果已保存:")
        print(f"     - JSON: {json_filename}")
        print(f"     - TXT:  {txt_filename}")
        
        # 打印关键指标摘要
        if 'llm_streaming' in results['tests'] and results['tests']['llm_streaming'].get('success'):
            llm = results['tests']['llm_streaming']
            print(f"\n  ⚡ 关键指标:")
            print(f"     - First Token延迟: {llm['first_token_latency']*1000:.2f} ms")
            print(f"     - 总响应时间: {llm['total_latency']*1000:.2f} ms")
            print(f"     - 生成速度: {llm['generation_speed']:.2f} 字符/秒")
        
        print("\n" + "="*70 + "\n")


def main():
    """主测试函数"""
    print("\n🚀 端到端延迟测试工具\n")
    
    # 创建测试器
    tester = E2ELatencyTester(
        backend_url="http://localhost:8203",
        output_dir="output"
    )
    
    # 测试问题列表
    test_questions = [
        "What is machine learning?",
        "Explain quantum computing in simple terms.",
        "Hello, how are you today?",
        "What are the main differences between supervised and unsupervised learning?"
    ]
    
    # 选择测试问题
    tester.print_header("选择测试场景", char="-", length=70)
    print("\n  可用的测试问题:")
    for i, q in enumerate(test_questions, 1):
        print(f"    {i}. {q}")
    print(f"    {len(test_questions)+1}. 自定义问题")
    
    choice = input(f"\n  请选择 (1-{len(test_questions)+1}) [默认: 1]: ").strip()
    
    if not choice:
        choice = "1"
    
    if choice.isdigit() and 1 <= int(choice) <= len(test_questions):
        test_message = test_questions[int(choice)-1]
    elif choice == str(len(test_questions)+1):
        test_message = input("  请输入测试问题: ").strip()
        if not test_message:
            test_message = test_questions[0]
    else:
        print("  无效选择，使用默认问题")
        test_message = test_questions[0]
    
    # 询问是否提供JWT令牌
    print("\n  是否提供JWT认证令牌以测试完整API流程？")
    print("  (如不提供，将只测试LLM服务)")
    use_auth = input("  提供令牌? (y/N): ").strip().lower()
    
    auth_token = None
    if use_auth == 'y':
        auth_token = input("  请输入JWT令牌: ").strip()
        if not auth_token:
            print("  未提供有效令牌，将跳过Backend API测试")
    
    # 运行综合测试
    print("\n")
    results = tester.run_comprehensive_test(test_message, auth_token=auth_token)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  测试被用户中断")
    except Exception as e:
        print(f"\n\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

