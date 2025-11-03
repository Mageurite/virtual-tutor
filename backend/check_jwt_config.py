#!/usr/bin/env python3
"""
检查并显示两个backend的JWT配置
确保它们使用相同的JWT_SECRET_KEY
"""

import sys
import os

# 添加两个backend目录到路径
yang_backend = "/workspace/yang/capstone-project-25t3-9900-virtual-tutor-phase-2-test/backend"
murphy_backend = "/workspace/murphy/capstone-project-25t3-9900-virtual-tutor-phase-2/backend"

sys.path.insert(0, yang_backend)
sys.path.insert(0, murphy_backend)

def check_config(backend_path, name):
    """检查backend的JWT配置"""
    print(f"\n{'='*60}")
    print(f"检查 {name} Backend")
    print(f"{'='*60}")
    print(f"路径: {backend_path}")
    
    # 读取config.py
    config_file = os.path.join(backend_path, "config.py")
    if not os.path.exists(config_file):
        print(f"❌ 配置文件不存在: {config_file}")
        return None
    
    # 检查.env文件
    env_file = os.path.join(backend_path, ".env")
    env_vars = {}
    if os.path.exists(env_file):
        print(f"✓ 找到.env文件")
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    
    # 读取config.py并提取JWT配置
    with open(config_file, 'r') as f:
        content = f.read()
        
    # 尝试导入并获取实际配置值
    try:
        os.chdir(backend_path)
        from config import Config
        
        jwt_secret = Config.JWT_SECRET_KEY
        secret_key = Config.SECRET_KEY
        
        print(f"JWT_SECRET_KEY (实际值): {jwt_secret[:20]}..." if len(jwt_secret) > 20 else f"JWT_SECRET_KEY (实际值): {jwt_secret}")
        print(f"SECRET_KEY (实际值): {secret_key[:20]}..." if len(secret_key) > 20 else f"SECRET_KEY (实际值): {secret_key}")
        
        if 'JWT_SECRET_KEY' in env_vars:
            print(f"JWT_SECRET_KEY (环境变量): {env_vars['JWT_SECRET_KEY'][:20]}..." if len(env_vars['JWT_SECRET_KEY']) > 20 else f"JWT_SECRET_KEY (环境变量): {env_vars['JWT_SECRET_KEY']}")
        else:
            print("JWT_SECRET_KEY (环境变量): 未设置，使用默认值")
            
        return {
            'jwt_secret_key': jwt_secret,
            'secret_key': secret_key,
            'env_file': env_file if os.path.exists(env_file) else None,
            'env_vars': env_vars
        }
    except Exception as e:
        print(f"❌ 无法读取配置: {e}")
        return None

# 检查两个backend
yang_config = check_config(yang_backend, "Yang")
murphy_config = check_config(murphy_backend, "Murphy")

# 比较配置
if yang_config and murphy_config:
    print(f"\n{'='*60}")
    print("配置比较")
    print(f"{'='*60}")
    
    if yang_config['jwt_secret_key'] == murphy_config['jwt_secret_key']:
        print("✅ JWT_SECRET_KEY 一致")
    else:
        print("❌ JWT_SECRET_KEY 不一致！")
        print(f"   Yang:  {yang_config['jwt_secret_key']}")
        print(f"   Murphy: {murphy_config['jwt_secret_key']}")
        print("\n⚠️  这会导致签名验证失败！")
        print("\n解决方案：")
        print("1. 确保两个backend使用相同的.env文件中的JWT_SECRET_KEY")
        print("2. 或者在两个backend的.env文件中设置相同的JWT_SECRET_KEY值")

