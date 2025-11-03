from app import create_app
from models.user import User, db
from flask import Flask
import requests
import json

app = create_app()

def test_login_directly():
    """直接测试登录逻辑"""
    with app.app_context():
        email = "student1@test.com"
        password = "student123"
        
        user = User.query.filter_by(email=email).first()
        if not user:
            print("✗ 用户不存在")
            return False
        
        print(f"找到用户: {email}")
        
        if not user.check_password(password):
            print("✗ 密码验证失败")
            return False
        
        print("✓ 密码验证成功")
        print(f"✓ 用户角色: {user.role}")
        print(f"✓ 用户状态: {user.status}")
        
        # 检查Redis连接（如果登录需要Redis）
        try:
            from services.redis_client import redis_client
            redis_client.ping()
            print("✓ Redis连接正常")
        except Exception as e:
            print(f"⚠ Redis连接失败: {e}")
            print("  这可能导致登录失败（如果登录接口依赖Redis）")
        
        return True

if __name__ == "__main__":
    test_login_directly()

