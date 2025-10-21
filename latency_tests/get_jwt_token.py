#!/usr/bin/env python3
"""
获取JWT令牌工具
用于登录系统并获取JWT令牌，供延迟测试使用

默认使用配置的账号自动登录
使用 --interactive 参数可以手动输入账号
"""

import requests
import json
import sys
import os

def get_jwt_token(email, password, backend_url="http://localhost:8203"):
    """
    通过邮箱和密码登录获取JWT令牌
    
    Args:
        email: 用户邮箱
        password: 用户密码
        backend_url: Backend服务URL
    
    Returns:
        str: JWT令牌，如果失败返回None
    """
    print(f"🔐 正在登录...")
    print(f"   邮箱: {email}")
    print(f"   Backend: {backend_url}")
    
    try:
        # 发送登录请求
        response = requests.post(
            f"{backend_url}/api/login",
            json={
                "email": email,
                "password": password
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get('token')
            
            if token:
                print(f"\n✅ 登录成功！")
                print(f"\n📋 JWT令牌:")
                print(f"{'='*70}")
                print(token)
                print(f"{'='*70}")
                
                # 保存到文件
                token_file = os.path.join(os.path.dirname(__file__), '.jwt_token')
                with open(token_file, 'w') as f:
                    f.write(token)
                
                print(f"\n💾 令牌已保存到: {token_file}")
                print(f"   (可以在测试时自动读取)")
                
                # 显示令牌信息
                print_token_info(token, backend_url)
                
                return token
            else:
                print(f"\n❌ 登录失败: 响应中没有令牌")
                return None
                
        elif response.status_code == 401:
            print(f"\n❌ 登录失败: 邮箱或密码错误")
            return None
        else:
            print(f"\n❌ 登录失败: HTTP {response.status_code}")
            print(f"   {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print(f"\n❌ 连接失败: 无法连接到Backend服务")
        print(f"   请确保Backend服务正在运行: {backend_url}")
        return None
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return None


def print_token_info(token, backend_url):
    """显示令牌信息"""
    print(f"\n📊 令牌信息:")
    
    # 尝试获取令牌状态
    try:
        response = requests.get(
            f"{backend_url}/api/token_status",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ⏱️  有效期: {data.get('expires_in_minutes', 'N/A')} 分钟")
            print(f"   📅 剩余: {data.get('expires_in_seconds', 'N/A')} 秒")
        else:
            print(f"   ⚠️  无法获取令牌状态")
    except:
        pass


def load_saved_token():
    """加载保存的令牌"""
    token_file = os.path.join(os.path.dirname(__file__), '.jwt_token')
    
    if os.path.exists(token_file):
        with open(token_file, 'r') as f:
            token = f.read().strip()
        
        if token:
            print(f"✅ 找到保存的令牌")
            return token
    
    return None


def interactive_login():
    """交互式登录"""
    print("\n" + "="*70)
    print("  🔐 JWT令牌获取工具")
    print("="*70)
    
    # 检查是否有保存的令牌
    saved_token = load_saved_token()
    if saved_token:
        print(f"\n💡 发现保存的令牌")
        use_saved = input("   是否使用保存的令牌? (Y/n): ").strip().lower()
        
        if use_saved != 'n':
            print(f"\n📋 使用保存的令牌:")
            print(f"{'='*70}")
            print(saved_token)
            print(f"{'='*70}")
            return saved_token
    
    print(f"\n请输入登录信息:")
    
    # 获取用户输入
    email = input("  邮箱: ").strip()
    if not email:
        print("❌ 邮箱不能为空")
        return None
    
    import getpass
    try:
        password = getpass.getpass("  密码: ")
    except:
        # 如果getpass不可用（某些环境），使用普通input
        password = input("  密码: ")
    
    if not password:
        print("❌ 密码不能为空")
        return None
    
    # 后端URL（可选）
    print(f"\n  Backend URL [默认: http://localhost:8203]:")
    backend_url = input("  ").strip() or "http://localhost:8203"
    
    print()
    
    # 登录获取令牌
    return get_jwt_token(email, password, backend_url)


def main():
    """主函数"""
    # 默认账号配置
    DEFAULT_EMAIL = "z5519138@ad.unsw.edu.au"
    DEFAULT_PASSWORD = "Xwl010907!"
    DEFAULT_BACKEND_URL = "http://localhost:8203"
    
    # 如果提供了命令行参数
    if len(sys.argv) >= 2:
        if sys.argv[1] == "--interactive":
            # 强制交互式输入
            token = interactive_login()
        else:
            # 使用命令行参数
            email = sys.argv[1]
            password = sys.argv[2] if len(sys.argv) >= 3 else DEFAULT_PASSWORD
            backend_url = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_BACKEND_URL
            
            token = get_jwt_token(email, password, backend_url)
    else:
        # 使用默认账号自动登录
        print(f"  📧 使用默认账号: {DEFAULT_EMAIL}")
        print(f"  💡 提示: 使用 --interactive 参数可以手动输入账号\n")
        
        token = get_jwt_token(DEFAULT_EMAIL, DEFAULT_PASSWORD, DEFAULT_BACKEND_URL)
    
    if token:
        print(f"\n💡 使用提示:")
        print(f"   1. 令牌已保存到 .jwt_token 文件")
        print(f"   2. 运行延迟测试时会自动读取")
        print(f"\n   直接运行测试:")
        print(f"   python test_e2e_latency.py")
        print(f"   python test_avatar_video_latency.py")
        print(f"\n   环境变量方式:")
        print(f"   export JWT_TOKEN=$(cat latency_tests/.jwt_token)")
        print(f"\n" + "="*70 + "\n")
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

