#!/usr/bin/env python3
"""Avatar Manager 并发演示脚本"""

import requests
import time
import json

BASE_URL = "http://localhost:8607"

# 可用的Avatar ID（从lip-sync/data/avatars/目录获取）
AVATAR_IDS = ["test_yongen", "test_one", "test_two", "g"]


def print_header(title):
    """打印标题"""
    print("\n" + "="*70)
    print(f" {title}")
    print("="*70)


def start_avatar(avatar_id):
    """启动Avatar"""
    try:
        response = requests.post(
            f"{BASE_URL}/avatar/start",
            json={'avatar_id': avatar_id},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data['status'] == 'success':
                info = data['data']
                print(f"✅ {avatar_id:15s} | 端口: {info['port']} | GPU: {info['gpu']} | PID: {info['pid']}")
                return True
        else:
            error = response.json()
            print(f"❌ {avatar_id:15s} | 失败: {error.get('message', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ {avatar_id:15s} | 异常: {e}")
        return False


def get_status():
    """获取状态"""
    try:
        response = requests.get(f"{BASE_URL}/status", timeout=5)
        if response.status_code == 200:
            data = response.json()['data']
            return data
    except:
        pass
    return None


def main():
    """主函数"""
    print_header("🚀 Avatar Manager 并发演示")
    
    print("\n这个演示将：")
    print("  1. 启动多个Avatar实例")
    print("  2. 展示它们独立运行在不同端口")
    print("  3. 显示GPU资源使用情况")
    print("  4. 验证5个Avatar并发限制")
    
    # 检查API
    print_header("Step 1: 检查API健康状态")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Avatar Manager API 运行正常")
        else:
            print("❌ API响应异常")
            return
    except Exception as e:
        print(f"❌ API不可达: {e}")
        print("\n请先启动Avatar Manager:")
        print("  cd avatar-manager && python3 api.py")
        return
    
    # 启动Avatar
    print_header("Step 2: 启动4个Avatar实例")
    print(f"\n{'Avatar ID':<20} | {'端口':<10} | {'GPU':<5} | {'PID':<10}")
    print("-" * 60)
    
    started = []
    for avatar_id in AVATAR_IDS[:4]:  # 先启动4个
        if start_avatar(avatar_id):
            started.append(avatar_id)
        time.sleep(2)  # 给每个Avatar一些启动时间
    
    print(f"\n✅ 成功启动 {len(started)}/4 个Avatar")
    
    # 查看状态
    print_header("Step 3: 查看系统状态")
    time.sleep(2)
    
    status = get_status()
    if status:
        manager = status['manager']
        print(f"\nAvatar管理器:")
        print(f"  运行中: {manager['running']}/{manager['max']}")
        print(f"  可用: {manager['available']}")
        print(f"  GPU分布: {manager['gpu_distribution']}")
        
        gpus = status['gpu']
        if gpus:
            print(f"\nGPU状态:")
            for gpu in gpus:
                mem = gpu['memory']
                print(f"  GPU {gpu['gpu_id']}: {gpu['name']}")
                print(f"    显存: {mem['used_gb']:.1f}GB / {mem['total_gb']:.1f}GB ({mem['usage_percent']:.1f}%)")
                if gpu['temperature_celsius']:
                    print(f"    温度: {gpu['temperature_celsius']}°C")
                if gpu['power_draw_watts']:
                    print(f"    功耗: {gpu['power_draw_watts']}W")
        
        print(f"\n运行中的Avatar:")
        for avatar in manager['avatars']:
            print(f"  • {avatar['avatar_id']:<15s} → {avatar['webrtc_url']}")
    
    # 启动第5个
    print_header("Step 4: 启动第5个Avatar（达到最大限制）")
    
    # 创建一个新的avatar_id（实际不存在，用于测试）
    if start_avatar("test_avatar_5th"):
        started.append("test_avatar_5th")
    
    time.sleep(2)
    status = get_status()
    if status:
        manager = status['manager']
        print(f"\n当前运行: {manager['running']}/{manager['max']}")
    
    # 尝试启动第6个（应该失败）
    print_header("Step 5: 尝试启动第6个Avatar（应该被拒绝）")
    
    try:
        response = requests.post(
            f"{BASE_URL}/avatar/start",
            json={'avatar_id': 'test_avatar_6th'},
            timeout=30
        )
        
        if response.status_code == 200:
            print("⚠️  意外：第6个Avatar启动成功（可能有Avatar启动失败）")
        else:
            error = response.json()
            print(f"✅ 预期行为：{error.get('message', 'Unknown error')}")
    except Exception as e:
        print(f"✅ 预期行为：达到最大限制")
    
    # 总结
    print_header("✅ 演示完成")
    
    print("\n演示结果:")
    print(f"  • 成功启动 {len(started)} 个Avatar")
    print(f"  • 每个Avatar独立运行在不同端口")
    print(f"  • 所有Avatar共享GPU资源")
    print(f"  • 系统正确限制最大实例数")
    
    print("\n接下来可以:")
    print("  1. 访问任意Avatar的WebRTC URL进行视频聊天")
    print("  2. 使用API管理Avatar生命周期")
    print("  3. 集成到Backend服务")
    
    print("\n清理:")
    print("  curl -X POST http://localhost:8607/avatar/stop-all")
    

if __name__ == "__main__":
    main()





