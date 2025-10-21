#!/usr/bin/env python3
"""
数字人视频响应延迟测试
测试从发送问题到数字人语音和唇动回复的完整延迟
"""

import time
import json
import requests
from datetime import datetime
import os
import threading
import queue

class AvatarVideoLatencyTester:
    """数字人视频响应延迟测试器"""
    
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # 服务配置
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
    
    def test_lipsync_echo_latency(self, text, session_id=1):
        """
        测试Lip-sync Echo模式延迟
        直接发送文本给数字人，测试TTS+Lip-sync延迟
        
        Args:
            text: 测试文本
            session_id: 会话ID
        
        Returns:
            dict: 测试结果
        """
        self.print_header("数字人Echo延迟测试（TTS + Lip-sync）")
        
        try:
            print(f"  📝 测试文本: '{text}'")
            print(f"  🔗 Lip-sync URL: {self.lipsync_url}")
            print(f"  📋 Session ID: {session_id}")
            
            # 记录开始时间
            start_time = time.time()
            
            # 发送请求到lip-sync服务
            payload = {
                "text": text,
                "type": "echo",
                "interrupt": True,
                "sessionid": session_id
            }
            
            response = requests.post(
                f"{self.lipsync_url}/human",
                json=payload,
                timeout=30
            )
            
            request_sent_time = time.time()
            
            if response.status_code == 200:
                result = response.json()
                
                # 计算基础延迟（请求发送+接收）
                basic_latency = request_sent_time - start_time
                
                print(f"\n  📊 基础延迟指标:")
                self.print_metric("请求往返时间", basic_latency)
                
                print(f"\n  ℹ️  说明:")
                print(f"     - 这是请求到lip-sync服务的往返时间")
                print(f"     - 实际的视频生成和播放延迟需要通过WebRTC观察")
                print(f"     - TTS和Lip-sync处理是异步的，会在后台进行")
                
                return {
                    'success': True,
                    'basic_latency': basic_latency,
                    'text': text,
                    'response': result,
                    'note': 'Video generation happens asynchronously via WebRTC'
                }
            else:
                print(f"\n  ❌ 请求失败: HTTP {response.status_code}")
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
    
    def test_full_pipeline_latency(self, question, session_id=999999, user_id=1):
        """
        测试完整管道延迟
        问题 -> Backend -> LLM -> TTS -> Lip-sync -> 视频
        
        Args:
            question: 测试问题
            session_id: LLM会话ID
            user_id: 用户ID
        
        Returns:
            dict: 测试结果
        """
        self.print_header("完整管道延迟测试（问题到视频）")
        
        try:
            print(f"  📝 测试问题: '{question}'")
            print(f"  🔄 测试流程: 问题 → LLM → TTS → Lip-sync → 视频")
            
            # 总计时开始
            pipeline_start = time.time()
            
            # 阶段1: LLM处理（流式）
            print(f"\n  [1/2] 测试 LLM 流式响应...")
            llm_start = time.time()
            
            llm_response = requests.post(
                f"{self.llm_url}/chat/stream",
                json={
                    "input": question,
                    "session_id": session_id,
                    "user_id": user_id
                },
                stream=True,
                timeout=120
            )
            
            if llm_response.status_code != 200:
                raise Exception(f"LLM返回错误: {llm_response.status_code}")
            
            # 读取LLM流式响应
            first_chunk_time = None
            llm_complete_time = None
            full_text = ""
            chunk_count = 0
            
            for line in llm_response.iter_lines(decode_unicode=True):
                current_time = time.time()
                
                if line and line.startswith("data:"):
                    chunk_count += 1
                    chunk_data = json.loads(line.replace("data: ", ""))
                    chunk_text = chunk_data.get("chunk", "")
                    
                    if chunk_text:
                        full_text += chunk_text
                    
                    # 记录第一个chunk
                    if first_chunk_time is None and chunk_text:
                        first_chunk_time = current_time
                        llm_first_token = first_chunk_time - llm_start
                        print(f"     ⚡ LLM First Token: {llm_first_token*1000:.2f} ms")
                    
                    # 检查是否完成
                    if chunk_data.get("status") == "finished":
                        llm_complete_time = current_time
                        break
            
            llm_total_time = llm_complete_time - llm_start
            print(f"     ✅ LLM完成: {llm_total_time*1000:.2f} ms")
            print(f"     📝 响应: {full_text[:100]}...")
            
            # 阶段2: 发送到Lip-sync（模拟Backend的行为）
            print(f"\n  [2/2] 发送到 Lip-sync...")
            lipsync_start = time.time()
            
            # 这里模拟Backend会将LLM的响应发送给Lip-sync
            lipsync_payload = {
                "text": full_text,
                "type": "echo",
                "interrupt": True,
                "sessionid": 1  # 假设使用session 1
            }
            
            lipsync_response = requests.post(
                f"{self.lipsync_url}/human",
                json=lipsync_payload,
                timeout=30
            )
            
            lipsync_end = time.time()
            lipsync_latency = lipsync_end - lipsync_start
            
            if lipsync_response.status_code == 200:
                print(f"     ✅ Lip-sync接收: {lipsync_latency*1000:.2f} ms")
            else:
                print(f"     ⚠️  Lip-sync返回: {lipsync_response.status_code}")
            
            # 总延迟
            total_latency = time.time() - pipeline_start
            
            # 打印总结
            print(f"\n  📊 完整管道延迟分析:")
            print(f"  {'阶段':<20} {'延迟':<15} {'说明'}")
            print(f"  {'-'*20} {'-'*15} {'-'*30}")
            self.print_metric("LLM First Token", llm_first_token, indent=2)
            self.print_metric("LLM完整响应", llm_total_time, indent=2)
            self.print_metric("Lip-sync接收", lipsync_latency, indent=2)
            print(f"  {'-'*20} {'-'*15}")
            self.print_metric("总延迟（到后端）", total_latency, indent=2)
            
            print(f"\n  ℹ️  重要说明:")
            print(f"     1. 以上是到Lip-sync服务接收文本的延迟")
            print(f"     2. TTS生成音频: 异步处理，实际延迟取决于文本长度")
            print(f"     3. Lip-sync生成视频: 实时流式处理")
            print(f"     4. WebRTC传输: 网络延迟，通常50-200ms")
            print(f"     5. 用户实际感知延迟 ≈ 总延迟 + TTS延迟 + 网络延迟")
            
            return {
                'success': True,
                'llm_first_token': llm_first_token,
                'llm_total_time': llm_total_time,
                'lipsync_latency': lipsync_latency,
                'total_backend_latency': total_latency,
                'response_text': full_text,
                'response_length': len(full_text),
                'note': 'Actual video playback latency includes async TTS and WebRTC transmission'
            }
            
        except Exception as e:
            print(f"\n  ❌ 测试失败: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': str(e)}
    
    def estimate_total_video_latency(self, question):
        """
        估算完整的视频响应延迟
        包含所有阶段的理论延迟
        
        Args:
            question: 测试问题
        
        Returns:
            dict: 估算结果
        """
        self.print_header("视频响应延迟估算")
        
        print(f"  📝 测试问题: '{question}'")
        print(f"\n  🔄 完整流程:")
        print(f"     用户发问 → Backend → LLM → Lip-sync → TTS → 视频生成 → WebRTC → 用户看到")
        
        # 运行完整管道测试
        result = self.test_full_pipeline_latency(question)
        
        if result.get('success'):
            # 估算额外延迟
            print(f"\n  📊 延迟估算:")
            
            llm_first = result['llm_first_token']
            llm_total = result['llm_total_time']
            lipsync = result['lipsync_latency']
            
            # TTS延迟估算（基于文本长度）
            text_length = result['response_length']
            # 假设TTS处理速度约为 100-200 字符/秒
            estimated_tts = text_length / 150.0  # 秒
            
            # WebRTC传输延迟（经验值）
            estimated_webrtc = 0.1  # 100ms
            
            # 视频缓冲延迟
            estimated_buffer = 0.05  # 50ms
            
            # 总估算延迟（从first token开始到用户看到第一帧）
            total_estimated = llm_first + estimated_tts + estimated_webrtc + estimated_buffer
            
            print(f"\n  延迟组成部分:")
            self.print_metric("1. LLM First Token", llm_first, indent=4)
            self.print_metric("2. TTS处理（估算）", estimated_tts, unit="s", indent=4)
            self.print_metric("3. WebRTC传输（估算）", estimated_webrtc, unit="s", indent=4)
            self.print_metric("4. 视频缓冲（估算）", estimated_buffer, unit="s", indent=4)
            print(f"  " + "-"*50)
            self.print_metric("总延迟（估算）", total_estimated, unit="s", indent=4)
            
            print(f"\n  💡 优化建议:")
            if llm_first > 1.0:
                print(f"     ⚠️  LLM First Token较慢 ({llm_first*1000:.0f}ms)，建议优化LLM服务")
            if estimated_tts > 2.0:
                print(f"     ⚠️  文本较长，TTS延迟较高，考虑分段处理")
            if total_estimated < 2.0:
                print(f"     ✅ 总延迟良好 (< 2秒)")
            elif total_estimated < 5.0:
                print(f"     ⚡ 总延迟可接受 (2-5秒)")
            else:
                print(f"     ⚠️  总延迟较高 (> 5秒)，需要优化")
            
            result['estimated_tts_latency'] = estimated_tts
            result['estimated_webrtc_latency'] = estimated_webrtc
            result['estimated_buffer_latency'] = estimated_buffer
            result['estimated_total_latency'] = total_estimated
            
        return result
    
    def run_comprehensive_test(self, question="What is machine learning?"):
        """
        运行综合测试
        
        Args:
            question: 测试问题
        
        Returns:
            dict: 综合测试结果
        """
        self.print_header("🎬 数字人视频响应延迟综合测试", char="=", length=70)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'tests': {}
        }
        
        # 测试1: Echo模式（简单文本）
        print("\n")
        echo_result = self.test_lipsync_echo_latency("Hello, this is a test.", session_id=1)
        results['tests']['echo_mode'] = echo_result
        
        # 测试2: 完整管道延迟估算
        print("\n")
        pipeline_result = self.estimate_total_video_latency(question)
        results['tests']['full_pipeline'] = pipeline_result
        
        # 保存结果
        self.save_results(results)
        
        return results
    
    def save_results(self, results):
        """保存测试结果到文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON格式
        json_filename = os.path.join(self.output_dir, f"avatar_video_latency_{timestamp}.json")
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # 文本格式
        txt_filename = os.path.join(self.output_dir, f"avatar_video_latency_{timestamp}.txt")
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("数字人视频响应延迟测试报告\n")
            f.write("="*70 + "\n\n")
            f.write(f"测试时间: {results['timestamp']}\n")
            f.write(f"测试问题: {results['question']}\n\n")
            
            # Echo测试结果
            if 'echo_mode' in results['tests']:
                echo = results['tests']['echo_mode']
                f.write("-"*70 + "\n")
                f.write("Echo模式延迟测试（TTS + Lip-sync）\n")
                f.write("-"*70 + "\n")
                if echo.get('success'):
                    f.write(f"✅ 请求往返时间: {echo['basic_latency']*1000:.2f} ms\n")
                    f.write(f"   测试文本: {echo['text']}\n")
                    f.write(f"   说明: {echo.get('note', 'N/A')}\n\n")
                else:
                    f.write(f"❌ 测试失败: {echo.get('error')}\n\n")
            
            # 完整管道测试结果
            if 'full_pipeline' in results['tests']:
                pipeline = results['tests']['full_pipeline']
                f.write("-"*70 + "\n")
                f.write("完整管道延迟测试\n")
                f.write("-"*70 + "\n")
                if pipeline.get('success'):
                    f.write(f"✅ LLM First Token: {pipeline['llm_first_token']*1000:.2f} ms\n")
                    f.write(f"✅ LLM完整响应: {pipeline['llm_total_time']*1000:.2f} ms\n")
                    f.write(f"✅ Lip-sync接收: {pipeline['lipsync_latency']*1000:.2f} ms\n")
                    f.write(f"✅ 后端总延迟: {pipeline['total_backend_latency']*1000:.2f} ms\n\n")
                    
                    if 'estimated_total_latency' in pipeline:
                        f.write("延迟估算:\n")
                        f.write(f"   TTS处理: {pipeline['estimated_tts_latency']:.2f} s\n")
                        f.write(f"   WebRTC传输: {pipeline['estimated_webrtc_latency']:.2f} s\n")
                        f.write(f"   视频缓冲: {pipeline['estimated_buffer_latency']:.2f} s\n")
                        f.write(f"   总延迟（估算）: {pipeline['estimated_total_latency']:.2f} s\n\n")
                    
                    f.write(f"响应内容:\n{pipeline['response_text'][:500]}...\n\n")
                else:
                    f.write(f"❌ 测试失败: {pipeline.get('error')}\n\n")
            
            f.write("="*70 + "\n")
            f.write("说明:\n")
            f.write("- 实际用户感知延迟 = LLM First Token + TTS + WebRTC + 缓冲\n")
            f.write("- TTS和视频生成是流式的，用户可以边生成边观看\n")
            f.write("- 网络条件会影响WebRTC传输延迟\n")
            f.write("="*70 + "\n")
        
        self.print_header("📊 测试完成")
        print(f"\n  💾 结果已保存:")
        print(f"     - JSON: {json_filename}")
        print(f"     - TXT:  {txt_filename}")
        
        # 打印关键指标摘要
        if 'full_pipeline' in results['tests'] and results['tests']['full_pipeline'].get('success'):
            pipeline = results['tests']['full_pipeline']
            print(f"\n  ⚡ 关键指标:")
            print(f"     - LLM First Token: {pipeline['llm_first_token']*1000:.2f} ms")
            if 'estimated_total_latency' in pipeline:
                print(f"     - 估算总延迟: {pipeline['estimated_total_latency']:.2f} s")
        
        print("\n" + "="*70 + "\n")


def main():
    """主测试函数"""
    print("\n🎬 数字人视频响应延迟测试工具\n")
    
    # 创建测试器
    tester = AvatarVideoLatencyTester(output_dir="output")
    
    # 测试问题列表
    test_questions = [
        "Hello, how are you?",
        "What is artificial intelligence?",
        "Explain machine learning in simple terms.",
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
        question = test_questions[int(choice)-1]
    elif choice == str(len(test_questions)+1):
        question = input("  请输入测试问题: ").strip()
        if not question:
            question = test_questions[0]
    else:
        print("  无效选择，使用默认问题")
        question = test_questions[0]
    
    # 运行综合测试
    print("\n")
    results = tester.run_comprehensive_test(question)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  测试被用户中断")
    except Exception as e:
        print(f"\n\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

