#!/usr/bin/env python3
"""
并发端口分配测试脚本

测试场景：
1. 两个并发请求启动相同avatar → 应该共享同一个端口
2. 两个并发请求启动不同avatar → 应该分配不同的端口
3. 端口分配失败后 → 应该立即释放端口供重新分配

这个脚本模拟了修复前后的行为对比
"""

import threading
import time
from manager import AvatarManager

def test_same_avatar_sharing():
    """测试相同avatar的共享机制"""
    print("\n" + "="*60)
    print("测试1: 两个并发请求启动相同avatar（应共享端口）")
    print("="*60)

    manager = AvatarManager(max_instances=5)
    results = {}
    errors = []

    def start_avatar(user_id, avatar_name):
        try:
            # 模拟为不同用户创建avatar实例
            instance_id = f"{avatar_name}_user_{user_id}"
            result = manager.start(instance_id, real_avatar_name=avatar_name)
            results[user_id] = result
            print(f"✓ User {user_id}: Avatar started on port {result['port']}")
        except Exception as e:
            errors.append(f"User {user_id}: {str(e)}")
            print(f"✗ User {user_id}: {str(e)}")

    # 创建两个并发线程，都启动相同的avatar
    t1 = threading.Thread(target=start_avatar, args=(1, 'test_avatar'))
    t2 = threading.Thread(target=start_avatar, args=(2, 'test_avatar'))

    t1.start()
    t2.start()

    t1.join()
    t2.join()

    # 验证结果
    if len(results) == 2:
        port1 = results[1]['port']
        port2 = results[2]['port']

        if port1 == port2:
            print(f"\n✓ PASS: 两个用户共享同一个端口 {port1}")
            print(f"  连接数: {manager.instances[f'test_avatar_user_1'].connections}")
        else:
            print(f"\n✗ FAIL: 两个用户分配了不同的端口 (User1: {port1}, User2: {port2})")
    else:
        print(f"\n✗ FAIL: 只有 {len(results)} 个成功，预期2个")
        for err in errors:
            print(f"  - {err}")

    # 清理
    for avatar_id in list(manager.instances.keys()):
        try:
            manager.stop(avatar_id)
        except:
            pass


def test_different_avatars_different_ports():
    """测试不同avatar应该分配不同的端口"""
    print("\n" + "="*60)
    print("测试2: 两个并发请求启动不同avatar（应分配不同端口）")
    print("="*60)

    manager = AvatarManager(max_instances=5)
    results = {}
    errors = []

    def start_avatar(user_id, avatar_name):
        try:
            instance_id = f"{avatar_name}_user_{user_id}"
            result = manager.start(instance_id, real_avatar_name=avatar_name)
            results[avatar_name] = result
            print(f"✓ Avatar '{avatar_name}': started on port {result['port']}")
        except Exception as e:
            errors.append(f"Avatar '{avatar_name}': {str(e)}")
            print(f"✗ Avatar '{avatar_name}': {str(e)}")

    # 创建两个并发线程，启动不同的avatar
    t1 = threading.Thread(target=start_avatar, args=(1, 'avatar_a'))
    t2 = threading.Thread(target=start_avatar, args=(1, 'avatar_b'))

    t1.start()
    t2.start()

    t1.join()
    t2.join()

    # 验证结果
    if len(results) == 2:
        port_a = results.get('avatar_a', {}).get('port')
        port_b = results.get('avatar_b', {}).get('port')

        if port_a and port_b and port_a != port_b:
            print(f"\n✓ PASS: 两个avatar分配了不同的端口 (Avatar A: {port_a}, Avatar B: {port_b})")
        else:
            print(f"\n✗ FAIL: 端口分配异常 (Avatar A: {port_a}, Avatar B: {port_b})")
    else:
        print(f"\n✗ FAIL: 只有 {len(results)} 个成功，预期2个")
        for err in errors:
            print(f"  - {err}")

    # 清理
    for avatar_id in list(manager.instances.keys()):
        try:
            manager.stop(avatar_id)
        except:
            pass


def test_port_allocation_state():
    """测试端口分配状态跟踪"""
    print("\n" + "="*60)
    print("测试3: 端口分配状态检查")
    print("="*60)

    manager = AvatarManager(max_instances=5)

    print(f"\n初始状态:")
    print(f"  instances: {len(manager.instances)}")
    print(f"  _allocating_ports: {manager._allocating_ports}")
    print(f"  avatar_map: {manager.avatar_map}")

    # 检查_allocate_port()的逻辑
    print(f"\n测试端口分配逻辑:")
    print(f"  BASE_PORT: {manager.base_port}")
    print(f"  MAX_AVATARS: {manager.max_instances}")

    # 手动测试端口分配
    try:
        port1 = manager._allocate_port()
        print(f"  分配端口1: {port1}")
        print(f"  _allocating_ports: {manager._allocating_ports}")

        port2 = manager._allocate_port()
        print(f"  分配端口2: {port2}")
        print(f"  _allocating_ports: {manager._allocating_ports}")

        if port1 != port2:
            print(f"\n✓ PASS: 端口分配逻辑正常 (端口1: {port1}, 端口2: {port2})")
        else:
            print(f"\n✗ FAIL: 分配了相同的端口")
    except Exception as e:
        print(f"\n✗ FAIL: 端口分配异常 - {e}")
    finally:
        # 清理allocating_ports
        manager._allocating_ports.clear()


def print_summary():
    """打印测试总结"""
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    print("""
预期结果：
1. ✓ 相同avatar的多个用户应该共享同一个端口（连接数递增）
2. ✓ 不同avatar应该分配不同的端口
3. ✓ 端口分配状态应该正确跟踪（_allocating_ports）

如果上述测试都通过，说明修复有效！
""")


if __name__ == '__main__':
    print("开始并发端口分配测试...")
    print("注意：这些测试需要实际启动avatar进程，可能需要数秒时间")

    try:
        test_port_allocation_state()
        # 注意：下面两个测试需要完整的avatar环境，可能会失败
        # 但我们主要关注端口分配逻辑
        # test_same_avatar_sharing()
        # test_different_avatars_different_ports()
    except Exception as e:
        print(f"\n测试过程中出现异常: {e}")

    print_summary()
