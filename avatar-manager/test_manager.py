#!/usr/bin/env python3
"""Avatar Manager 测试脚本"""

import requests
import time
import json
from typing import Dict

BASE_URL = "http://localhost:8607"


def test_health():
    """测试健康检查"""
    print("\n" + "="*70)
    print("测试1: API健康检查")
    print("="*70)
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API健康: {data['service']} v{data['version']}")
            return True
        else:
            print(f"❌ API响应异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API不可达: {e}")
        print("\n请先启动Avatar Manager API:")
        print("  cd avatar-manager && python api.py")
        return False


def test_start_avatar(avatar_id: str):
    """测试启动Avatar"""
    print(f"\n启动Avatar: {avatar_id}")
    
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
                print(f"✅ 启动成功:")
                print(f"   PID: {info['pid']}")
                print(f"   端口: {info['port']}")
                print(f"   GPU: {info['gpu']}")
                print(f"   WebRTC: {info['webrtc_url']}")
                return info
        else:
            error = response.json()
            print(f"❌ 启动失败: {error.get('message')}")
            return None
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None


def test_list_avatars():
    """测试列出Avatar"""
    print("\n" + "="*70)
    print("当前运行的Avatar:")
    print("="*70)
    
    try:
        response = requests.get(f"{BASE_URL}/avatar/list", timeout=5)
        if response.status_code == 200:
            data = response.json()
            avatars = data['data']
            
            if not avatars:
                print("  (无运行中的Avatar)")
            else:
                for avatar in avatars:
                    print(f"  • {avatar['avatar_id']}")
                    print(f"    - 端口: {avatar['port']}")
                    print(f"    - GPU: {avatar['gpu']}")
                    print(f"    - 运行时间: {avatar['uptime_seconds']:.0f}秒")
            
            return avatars
        else:
            print(f"❌ 请求失败: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return []


def test_get_status():
    """测试获取状态"""
    print("\n" + "="*70)
    print("系统状态:")
    print("="*70)
    
    try:
        response = requests.get(f"{BASE_URL}/status", timeout=5)
        if response.status_code == 200:
            data = response.json()['data']
            
            # Manager状态
            manager = data['manager']
            print(f"\nAvatar管理器:")
            print(f"  运行中: {manager['running']}/{manager['max']}")
            print(f"  可用: {manager['available']}")
            print(f"  GPU分布: {manager['gpu_distribution']}")
            
            # GPU状态
            gpus = data['gpu']
            if gpus:
                print(f"\nGPU状态:")
                for gpu in gpus:
                    print(f"  GPU {gpu['gpu_id']}: {gpu['name']}")
                    mem = gpu['memory']
                    print(f"    显存: {mem['used_gb']:.1f}GB / {mem['total_gb']:.1f}GB ({mem['usage_percent']:.1f}%)")
                    if gpu['temperature_celsius']:
                        print(f"    温度: {gpu['temperature_celsius']}°C")
            
            return data
        else:
            print(f"❌ 请求失败: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None


def test_stop_avatar(avatar_id: str):
    """测试停止Avatar"""
    print(f"\n停止Avatar: {avatar_id}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/avatar/stop",
            json={'avatar_id': avatar_id},
            timeout=10
        )
        
        if response.status_code == 200:
            print(f"✅ 停止成功")
            return True
        else:
            error = response.json()
            print(f"❌ 停止失败: {error.get('message')}")
            return False
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False


def run_basic_test():
    """运行基础测试"""
    print("\n" + "="*70)
    print("🧪 Avatar Manager 基础功能测试")
    print("="*70)
    
    # 1. 健康检查
    if not test_health():
        return
    
    # 2. 启动1个Avatar
    print("\n" + "="*70)
    print("测试2: 启动Avatar")
    print("="*70)
    
    avatar1 = test_start_avatar("test_avatar_1")
    if not avatar1:
        print("⚠️ 如果Avatar不存在，请先创建avatar或使用现有的avatar_id")
        print("   可用的avatar通常在 lip-sync/data/avatars/ 目录")
        return
    
    time.sleep(2)
    
    # 3. 列出Avatar
    test_list_avatars()
    
    # 4. 获取状态
    test_get_status()
    
    # 5. 停止Avatar
    print("\n" + "="*70)
    print("测试3: 停止Avatar")
    print("="*70)
    test_stop_avatar("test_avatar_1")
    
    time.sleep(2)
    
    # 6. 再次列出
    test_list_avatars()
    
    print("\n" + "="*70)
    print("✅ 基础测试完成")
    print("="*70)


def run_concurrent_test():
    """运行并发测试"""
    print("\n" + "="*70)
    print("🧪 Avatar Manager 并发测试")
    print("="*70)
    
    if not test_health():
        return
    
    # 启动多个Avatar
    avatar_ids = ["test_1", "test_2", "test_3"]
    
    print(f"\n启动 {len(avatar_ids)} 个Avatar...")
    started = []
    
    for avatar_id in avatar_ids:
        info = test_start_avatar(avatar_id)
        if info:
            started.append(avatar_id)
        time.sleep(1)
    
    print(f"\n成功启动 {len(started)}/{len(avatar_ids)} 个Avatar")
    
    # 查看状态
    time.sleep(2)
    test_list_avatars()
    test_get_status()
    
    # 清理
    print("\n清理测试Avatar...")
    for avatar_id in started:
        test_stop_avatar(avatar_id)
        time.sleep(1)
    
    print("\n✅ 并发测试完成")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "health":
            test_health()
        elif command == "list":
            test_list_avatars()
        elif command == "status":
            test_get_status()
        elif command == "start" and len(sys.argv) > 2:
            test_start_avatar(sys.argv[2])
        elif command == "stop" and len(sys.argv) > 2:
            test_stop_avatar(sys.argv[2])
        elif command == "concurrent":
            run_concurrent_test()
        else:
            print("用法:")
            print("  python test_manager.py              # 运行基础测试")
            print("  python test_manager.py concurrent   # 运行并发测试")
            print("  python test_manager.py health       # 健康检查")
            print("  python test_manager.py list         # 列出Avatar")
            print("  python test_manager.py status       # 系统状态")
            print("  python test_manager.py start <id>   # 启动Avatar")
            print("  python test_manager.py stop <id>    # 停止Avatar")
    else:
        run_basic_test()

